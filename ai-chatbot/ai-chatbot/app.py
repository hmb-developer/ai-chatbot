"""
AI Chatbot — Flask backend
Supports OpenAI GPT (if API key provided) with a local NLP fallback.
"""

import os
import json
from flask import Flask, render_template, request, jsonify, session
from utils.nlp_engine import NLPEngine
from utils.openai_engine import OpenAIEngine

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-change-in-prod")

# Initialise engines
nlp_engine = NLPEngine()
openai_engine = OpenAIEngine() if os.environ.get("OPENAI_API_KEY") else None


@app.route("/")
def index():
    session.setdefault("history", [])
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    # Build conversation history
    history = session.get("history", [])
    history.append({"role": "user", "content": user_message})

    # Choose engine: OpenAI if available, else local NLP
    if openai_engine:
        reply, engine_used = openai_engine.respond(history), "OpenAI GPT"
    else:
        reply, engine_used = nlp_engine.respond(user_message), "Local NLP"

    history.append({"role": "assistant", "content": reply})
    session["history"] = history[-20:]  # keep last 20 turns

    return jsonify({
        "reply": reply,
        "engine": engine_used,
        "turn": len(history) // 2,
    })


@app.route("/reset", methods=["POST"])
def reset():
    session["history"] = []
    return jsonify({"status": "cleared"})


@app.route("/health")
def health():
    return jsonify({
        "status": "ok",
        "openai_enabled": openai_engine is not None,
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, port=port)
