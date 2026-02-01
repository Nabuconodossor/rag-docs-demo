from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from openai import OpenAI
from dotenv import load_dotenv
import os
from pathlib import Path

# -------------------------------------------------
# ENV / CONFIG
# -------------------------------------------------
BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("RAG_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY no está definido en backend/.env")

client = OpenAI(api_key=OPENAI_API_KEY)

DOCS_DIR = BASE_DIR.parent / "docs"
DATA_DIR = BASE_DIR / ".data"
DATA_DIR.mkdir(exist_ok=True)
VS_ID_PATH = DATA_DIR / "vector_store_id.txt"

# -------------------------------------------------
# Persistencia simple del vector_store_id
# -------------------------------------------------
def load_vector_store_id() -> str | None:
    if VS_ID_PATH.exists():
        val = VS_ID_PATH.read_text(encoding="utf-8").strip()
        return val or None
    return None

def save_vector_store_id(vs_id: str) -> None:
    VS_ID_PATH.write_text(vs_id, encoding="utf-8")

VECTOR_STORE_ID: str | None = load_vector_store_id()

# -------------------------------------------------
# FASTAPI
# -------------------------------------------------
app = FastAPI(title="RAG Demo", version="1.1")

# -------------------------------------------------
# MODELOS
# -------------------------------------------------
class AskRequest(BaseModel):
    question: str

# -------------------------------------------------
# ENDPOINTS
# -------------------------------------------------
@app.get("/")
def root():
    return {
        "status": "ok",
        "model": MODEL,
        "vector_store_id": VECTOR_STORE_ID,
        "docs": "/docs"
    }


@app.post("/kb/upload")
def upload_kb():
    """
    Crea (si no existe) un vector store y sube todos los .md desde /docs.
    Persiste el vector_store_id en backend/.data/vector_store_id.txt
    """
    global VECTOR_STORE_ID

    if not DOCS_DIR.exists():
        raise HTTPException(status_code=400, detail="La carpeta /docs no existe")

    md_files = list(DOCS_DIR.glob("*.md"))
    if not md_files:
        raise HTTPException(status_code=400, detail="No hay archivos .md en /docs")

    # Si ya hay VS, lo reutilizamos (demo). Si quieres reindex total, agrega un /kb/reset.
    if not VECTOR_STORE_ID:
        vector_store = client.vector_stores.create(name="rag-demo-store")
        VECTOR_STORE_ID = vector_store.id
        save_vector_store_id(VECTOR_STORE_ID)

    uploaded = []

    for md_file in md_files:
        with open(md_file, "rb") as f:
            file = client.files.create(file=f, purpose="assistants")

        client.vector_stores.files.create(
            vector_store_id=VECTOR_STORE_ID,
            file_id=file.id
        )

        uploaded.append({"path": str(md_file), "file_id": file.id})

    return {"ok": True, "vector_store_id": VECTOR_STORE_ID, "files": uploaded}


@app.post("/chat/ask")
def chat_ask(req: AskRequest):
    """
    Pregunta al modelo usando RAG (file_search)
    """
    if not VECTOR_STORE_ID:
        raise HTTPException(status_code=400, detail="Vector store no inicializado. Llama primero a /kb/upload")

    system_prompt = (
        "Eres un asistente de soporte interno. Responde SOLO usando la información de los documentos cargados.\n"
        "Si no encuentras la respuesta en los documentos, responde exactamente:\n"
        "No hay información disponible en la base de conocimiento."
    )

    try:
        response = client.responses.create(
            model=MODEL,
            input=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": req.question},
            ],
            tools=[{
                "type": "file_search",
                "vector_store_ids": [VECTOR_STORE_ID],
            }],
            max_output_tokens=500,
        )

        answer = (response.output_text or "").strip()
        if not answer:
            answer = "No hay información disponible en la base de conocimiento."

        return {"answer": answer, "vector_store_id": VECTOR_STORE_ID}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
