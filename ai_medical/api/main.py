# -*- coding: utf-8 -*-
"""
FastAPI 后端服务
"""

import os
import pathlib
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

load_dotenv()

from agent.agent import MedicalGuidanceAgent

app = FastAPI(title="智能导诊AI Agent", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL    = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

_agents: dict[str, MedicalGuidanceAgent] = {}


def get_agent(session_id: str) -> MedicalGuidanceAgent:
    if session_id not in _agents:
        _agents[session_id] = MedicalGuidanceAgent(
            base_url=OLLAMA_BASE_URL,
            model=OLLAMA_MODEL,
        )
    return _agents[session_id]


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    tool_calls: list[dict]
    session_id: str


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    try:
        agent = get_agent(req.session_id)
        reply, tool_calls = agent.chat(req.message)
        return ChatResponse(reply=reply, tool_calls=tool_calls, session_id=req.session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ollama 连接失败：{e}\n请确认 Ollama 已启动并已拉取模型")


@app.post("/api/reset")
async def reset(session_id: str):
    if session_id in _agents:
        _agents[session_id].reset()
    return {"status": "ok"}


@app.get("/api/health")
async def health():
    return {
        "status": "healthy",
        "backend": "Ollama (本地模型)",
        "model": OLLAMA_MODEL,
        "ollama_url": OLLAMA_BASE_URL,
    }


static_dir = pathlib.Path(__file__).parent.parent / "frontend"
if static_dir.exists():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")
