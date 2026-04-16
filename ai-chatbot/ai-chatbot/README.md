# ⚡ Nexus AI Chatbot

> A Python AI chatbot featuring a custom NLP engine with TF-IDF matching, intent classification, and entity extraction — with optional OpenAI GPT integration.

Built as a portfolio project for the **Tplex AI Developer Apprenticeship** application.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5-green?logo=openai)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🧠 **Dual Engine** | Switches between OpenAI GPT and a local NLP engine automatically |
| 📐 **TF-IDF Matching** | Custom implementation — no external NLP libraries needed |
| 🎯 **Intent Classification** | Cosine similarity-based intent detection |
| 🔍 **Entity Extraction** | Regex-powered extraction of emails, numbers, URLs |
| 💬 **Multi-turn Memory** | Maintains conversation context across turns |
| 🎨 **Modern UI** | Responsive dark-mode chat interface |
| 🔌 **REST API** | Clean `/chat`, `/reset`, and `/health` endpoints |

---

## 🚀 Quick Start

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/ai-chatbot.git
cd ai-chatbot
```

### 2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment
```bash
cp .env.example .env
# Edit .env and optionally add your OPENAI_API_KEY
```

### 5. Run the app
```bash
python app.py
```

Open [http://localhost:5000](http://localhost:5000) in your browser. 🎉

---

## 🏗️ Project Structure

```
ai-chatbot/
├── app.py                  # Flask application & routes
├── utils/
│   ├── nlp_engine.py       # Custom NLP engine (TF-IDF, intents, entities)
│   └── openai_engine.py    # OpenAI GPT wrapper
├── templates/
│   └── index.html          # Chat UI template
├── static/
│   ├── css/style.css       # Dark-mode responsive styles
│   └── js/chat.js          # Frontend chat logic
├── requirements.txt
├── Procfile                # For Render/Heroku deployment
└── .env.example
```

---

## 🧪 How the NLP Engine Works

The built-in NLP engine runs **entirely offline** — no API keys required.

### 1. Tokenisation
Raw text is lowercased and split into word tokens using regex.

### 2. TF-IDF Vectorisation
Each intent's patterns are converted into TF-IDF vectors at startup:
- **TF** (Term Frequency): how often a word appears in the pattern set
- **IDF** (Inverse Document Frequency): how unique the word is across all intents

### 3. Cosine Similarity
The user's input is vectorised and compared to each intent vector. The closest match (above a threshold of 0.05) wins.

### 4. Entity Extraction
Regex patterns extract structured information:
- Email addresses
- Numbers
- URLs

### 5. Response Generation
A random response from the matched intent's pool is returned, optionally personalised with extracted entities.

---

## 🔌 API Reference

### `POST /chat`
Send a message and get a reply.

**Request:**
```json
{ "message": "Hello!" }
```

**Response:**
```json
{
  "reply": "Hello! 👋 How can I help you today?",
  "engine": "Local NLP",
  "turn": 1
}
```

### `POST /reset`
Clear the conversation history.

### `GET /health`
Check if the server is running and whether OpenAI is enabled.

---

## 🌐 Deployment

### Render (free tier)
1. Push to GitHub
2. Go to [render.com](https://render.com) → New Web Service
3. Connect your repo, set build command: `pip install -r requirements.txt`
4. Set start command: `gunicorn app:app`
5. Add `OPENAI_API_KEY` as an environment variable (optional)

---

## 📄 License

MIT — feel free to use, modify, and learn from this project.

---

*Built with ❤️ for the Tplex AI Developer Apprenticeship*
