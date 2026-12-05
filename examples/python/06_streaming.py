"""Example 6 - Stream a reply as it's generated (OpenAI format).

What it does
    Sets "stream": true and reads the Server-Sent Events stream line by line,
    printing text as it arrives. Useful for chat-style apps.

Good to know
    Streaming costs the same tokens as a normal request; it only feels faster.
    Not every model supports streaming. The portal's Test Config page
    (https://askwashu-api.wustl.edu/) shows which ones do.

Run it
    python 06_streaming.py
"""
import json
import os

from washu_ai import WashUAI

client = WashUAI()
model = os.environ.get("WASHU_AI_MODEL", "YOUR_MODEL_ID")
url = client.url_for(model, stream=True)

resp = client.post(url, {
    "model": model,
    "stream": True,
    "messages": [{"role": "user", "content": "Write a haiku about research computing."}],
}, stream=True)

# Server-Sent Events: each useful line looks like  data: {...json...}
for line in resp.iter_lines(decode_unicode=True):
    if not line or not line.startswith("data:"):
        continue
    data = line[len("data:"):].strip()
    if data == "[DONE]":
        break
    chunk = json.loads(data)
    for choice in chunk.get("choices", []):
        print((choice.get("delta") or {}).get("content") or "", end="", flush=True)
print()
