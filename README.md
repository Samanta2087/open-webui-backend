# 🚀 Open WebUI Backend (Aura Chat)
A fully functional, independent FastAPI Python backend designed for AI Chat applications. It effortlessly connects to **Moonshot AI / OpenAI API protocols** and Local **Ollama** models inside a unified SSE stream. Includes JWT authentication and SQLite-based chat history.

## ⚙️ Requirements
- Python 3.8+
- SQLite (built-in)

## 🐧 Linux / macOS Quick Start (One-Click)

1. Make the script executable:
```bash
chmod +x start.sh
```

2. Run the script:
```bash
./start.sh
```
*This will automatically generate your virtual environment, install requirements from `requirements.txt`, configure your initial `.env`, start the server on `0.0.0.0:8000`, and provide real-time logging.*

## 🪟 Windows Quick Start

1. Create a virtual environment and activate it:
```powershell
python -m venv venv
.\venv\Scripts\Activate
```

2. Install the necessary dependencies:
```powershell
pip install -r requirements.txt
```

3. Setup your environment variables:
Make a copy of `.env.example` named `.env` and fill out your configuration (E.g. Your Moonshot AI Key).

4. Let it rip!
```powershell
python main.py
```

## 📦 Environment Variables (.env)
- `OPENAI_API_KEY`: Your Moonshot / OpenAI API token (`sk-...`)
- `OPENAI_API_BASE_URL`: Defaults to `https://api.moonshot.ai/v1`
- `SECRET_KEY`: Keep this secure across reboots to persist JWT logins.

## ✨ Features
* **Auth Layer:** Complete sign-up, sign-in token generation. First registered user receives `'admin'` role.
* **Stream Proxies:** Captures responses from LLM endpoints and accurately converts them into universally consumable SSE streams (`[DONE]` delimited).
* **Database Management:** Uses lightweight SQLite Database configured into locally mapped `data/webui.db`, making portability extremely easy.
