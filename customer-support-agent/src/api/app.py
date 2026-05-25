"""FastAPI backend for the support agent."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr, Field

from src.agent.loop import run_agent
from src.memory.store import get_history, get_or_create_conversation, save_message

app = FastAPI(title="Customer Support Agent", version="1.0.0")


class ChatRequest(BaseModel):
    customer_email: EmailStr
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    reply: str
    conversation_id: str
    tool_calls: list


@app.get("/")
def root():
    return {"status": "ok", "service": "customer-support-agent"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    cid = get_or_create_conversation(request.customer_email)
    history = get_history(cid, max_messages=20)
    
    # Build context with customer's email front-loaded
    messages = []
    if not history:
        messages.append({
            "role": "user",
            "content": f"[System note: Customer is logged in as {request.customer_email}]",
        })
        messages.append({"role": "assistant", "content": "Hello! How can I help you today?"})
    else:
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})
    
    messages.append({"role": "user", "content": request.message})
    
    try:
        result = run_agent(messages)
    except Exception as e:
        raise HTTPException(500, f"Agent error: {e}")
    
    # Persist
    save_message(cid, "user", request.message)
    save_message(cid, "assistant", result["reply"])
    
    return ChatResponse(
        reply=result["reply"],
        conversation_id=cid,
        tool_calls=result["tool_calls"],
    )
