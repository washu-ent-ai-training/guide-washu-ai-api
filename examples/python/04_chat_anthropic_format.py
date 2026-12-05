"""Example 4 - Chat using the Anthropic Messages format (Claude models).

What it does
    Same question as Example 3, sent in the Anthropic format. Differences from
    the OpenAI format:
      * max_tokens is required.
      * The system prompt is a top-level "system" field, not a message.
      * The reply is a list of content blocks; text blocks are joined here.

Before you run it
    Set WASHU_AI_MODEL to a Claude model ID from the portal's Test Config page
    (https://askwashu-api.wustl.edu/).

Request shape
    POST <model base_url from discovery>/messages
    {"model": "...", "max_tokens": 1024, "messages": [...]}

Run it
    python 04_chat_anthropic_format.py
"""
import os

from washu_ai import WashUAI

client = WashUAI()
model = os.environ.get("WASHU_AI_MODEL", "YOUR_CLAUDE_MODEL_ID")
url = client.url_for(model)            # e.g. <model base_url>/messages

resp = client.post(url, {
    "model": model,
    "max_tokens": 1024,
    "system": "You are a concise assistant.",
    "messages": [{"role": "user", "content": "In one sentence, what is an API gateway?"}],
})
body = resp.json()
print("".join(block.get("text", "") for block in body["content"]))
usage = body.get("usage", {})
print("Tokens used:", {k: usage.get(k) for k in ("prompt_tokens", "completion_tokens", "total_tokens") if k in usage})
