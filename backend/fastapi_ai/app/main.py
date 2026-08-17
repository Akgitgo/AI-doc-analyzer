import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers import chat, classify, embed, entities, extract, search, summarize

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Models are lazy-loaded via lru_cache on first use rather than at boot, so
    # container startup stays fast; the first request per model pays the load cost.
    logger.info("AI service starting up.")
    yield
    logger.info("AI service shutting down.")


app = FastAPI(
    title="Document Intelligence AI Service",
    description=(
        "Internal microservice: OCR, chunking, embeddings, classification, "
        "entity extraction, summarization, and RAG chat. Not exposed publicly - "
        "sits behind the Django API on the internal network."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # internal service only; tighten if ever exposed
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(extract.router)
app.include_router(embed.router)
app.include_router(classify.router)
app.include_router(entities.router)
app.include_router(summarize.router)
app.include_router(chat.router)
app.include_router(search.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "fastapi_ai"}
