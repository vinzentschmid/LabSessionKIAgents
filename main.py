from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn
import os
from agents import system

app = FastAPI(title="Travel Agent API")

# CORS erlauben damit Frontend zugreifen darf
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    # Hier verbinden wir API mit der Agenten-Logik
    return system.route_request(req.message)

@app.get("/")
def serve_ui():
    path = "frontend/index.html"
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return "Fehler: Datei 'frontend/index.html' nicht gefunden."

if __name__ == "__main__":
    print("🌴 Reisebüro-System startet...")
    print("🌍 Öffne http://localhost:8000")
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)