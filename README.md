RAG Demo – API de Consulta sobre Documentos Internos
==================================================

Este repositorio contiene una API REST mínima para consultar documentos internos
usando IA con enfoque RAG (Retrieval-Augmented Generation).

La interacción se realiza exclusivamente vía Swagger (FastAPI docs).

--------------------------------------------------
Objetivo
--------------------------------------------------

Demostrar cómo documentos internos pueden:
- Indexarse semánticamente
- Consultarse en lenguaje natural
- Mantener control total del conocimiento
- Evitar respuestas fuera de los documentos cargados

Este proyecto está pensado como demo técnica / ejecutiva.

--------------------------------------------------
Estructura real del proyecto
--------------------------------------------------

ragdemo/
├─ backend/
│  ├─ app.py              # API FastAPI (entrypoint)
│  ├─ rag_store.py        # Lógica RAG
│  ├─ .env.example        # Variables de entorno (NO subir .env real)
│  └─ .data/              # Estado runtime (vector_store_id)
├─ docs/
│  └─ politica-soporte.md # Documento de conocimiento
└─ README.md

--------------------------------------------------
Requisitos
--------------------------------------------------

- Python 3.11
- API Key de OpenAI
- Conexión a internet

--------------------------------------------------
Preparación del entorno
--------------------------------------------------

Desde la carpeta backend:

python -m venv .venv
.venv\Scripts\activate
pip install fastapi uvicorn python-dotenv openai

Crear archivo .env desde el ejemplo:

copy .env.example .env

Configurar el archivo .env:

OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
RAG_MODEL=gpt-4.1-mini

--------------------------------------------------
Puesta en marcha
--------------------------------------------------

Desde backend:

uvicorn app:app --reload

Abrir en el navegador:

http://127.0.0.1:8000/docs

--------------------------------------------------
Flujo correcto de uso
--------------------------------------------------

Paso 1: Inicializar base de conocimiento (una sola vez)

POST /kb/upload

Esto:
- Crea el vector store
- Indexa los documentos de /docs
- Guarda el vector_store_id localmente

Paso 2: Consultar documentos

POST /chat/ask

Body de ejemplo:

{
  "question": "¿Cuál es el SLA para urgente?"
}

--------------------------------------------------
Comportamiento esperado
--------------------------------------------------

- Si la respuesta está en el documento: responde
- Si no está: devuelve

No hay información disponible en la base de conocimiento.

La IA no inventa, no opina y no usa internet.

--------------------------------------------------
Notas importantes
--------------------------------------------------

- No subir .env, .venv ni .data al repositorio
- Si se cambian documentos, ejecutar nuevamente /kb/upload
- Swagger es la interfaz principal del sistema
