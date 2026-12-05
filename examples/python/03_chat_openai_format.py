"""Example 3 - Chat using the OpenAI format (for example, GPT models).

What it does
    Sends a system message and one user question, then prints the reply and the
    token usage (which is what you're billed for).

Before you run it
    Set WASHU_AI_MODEL in .env to an OpenAI-format model ID from the portal's
    Test Config page (https://askwashu-api.wustl.edu/). Each model is listed with its API format.

Request shape
    POST <model base_url from discovery>/chat/completions
    {"model": "...", "messages": [{"role": "user", "content": "..."}]}

Run it
    python 03_chat_openai_format.py
"""
import os

from washu_ai import WashUAI

client = WashUAI()
model = os.environ.get("WASHU_AI_MODEL", "YOUR_MODEL_ID")
url = client.url_for(model)            # e.g. <model base_url>/chat/completions

resp = client.post(url, {
    "model": model,
    "messages": [
        {"role": "system", "content": "You are a concise assistant."},
        {"role": "user", "content": "In one sentence, what is an API gateway?"},
    ],
})
body = resp.json()
print(body["choices"][0]["message"]["content"])
usage = body.get("usage", {})
print("Tokens used:", {k: usage.get(k) for k in ("prompt_tokens", "completion_tokens", "total_tokens") if k in usage})
