"""
utils/nlp_engine.py
A lightweight rule-based + TF-IDF NLP engine that works with zero external APIs.
Demonstrates: tokenisation, intent classification, entity extraction, TF-IDF similarity.
"""

import re
import math
import random
from collections import Counter


# ---------------------------------------------------------------------------
# Tiny corpus for TF-IDF similarity matching
# ---------------------------------------------------------------------------
KNOWLEDGE_BASE = {
    "greeting": {
        "patterns": ["hello", "hi", "hey", "greetings", "good morning", "good evening"],
        "responses": [
            "Hello! 👋 How can I help you today?",
            "Hi there! What's on your mind?",
            "Hey! Great to see you. What can I do for you?",
        ],
    },
    "farewell": {
        "patterns": ["bye", "goodbye", "see you", "later", "take care", "exit", "quit"],
        "responses": [
            "Goodbye! Have a great day! 👋",
            "See you later! Feel free to come back anytime.",
            "Take care! It was nice chatting with you.",
        ],
    },
    "thanks": {
        "patterns": ["thank", "thanks", "thank you", "appreciate", "cheers"],
        "responses": [
            "You're welcome! 😊",
            "Happy to help!",
            "Anytime! Let me know if you need anything else.",
        ],
    },
    "weather": {
        "patterns": ["weather", "temperature", "rain", "sunny", "forecast", "climate"],
        "responses": [
            "I don't have live weather data, but you can check weather.com or your local app for accurate forecasts!",
            "For real-time weather, try weather.com or simply search '[your city] weather' on Google.",
        ],
    },
    "name": {
        "patterns": ["your name", "who are you", "what are you", "call you", "are you a bot", "are you ai"],
        "responses": [
            "I'm an AI chatbot built with Python! I can use OpenAI GPT (with an API key) or my own local NLP engine.",
            "My name is Nexus 🤖 — a Python AI chatbot. I can answer questions, have a conversation, and demonstrate NLP concepts.",
        ],
    },
    "help": {
        "patterns": ["help", "what can you do", "capabilities", "features", "commands"],
        "responses": [
            "I can chat with you, answer general questions, and demonstrate NLP! Try asking me about:\n• Yourself or what I am\n• General knowledge topics\n• How I work\n• Or just say hello 😊",
        ],
    },
    "how_works": {
        "patterns": ["how do you work", "how are you built", "technology", "nlp", "machine learning", "ai"],
        "responses": [
            "Great question! I use two modes:\n1. **OpenAI GPT** — when an API key is set, I relay your messages to GPT for smart replies.\n2. **Local NLP** — my built-in engine uses TF-IDF similarity, intent classification, and rule-based matching to understand you without any external service.",
        ],
    },
    "joke": {
        "patterns": ["joke", "funny", "laugh", "humor", "make me laugh"],
        "responses": [
            "Why do programmers prefer dark mode? Because light attracts bugs! 🐛",
            "I asked an AI to tell me a joke. It said: 'Error 404: Humor not found.' 😄",
            "Why did the neural network go to school? To improve its learning rate! 📚",
        ],
    },
    "default": {
        "patterns": [],
        "responses": [
            "Interesting! Could you tell me more about that?",
            "I'm not sure I fully understand. Can you rephrase?",
            "That's a great topic! Unfortunately, my local knowledge is limited. Try enabling OpenAI for smarter answers.",
            "I'm still learning! Could you elaborate a bit more?",
        ],
    },
}


class NLPEngine:
    """Rule-based + TF-IDF chatbot engine."""

    def __init__(self):
        self.kb = KNOWLEDGE_BASE
        self._build_tfidf_index()

    # ------------------------------------------------------------------
    # TF-IDF helpers
    # ------------------------------------------------------------------

    def _tokenise(self, text: str) -> list[str]:
        return re.findall(r"[a-z]+", text.lower())

    def _tf(self, tokens: list[str]) -> dict[str, float]:
        count = Counter(tokens)
        total = len(tokens) or 1
        return {w: c / total for w, c in count.items()}

    def _build_tfidf_index(self):
        """Pre-compute TF-IDF vectors for each intent."""
        # Collect all pattern docs
        docs: list[tuple[str, list[str]]] = []
        for intent, data in self.kb.items():
            combined = " ".join(data["patterns"])
            docs.append((intent, self._tokenise(combined)))

        # IDF
        N = len(docs)
        df: Counter = Counter()
        for _, tokens in docs:
            for w in set(tokens):
                df[w] += 1
        self.idf = {w: math.log(N / (1 + f)) for w, f in df.items()}

        # Store TF-IDF vectors per intent
        self.vectors: dict[str, dict[str, float]] = {}
        for intent, tokens in docs:
            tf = self._tf(tokens)
            self.vectors[intent] = {w: tf[w] * self.idf.get(w, 0) for w in tf}

    def _cosine_sim(self, a: dict[str, float], b: dict[str, float]) -> float:
        keys = set(a) & set(b)
        if not keys:
            return 0.0
        dot = sum(a[k] * b[k] for k in keys)
        mag_a = math.sqrt(sum(v ** 2 for v in a.values()))
        mag_b = math.sqrt(sum(v ** 2 for v in b.values()))
        return dot / (mag_a * mag_b + 1e-9)

    # ------------------------------------------------------------------
    # Intent classification
    # ------------------------------------------------------------------

    def _classify(self, text: str) -> str:
        tokens = self._tokenise(text)
        tf = self._tf(tokens)
        query_vec = {w: tf[w] * self.idf.get(w, 0) for w in tf}

        best_intent, best_score = "default", 0.0
        for intent, vec in self.vectors.items():
            if intent == "default":
                continue
            score = self._cosine_sim(query_vec, vec)
            if score > best_score:
                best_score, best_intent = score, intent

        return best_intent if best_score > 0.05 else "default"

    # ------------------------------------------------------------------
    # Entity extraction (simple regex patterns)
    # ------------------------------------------------------------------

    def _extract_entities(self, text: str) -> dict:
        entities = {}
        # Email
        email = re.search(r"[\w.+-]+@[\w-]+\.[a-z]{2,}", text)
        if email:
            entities["email"] = email.group()
        # Number
        number = re.search(r"\b\d+\b", text)
        if number:
            entities["number"] = number.group()
        # URL
        url = re.search(r"https?://\S+", text)
        if url:
            entities["url"] = url.group()
        return entities

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def respond(self, user_input: str) -> str:
        intent = self._classify(user_input)
        entities = self._extract_entities(user_input)

        reply = random.choice(self.kb[intent]["responses"])

        # Personalise if entities found
        if "email" in entities:
            reply += f"\n\n*(I noticed an email address: {entities['email']})*"

        return reply
