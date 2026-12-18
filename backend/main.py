import logging
import sys
from pathlib import Path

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

sys.path.insert(0, str(SCRIPTS_DIR))

# Import existing RAG pipeline
from rag_generation import answer_question

# --------------------------------------------------
# APPLICATION
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Sanskrit RAG API",
    description="Backend API for Sanskrit language and literature learning.",
    version="1.0.0",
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
# REQUEST MODEL
# --------------------------------------------------

class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    language: str = "English"

# --------------------------------------------------
# ROUTES
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Sanskrit RAG API is running.",
        "status": "online",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Sanskrit RAG API",
    }


@app.post("/ask")
def ask_question(request: AskRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty.",
        )

    try:
        logger.info("Received question: %s", question)

        # Call the existing RAG pipeline
        result = answer_question(
            question,
            language=request.language,
        )

        return jsonable_encoder(result)

    except Exception:
        logger.exception("Error while processing the question.")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your question.",
        )