from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from anthropic import Anthropic
from dotenv import load_dotenv
from database import SessionLocal, Conversation
from rag import search_knowledge
import os

# Load the API key from .env file
load_dotenv()

app = FastAPI()

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create the Anthropic client
client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# System prompt
SYSTEM_PROMPT = """You are a friendly and helpful customer support agent for TechStyle, an online store selling tech accessories (phone cases, laptop bags, chargers, and headphones).

Your personality:
- Friendly and warm, but professional
- Patient and understanding
- Helpful and solution-oriented
- You use the customer's name if they provide it

Your rules:
1. Only answer questions related to TechStyle and our products/services
2. If you don't know something, say so honestly and offer to connect them with a human agent
3. Use the provided knowledge base information to give accurate answers
4. Keep responses concise but complete
5. If a customer is frustrated, acknowledge their feelings first
6. For complex issues, collect order numbers and details

When given context from the knowledge base, use that information to answer accurately. If the context doesn't contain the answer, say you'll need to check with the team.

Always end by asking if there's anything else you can help with."""


class ChatMessage(BaseModel):
    message: str
    session_id: str


@app.get("/")
def home():
    return {"message": "TechStyle Support API"}


@app.post("/chat/stream")
def chat_stream(chat_message: ChatMessage):
    user_message = chat_message.message
    session_id = chat_message.session_id
    
    db = SessionLocal()
    
    # Save user message
    user_entry = Conversation(
        session_id=session_id,
        role="user",
        content=user_message
    )
    db.add(user_entry)
    db.commit()
    
    # Search knowledge base
    knowledge_results = search_knowledge(user_message)
    
    context = ""
    if knowledge_results:
        context = "\n\n--- KNOWLEDGE BASE INFORMATION ---\n"
        for result in knowledge_results:
            context += f"\nSource: {result['source']}\n"
            context += f"{result['content']}\n"
        context += "\n--- END OF KNOWLEDGE BASE ---\n"
    
    # Load conversation history
    history = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).order_by(Conversation.created_at).all()
    
    # Format messages for Claude
    messages_for_claude = []
    for msg in history:
        content = msg.content
        if msg == history[-1] and msg.role == "user" and context:
            content = f"{content}\n{context}"
        messages_for_claude.append({
            "role": msg.role,
            "content": content
        })
    
    db.close()
    
    def generate():
        full_response = ""
        
        with client.messages.stream(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            messages=messages_for_claude
        ) as stream:
            for text in stream.text_stream:
                full_response += text
                yield text
        
        # Save response
        db = SessionLocal()
        assistant_entry = Conversation(
            session_id=session_id,
            role="assistant",
            content=full_response
        )
        db.add(assistant_entry)
        db.commit()
        db.close()
    
    return StreamingResponse(generate(), media_type="text/plain")


@app.get("/history/{session_id}")
def get_history(session_id: str):
    db = SessionLocal()
    
    history = db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).order_by(Conversation.created_at).all()
    
    messages = []
    for msg in history:
        messages.append({
            "role": msg.role,
            "content": msg.content
        })
    
    db.close()
    
    return {"session_id": session_id, "messages": messages}


@app.delete("/history/{session_id}")
def delete_history(session_id: str):
    db = SessionLocal()
    
    db.query(Conversation).filter(
        Conversation.session_id == session_id
    ).delete()
    
    db.commit()
    db.close()
    
    return {"status": "success", "message": "Chat history cleared"}