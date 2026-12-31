import logging
import sys
from pathlib import Path
from typing import Any, Literal

import requests
from fastapi import FastAPI, HTTPException
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.tutor_routes import router as tutor_router

# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = PROJECT_ROOT / "scripts"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

# Import existing RAG pipeline
from rag_generation import MODEL_NAME, OLLAMA_URL, answer_question  # noqa: E402

# --------------------------------------------------
# APPLICATION
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CORPUS_COUNTS = {
    "bhagavad_gita": 5608,
    "ramayana": 23291,
    "mahabharata": 73659,
    "total": 102558,
}

app = FastAPI(
    title="GranthaSetu Sanskrit RAG API",
    description=(
        "Backend API for Sanskrit language and literature learning "
        "(Bhagavad Gita, Valmiki Ramayana, and Mahabharata)."
    ),
    version="1.1.0",
)

# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        # VS Code Live Server
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        # Existing React/Vite frontend
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register Sanskrit Tutor MongoDB Atlas router
app.include_router(tutor_router)

# --------------------------------------------------
# MODELS
# --------------------------------------------------

CorpusFilter = Literal["all", "bhagavad_gita", "ramayana", "mahabharata"]


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    language: str = "English"
    corpus: CorpusFilter = "all"


class AskResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict[str, Any]] = Field(default_factory=list)
    status: str = "completed"
    reference_validation: dict[str, Any] | None = None
    generation: dict[str, Any] | None = None


def _check_ollama_health() -> dict[str, Any]:
    tags_url = OLLAMA_URL.replace("/api/generate", "/api/tags")
    try:
        resp = requests.get(tags_url, timeout=2.0)
        resp.raise_for_status()
        models = [m.get("name") for m in resp.json().get("models", []) if m.get("name")]
        return {
            "reachable": True,
            "configured_model": MODEL_NAME,
            "model_loaded": any(MODEL_NAME in (name or "") for name in models),
        }
    except requests.RequestException as exc:
        logger.warning("Ollama health check failed: %s", exc)
        return {
            "reachable": False,
            "configured_model": MODEL_NAME,
            "model_loaded": False,
        }


# --------------------------------------------------
# ROUTES
# --------------------------------------------------


@app.get("/")
def home():
    return {
        "message": "GranthaSetu Sanskrit RAG API is running.",
        "status": "online",
        "total_records": CORPUS_COUNTS["total"],
    }


@app.get("/health")
def health():
    ollama_status = _check_ollama_health()
    return {
        "status": "healthy" if ollama_status["reachable"] else "degraded",
        "service": "GranthaSetu Sanskrit RAG API",
        "corpus": CORPUS_COUNTS,
        "ollama": ollama_status,
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    try:
        logger.info(
            "Received question (lang=%s, corpus=%s): %s",
            request.language,
            request.corpus,
            question,
        )

        result = answer_question(
            question,
            language=request.language,
        )

        # Optional soft filter when caller requests a specific scripture
        if request.corpus != "all" and isinstance(result.get("sources"), list):
            corpus_key = request.corpus.replace("_", " ")
            filtered_sources = [
                src
                for src in result["sources"]
                if corpus_key in str(src.get("source", "")).lower()
            ]
            if filtered_sources:
                result["sources"] = filtered_sources

        return jsonable_encoder(result)

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        msg = str(exc)
        logger.exception("RAG runtime error: %s", msg)
        if "timed out" in msg.lower():
            raise HTTPException(
                status_code=504,
                detail="Ollama generation timed out. Try a shorter question.",
            ) from exc
        if "connect to ollama" in msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Local Ollama service is unavailable. Please start Ollama and retry.",
            ) from exc
        raise HTTPException(
            status_code=500,
            detail="An error occurred while generating the answer.",
        ) from exc

    except Exception as exc:
        logger.exception("Error while processing the question.")
        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question.",
        ) from exc