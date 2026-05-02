# TK Research Terminal

A Claude-powered AI research chatbot with a clean dark interface, built with FastAPI + Python.

## Project Structure

```
tk-research-terminal/
├── main.py              # FastAPI backend (API proxy)
├── requirements.txt     # Python dependencies
├── .env                 # Your API key (never commit this)
├── .gitignore
└── templates/
    └── index.html       # Frontend UI
```

## Setup (VSCode)

### 1. Open the folder in VSCode
```
File → Open Folder → select tk-research-terminal
```

### 2. Create a virtual environment
Open the VSCode terminal (Ctrl+` or Cmd+`) and run:
```bash
python -m venv venv
```

Activate it:
- **Mac/Linux:** `source venv/bin/activate`
- **Windows:**   `venv\Scripts\activate`

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your Anthropic API key
Open `.env` and replace the placeholder:
```
ANTHROPIC_API_KEY=sk-ant-your-real-key-here
```
Get your key at: https://console.anthropic.com

### 5. Run the server
```bash
python main.py
```

### 6. Open in browser
Visit: **http://localhost:8000**

---

## How it works

- The frontend (`index.html`) sends messages to `/api/chat` on your local server
- `main.py` receives them, adds your API key securely, and forwards to Anthropic
- The response streams back to the browser
- Your API key never touches the browser — it stays on the server

## Customising

- Change the bot name/personality: edit `SYSTEM_PROMPT` in `main.py`
- Change the model: edit the `model` field in `main.py`
- Add more suggestion chips: edit the `.suggestion-grid` section in `index.html`
