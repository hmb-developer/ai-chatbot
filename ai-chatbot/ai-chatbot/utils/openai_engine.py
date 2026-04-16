"""
utils/openai_engine.py
Thin wrapper around the OpenAI Chat Completions API.
"""

import os

try:
    from openai import OpenAI
    _OPENAI_AVAILABLE = True
except ImportError:
    _OPENAI_AVAILABLE = False


SYSTEM_PROMPT = """You are Nexus, a helpful and friendly AI assistant built with Python.
You are concise, accurate, and occasionally witty. 
When asked about your own nature, mention you're a Python AI chatbot.
Keep replies under 200 words unless detail is specifically requested."""


class OpenAIEngine:
    def __init__(self):
        self.enabled = _OPENAI_AVAILABLE and bool(os.environ.get("OPENAI_API_KEY"))
        if self.enabled:
            self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])

    def respond(self, history: list[dict]) -> str:
        if not self.enabled:
            return "OpenAI is not configured. Please set OPENAI_API_KEY."

        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=300,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return f"OpenAI error: {str(e)}"
