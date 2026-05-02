import os
from dotenv import load_dotenv
load_dotenv()

import httpx
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List
import json

app = FastAPI(title="TK Research Terminal")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Add your Google AI Studio key to .env: GOOGLE_API_KEY=AIza...
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
MODEL = "gemini-2.0-flash"
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:streamGenerateContent?alt=sse&key={GOOGLE_API_KEY}"

SYSTEM_PROMPT = """You are TK Research Terminal, a sharp and precise AI research assistant built for developers and researchers. You specialise in AI/ML topics — comparing models, debugging code, reviewing research, and explaining concepts clearly.
Be concise and substantive. Avoid filler phrases. Format code blocks with triple backticks and the language name. Use markdown naturally — bold for emphasis, bullet points when listing, code blocks for code. Never pad your responses."""


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[Message]


def build_gemini_payload(messages: List[Message]) -> dict:
    """
    Convert OpenAI-style messages to Gemini format.
    Gemini uses 'user' and 'model' roles (not 'assistant').
    """
    contents = []
    for m in messages:
        role = "model" if m.role == "assistant" else "user"
        contents.append({
            "role": role,
            "parts": [{"text": m.content}]
        })
    return {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": contents,
        "generationConfig": {
            "maxOutputTokens": 1024,
            "temperature": 0.7,
        }
    }


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not GOOGLE_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Missing GOOGLE_API_KEY. Add it to your .env file: GOOGLE_API_KEY=AIza..."
        )

    payload = build_gemini_payload(req.messages)

    async def event_stream():
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST",
                GEMINI_URL,
                json=payload,
                headers={"Content-Type": "application/json"},
            ) as resp:
                if resp.status_code != 200:
                    err = await resp.aread()
                    err_text = err.decode(errors="replace")
                    yield f"data: {json.dumps({'error': f'Gemini API error {resp.status_code}: {err_text}'})}\n\n"
                    return

                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    data = line[6:]
                    if data.strip() == "[DONE]":
                        break
                    try:
                        event = json.loads(data)
                        # Gemini SSE: candidates[0].content.parts[0].text
                        candidates = event.get("candidates", [])
                        if candidates:
                            parts = candidates[0].get("content", {}).get("parts", [])
                            for part in parts:
                                text = part.get("text", "")
                                if text:
                                    yield f"data: {json.dumps({'text': text})}\n\n"
                    except json.JSONDecodeError:
                        continue

                yield "data: [DONE]\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
