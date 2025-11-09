import os
from fastapi import FastAPI
from pydantic import BaseModel
from openai import OpenAI
from qdrant_client import QdrantClient

app = FastAPI()

# Variables desde Railway
OPENAI_API_KEY   = os.getenv("OPENAI_API_KEY", "")
QDRANT_URL       = os.getenv("QDRANT_URL", "")
QDRANT_API_KEY   = os.getenv("QDRANT_API_KEY", "")

# Clientes (inicializan si hay variables)
client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
qdrant = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY) if QDRANT_URL and QDRANT_API_KEY else None

@app.get("/health")
def health():
    return {"ok": True, "openai": bool(client), "qdrant": bool(qdrant)}

class AskIn(BaseModel):
    query: str

@app.post("/ask")
def ask(body: AskIn):
    if not client:
        return {"error": "OPENAI_API_KEY no está configurada"}
    msg = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role":"system","content":"Eres EstuDIIto. Responde en español de forma breve."},
            {"role":"user","content": f"Prueba de conectividad. Pregunta: {body.query}"}
        ],
        temperature=0.2,
        max_tokens=120
    )
    return {"answer": msg.choices[0].message.content}
