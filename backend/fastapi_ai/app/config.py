import os

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    internal_api_key: str = os.getenv("AI_SERVICE_API_KEY", "internal-service-key-change-me")
    chroma_host: str = os.getenv("CHROMA_HOST", "chromadb")
    chroma_port: int = int(os.getenv("CHROMA_PORT", "8000"))
    embedding_model_name: str = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    ner_model_name: str = os.getenv("NER_MODEL", "en_core_web_sm")
    summarization_model_name: str = os.getenv(
        "SUMMARIZATION_MODEL", "sshleifer/distilbart-cnn-12-6"
    )
    chunk_size_tokens: int = int(os.getenv("CHUNK_SIZE_TOKENS", "400"))
    chunk_overlap_tokens: int = int(os.getenv("CHUNK_OVERLAP_TOKENS", "50"))
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    classification_labels: list[str] = [
        "invoice", "contract", "resume", "report", "legal_filing",
        "financial_statement", "email", "policy_document", "other",
    ]

    class Config:
        env_file = ".env"


settings = Settings()
