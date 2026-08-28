# 🌌 Next-Gen Google Gemini AI Chatbot (Flask & Gemini 1.5/2.0 Flash)

A full-stack, modular, scalable AI Chatbot built with **Python (Flask)** and **Modern Vanilla HTML5, CSS3, and JavaScript**. Powered primarily by **Google Gemini Flash** (`gemini-1.5-flash`, `gemini-2.0-flash`, `gemini-1.5-pro`) with support for multi-provider fallbacks (OpenAI, Claude, Ollama, Offline).

---

## ✨ Key Features

### 🧠 AI & NLP Pipeline
* **Google Gemini Flash Primary LLM**: High-speed, low-latency integration supporting official Google GenAI SDK, legacy GenerativeAI SDK, and zero-dependency HTTP REST fallback.
* **NLP Intent Detection Engine** ([`nlp_service.py`](file:///d:/Sukanya%20gajipur/ai%20chatboat/backend/nlp_service.py)):
  - 💻 `coding` (Auto-structures code snippets, docstrings & syntax blocks)
  - 📐 `math_logic` (Step-by-step mathematical reasoning)
  - ✍️ `creative_writing` (Copywriting, essays, stories)
  - 📖 `explanation` (Structured analogies and conceptual breakdowns)
  - 👋 `greeting` (Friendly assistant intro)
* **Dynamic Prompt Augmentation**: Enriches system instructions automatically according to user intent.
* **Bounded Conversation Memory** ([`chat_manager.py`](file:///d:/Sukanya%20gajipur/ai%20chatboat/backend/chat_manager.py)): Multi-turn session memory with automatic context sliding window and inactivity cleanup.
* **Zero-Crash Resilient Fallback**: Gracefully answers offline queries when no API key is provided, preventing crashes and allowing instant local testing.

### 🎨 Frontend & User Experience
* **Dark / Light Theme**: Cyber-luxe dark glassmorphic design system with 1-click light mode switcher.
* **Model Selector Sidebar**: Instant switching between **Gemini 1.5 Flash**, **Gemini 2.0 Flash**, **Gemini 1.5 Pro**, **GPT-4o Mini**, **Claude 3.5 Sonnet**, and **Llama 3**.
* **System Persona Presets**: Switch between *Friendly Assistant*, *Expert Software Engineer*, *Creative Copywriter*, *Socratic Science Tutor*, or *Custom Persona*.
* **Code Blocks with 1-Click Copy**: Syntax-highlighted code blocks with Tokyo Night theme and language badges.
* **Text-to-Speech (TTS)**: Read aloud any AI reply directly from the message card.
* **Image Vision Uploads**: Drag-and-drop or select images with instant thumbnail previews.
* **Responsive Layout**: Mobile-first sliding drawer navigation with auto-expanding input dock.

---

## 📁 Clean Project Architecture

```text
ai-chatboat/
├── .env.example                     # Project-level environment template
├── .gitignore                       # Root gitignore
├── README.md                        # Documentation & setup guide
├── backend/
│   ├── .env                         # Local runtime environment variables
│   ├── .env.example                 # Backend environment template
│   ├── .gitignore                   # Backend gitignore
│   ├── app.py                       # Flask application factory & server runner
│   ├── config.py                    # Central configuration & typed env loader
│   ├── requirements.txt             # Python dependencies
│   ├── ai_service.py                # Unified AI Gateway (Gemini, OpenAI, Claude, Ollama, Offline)
│   ├── gemini_service.py            # Dedicated Google Gemini Flash service
│   ├── chat_manager.py              # Bounded conversation memory & session pooling
│   ├── nlp_service.py               # Intent classifier, token estimator & prompt enhancer
│   ├── routes/                      # Modular Flask Blueprints
│   │   ├── __init__.py
│   │   ├── chat_routes.py           # POST /api/chat, POST /api/chat/clear
│   │   ├── health_routes.py         # GET /api/health
│   │   └── static_routes.py         # Static HTML/CSS/JS delivery
│   ├── utils/                       # Shared utilities
│   │   ├── __init__.py
│   │   ├── logger.py                # Structured logging configuration
│   │   └── validators.py            # Payload validation & sanitization
│   └── tests/                       # Automated Pytest test suite
│       ├── __init__.py
│       ├── test_ai_service.py       # AI gateway & fallback tests
│       ├── test_chat_routes.py      # Flask API endpoint tests
│       └── test_nlp_service.py      # NLP intent detection tests
└── frontend/
    ├── index.html                   # Semantic HTML5 UI with SEO tags
    ├── style.css                    # Glassmorphic responsive styling
    └── app.js                       # Frontend controller, markdown & speech logic
```

---

## 🚀 Quick Setup & Installation

### 1. Navigate to the Backend
```bash
cd "d:\Sukanya gajipur\ai chatboat\backend"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API Key
Open `backend/.env` and insert your free key from [Google AI Studio](https://aistudio.google.com/app/apikey):
```env
AI_PROVIDER=gemini
AI_MODEL=gemini-1.5-flash
GEMINI_API_KEY=AIzaSyYourActualKeyHere
```
*(If left empty, the application will run in **Interactive Offline Mode** so you can preview all UI features!)*

### 4. Start the Application
```bash
python app.py
```

Open your browser at:
👉 **`http://localhost:5000`**

---

## 🧪 Running Automated Tests

Run the full automated test suite using `pytest`:
```bash
cd backend
pytest -v
```

---

## 📡 API Reference

### 1. Send Message
* **Endpoint:** `POST /api/chat`
* **Request:**
```json
{
  "message": "Explain how photosynthesis works in simple terms.",
  "model": "gemini-1.5-flash",
  "provider": "gemini"
}
```
* **Response:**
```json
{
  "success": true,
  "reply": "Photosynthesis is the process by which green plants...",
  "session_id": "session_a1b2c3",
  "model": "gemini-1.5-flash",
  "provider": "gemini"
}
```

### 2. Clear Session
* **Endpoint:** `POST /api/chat/clear`
* **Request:** `{"session_id": "session_a1b2c3"}`
* **Response:** `{"success": true, "message": "Chat history cleared successfully."}`

### 3. Health Check
* **Endpoint:** `GET /api/health`
* **Response:**
```json
{
  "status": "healthy",
  "service": "AI Chatbot Backend",
  "provider": "gemini",
  "primary_model": "gemini-1.5-flash",
  "max_tokens": 4096
}
```
