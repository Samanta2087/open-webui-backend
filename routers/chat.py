"""
Chat Completions Router
Proxies chat requests to Ollama or OpenAI with SSE streaming support.
"""
import json
import time
from typing import List, Optional

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from config import OLLAMA_BASE_URL, OPENAI_API_KEY, OPENAI_API_BASE_URL
from database import get_db
from models.users import User
from utils.auth import get_current_user

router = APIRouter()


# ─── Schemas ───

class ChatMessage(BaseModel):
    role: str  # system, user, assistant
    content: str


class ChatCompletionRequest(BaseModel):
    model: str = "llama3.2"
    messages: List[ChatMessage]
    stream: bool = True
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 2048
    top_p: Optional[float] = 0.9


# ─── Helpers ───

def _is_openai_model(model: str) -> bool:
    """Check if the model is an OpenAI model."""
    openai_prefixes = ["gpt-", "o1-", "o3-", "chatgpt-", "text-", "moonshot-"]
    return any(model.startswith(p) for p in openai_prefixes)


async def _stream_ollama(payload: dict):
    """Stream responses from Ollama API."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
        ) as response:
            if response.status_code != 200:
                error_body = await response.aread()
                error_text = error_body.decode("utf-8", errors="replace")
                # Send error as SSE
                error_data = {
                    "error": {
                        "message": f"Ollama error ({response.status_code}): {error_text}",
                        "type": "upstream_error",
                        "code": response.status_code,
                    }
                }
                yield f"data: {json.dumps(error_data)}\n\n"
                return

            async for line in response.aiter_lines():
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    # Convert Ollama format to OpenAI-compatible SSE format
                    content = data.get("message", {}).get("content", "")
                    done = data.get("done", False)

                    if content:
                        chunk = {
                            "id": f"chatcmpl-{int(time.time())}",
                            "object": "chat.completion.chunk",
                            "created": int(time.time()),
                            "model": payload.get("model", ""),
                            "choices": [{
                                "index": 0,
                                "delta": {"content": content},
                                "finish_reason": None,
                            }],
                        }
                        yield f"data: {json.dumps(chunk)}\n\n"

                    if done:
                        # Send final chunk with finish_reason
                        final_chunk = {
                            "id": f"chatcmpl-{int(time.time())}",
                            "object": "chat.completion.chunk",
                            "created": int(time.time()),
                            "model": payload.get("model", ""),
                            "choices": [{
                                "index": 0,
                                "delta": {},
                                "finish_reason": "stop",
                            }],
                        }
                        yield f"data: {json.dumps(final_chunk)}\n\n"
                        yield "data: [DONE]\n\n"
                        return

                except json.JSONDecodeError:
                    continue


async def _stream_openai(payload: dict):
    """Stream responses from OpenAI-compatible API."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENAI_API_KEY}",
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{OPENAI_API_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
        ) as response:
            if response.status_code != 200:
                error_body = await response.aread()
                error_text = error_body.decode("utf-8", errors="replace")
                error_data = {
                    "error": {
                        "message": f"OpenAI error ({response.status_code}): {error_text}",
                        "type": "upstream_error",
                        "code": response.status_code,
                    }
                }
                yield f"data: {json.dumps(error_data)}\n\n"
                return

            async for line in response.aiter_lines():
                if not line.strip():
                    continue
                # Pass through OpenAI SSE format directly
                yield f"{line}\n\n"
                if line.strip() == "data: [DONE]":
                    return


async def _non_stream_ollama(payload: dict) -> dict:
    """Non-streaming response from Ollama."""
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
        )
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Ollama error: {response.text}",
            )
        data = response.json()
        content = data.get("message", {}).get("content", "")

        return {
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": payload.get("model", ""),
            "choices": [{
                "index": 0,
                "message": {"role": "assistant", "content": content},
                "finish_reason": "stop",
            }],
            "usage": {
                "prompt_tokens": data.get("prompt_eval_count", 0),
                "completion_tokens": data.get("eval_count", 0),
                "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0),
            },
        }


async def _non_stream_openai(payload: dict) -> dict:
    """Non-streaming response from OpenAI."""
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {OPENAI_API_KEY}",
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{OPENAI_API_BASE_URL}/chat/completions",
            json=payload,
            headers=headers,
        )
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"OpenAI error: {response.text}",
            )
        return response.json()


# ─── Endpoints ───

@router.post("/completions")
async def chat_completions(
    form: ChatCompletionRequest,
    user: User = Depends(get_current_user),
):
    """
    Chat completion endpoint with SSE streaming support.
    Routes to Ollama or OpenAI based on model name.
    """
    is_openai = _is_openai_model(form.model)

    # Build payload
    messages = [{"role": m.role, "content": m.content} for m in form.messages]

    if is_openai:
        if not OPENAI_API_KEY:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OpenAI API key not configured. Set OPENAI_API_KEY in .env",
            )

        payload = {
            "model": form.model,
            "messages": messages,
            "stream": form.stream,
            "temperature": form.temperature,
            "max_tokens": form.max_tokens,
        }

        if form.stream:
            return StreamingResponse(
                _stream_openai(payload),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no",
                },
            )
        else:
            return await _non_stream_openai(payload)
    else:
        # Ollama
        payload = {
            "model": form.model,
            "messages": messages,
            "stream": form.stream,
            "options": {
                "temperature": form.temperature,
                "num_predict": form.max_tokens,
                "top_p": form.top_p,
            },
        }

        if form.stream:
            return StreamingResponse(
                _stream_ollama(payload),
                media_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "Connection": "keep-alive",
                    "X-Accel-Buffering": "no",
                },
            )
        else:
            return await _non_stream_ollama(payload)
