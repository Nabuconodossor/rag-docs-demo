import os
import time
from pathlib import Path
from openai import OpenAI

# -------------------------------------------------------------------
# Paths
# -------------------------------------------------------------------
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / ".data"
DATA_DIR.mkdir(exist_ok=True)

VECTOR_STORE_ID_FILE = DATA_DIR / "vector_store_id.txt"


# -------------------------------------------------------------------
# OpenAI client (lazy / seguro)
# -------------------------------------------------------------------
def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY no está definido. "
            "Revisa backend/.env o define $env:OPENAI_API_KEY"
        )
    return OpenAI(api_key=api_key)


# -------------------------------------------------------------------
# Vector Store helpers
# -------------------------------------------------------------------
def get_or_create_vector_store_id() -> str:
    if VECTOR_STORE_ID_FILE.exists():
        return VECTOR_STORE_ID_FILE.read_text(encoding="utf-8").strip()

    client = get_client()
    vs = client.vector_stores.create(name="demo-rag-kb")

    VECTOR_STORE_ID_FILE.write_text(vs.id, encoding="utf-8")
    return vs.id


def upload_file_for_search(file_path: str) -> str:
    client = get_client()

    with open(file_path, "rb") as f:
        uploaded = client.files.create(
            file=f,
            purpose="assistants"
        )

    return uploaded.id


def attach_file_to_vector_store(vector_store_id: str, file_id: str) -> str:
    client = get_client()

    vs_file = client.vector_stores.files.create(
        vector_store_id=vector_store_id,
        file_id=file_id,
    )

    return vs_file.id


def wait_until_indexed(
    vector_store_id: str,
    vector_store_file_id: str,
    timeout_s: int = 180,
) -> None:
    client = get_client()

    start = time.time()
    while True:
        vs_file = client.vector_stores.files.retrieve(
            vector_store_id=vector_store_id,
            file_id=vector_store_file_id,
        )

        status = getattr(vs_file, "status", None)
        if status in ("completed", "ready"):
            return

        if time.time() - start > timeout_s:
            raise TimeoutError(
                f"Indexación no completó a tiempo. status={status}"
            )

        time.sleep(2)
