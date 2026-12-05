"""Example 5 - Chat using the Gemini format (Google models).

What it does
    Same question again, in Google's format: a "contents" list where each
    entry has a role and a list of "parts".

Before you run it
    Set WASHU_AI_MODEL to a Gemini model ID from the portal's Test Config page
    (https://askwashu-api.wustl.edu/).

Request shape
    POST <model base_url from discovery>/generateContent
    {"model": "...", "contents": [{"role": "user", "parts": [{"text": "..."}]}]}

Run it
    python 05_chat_gemini_format.py
"""
import os

from washu_ai import WashUAI

client = WashUAI()
model = os.environ.get("WASHU_AI_MODEL", "YOUR_GEMINI_MODEL_ID")
url = client.url_for(model)            # e.g. <model base_url>/generateContent

resp = client.post(url, {
    "model": model,
    "contents": [{"role": "user", "parts": [{"text": "In one sentence, what is an API gateway?"}]}],
})
body = resp.json()
print(body["candidates"][0]["content"]["parts"][0]["text"])
