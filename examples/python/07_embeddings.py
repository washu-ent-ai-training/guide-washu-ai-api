"""Example 7 - Create an embedding (text -> vector of numbers).

What it does
    Converts a piece of text into a vector you can use for semantic search,
    clustering, or finding similar documents.

Before you run it
    Set WASHU_AI_MODEL to an embedding model ID from the portal's Test Config
    page (https://askwashu-api.wustl.edu/). Chat models won't work here.

Run it
    python 07_embeddings.py
"""
import os

from washu_ai import WashUAI

client = WashUAI()
model = os.environ.get("WASHU_AI_MODEL", "YOUR_EMBEDDING_MODEL_ID")
url = client.url_for(model)            # e.g. <model base_url>/embeddings

resp = client.post(url, {"model": model, "input": "Hello, world!"})
vector = resp.json()["data"][0]["embedding"]
print(f"Dimensions: {len(vector)}, first 5: {vector[:5]}")
