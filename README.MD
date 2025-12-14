# TechStyle Customer Support Chatbot 🛍️🤖

An AI-powered customer support chatbot built with FastAPI, React, and Claude AI.

## Features

- 🤖 **AI-Powered Responses** - Uses Claude AI for natural conversations
- 📚 **RAG (Retrieval Augmented Generation)** - Searches knowledge base for accurate answers
- 💬 **Streaming Responses** - Real-time, word-by-word responses
- 💾 **Conversation Memory** - Remembers chat history
- 🎨 **Modern UI** - Clean, responsive design

## Tech Stack

### Backend
- FastAPI (Python)
- SQLite
- Anthropic Claude API
- Custom RAG System

### Frontend
- React
- CSS3

## Setup

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn anthropic python-dotenv sqlalchemy
```

Create `.env` file:
```
ANTHROPIC_API_KEY=your-api-key-here
```

Run:
```bash
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm start
```

## Usage

1. Open http://localhost:3000
2. Ask questions about products, shipping, returns
3. The bot searches the knowledge base and responds accurately

## License

MIT