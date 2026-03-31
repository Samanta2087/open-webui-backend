"""
Models Router
Lists available AI models from Ollama and OpenAI.
"""
import httpx
from fastapi import APIRouter, Depends, HTTPException

from config import OLLAMA_BASE_URL, OPENAI_API_KEY, OPENAI_API_BASE_URL
from models.users import User
from utils.auth import get_current_user

router = APIRouter()


@router.get("/")
async def list_models(user: User = Depends(get_current_user)):
    """
    List all available models from both Ollama and OpenAI.
    Returns a unified list of models.
    """
    models = []

    # Fetch Ollama models
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if response.status_code == 200:
                data = response.json()
                for model in data.get("models", []):
                    models.append({
                        "id": model["name"],
                        "name": model["name"],
                        "provider": "ollama",
                        "size": model.get("size", 0),
                        "modified_at": model.get("modified_at", ""),
                    })
    except (httpx.ConnectError, httpx.TimeoutException):
        # Ollama not running, skip silently
        pass

    # Add OpenAI models if API key is configured
    if OPENAI_API_KEY:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                headers = {"Authorization": f"Bearer {OPENAI_API_KEY}"}
                response = await client.get(
                    f"{OPENAI_API_BASE_URL}/models",
                    headers=headers,
                )
                if response.status_code == 200:
                    data = response.json()
                    for model in data.get("data", []):
                        model_id = model.get("id", "")
                        # Only include chat models
                        if any(model_id.startswith(p) for p in ["gpt-", "o1-", "o3-", "moonshot-"]):
                            models.append({
                                "id": model_id,
                                "name": model_id,
                                "provider": "openai",
                                "owned_by": model.get("owned_by", "openai"),
                            })
        except (httpx.ConnectError, httpx.TimeoutException):
            pass

    return {"models": models}


@router.get("/ollama")
async def list_ollama_models(user: User = Depends(get_current_user)):
    """List available Ollama models."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            if response.status_code == 200:
                return response.json()
            return {"models": []}
    except (httpx.ConnectError, httpx.TimeoutException):
        return {"models": [], "error": "Ollama is not running"}
