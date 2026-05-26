from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import structlog

from app.config import settings
from app.models.database import init_db
from app.api.experiments import router as experiments_router
from app.api.training import router as training_router
from app.api.evaluation import router as evaluation_router
from app.api.comparison import router as comparison_router
from app.utils.logging import setup_logging

setup_logging()
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("finetune_eval_starting")
    await init_db()
    logger.info("finetune_eval_ready")
    yield
    logger.info("finetune_eval_shutdown")


app = FastAPI(
    title="FineTuneEval",
    description="Customer Support LLM Fine-Tuning & Evaluation Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(experiments_router, prefix="/api/v1")
app.include_router(training_router, prefix="/api/v1")
app.include_router(evaluation_router, prefix="/api/v1")
app.include_router(comparison_router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health_check():
    from datetime import datetime
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "FineTuneEval",
        "version": "1.0.0",
    }
