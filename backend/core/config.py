from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # App
    app_env: str = "development"
    app_secret_key: str = "dev-secret-key"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_version: str = "1.0.0"
    log_level: str = "INFO"
    backend_url: str = "http://localhost:8000"

    # AI Providers
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    google_api_key: str = ""
    groq_api_key: str = ""
    cohere_api_key: str = ""

    # Vector DB
    zilliz_cloud_uri: str = ""
    zilliz_cloud_api_key: str = ""

    # Relational DB
    database_url: str = ""
    database_url_sync: str = ""

    # Observability — Langfuse (LLM debug / prompt replay)
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    # Observability — Datadog (APM + Metrics + Logs + LLM Observability)
    dd_api_key: str = ""
    dd_site: str = "datadoghq.com"          # datadoghq.com or datadoghq.eu
    dd_service: str = "legal-intel-agent"
    dd_env: str = ""                         # falls back to app_env if empty
    dd_agent_host: str = "localhost"         # Docker: "datadog-agent", Cloud: "localhost"
    dd_agent_port: int = 8126               # APM trace port
    dd_dogstatsd_port: int = 8125           # DogStatsD metrics port
    dd_log_level: str = "WARN"             # DD internal log level (keep quiet)
    dd_trace_enabled: bool = True
    dd_llm_observability_enabled: bool = True

    # Feature flags
    enable_vision_processing: bool = True
    enable_regulatory_monitoring: bool = True
    enable_auto_review: bool = False
    debate_threshold_complexity: str = "high"

    # Milvus collection names
    contracts_collection: str = "legal_contracts"
    regulatory_collection: str = "regulatory_documents"
    cache_collection: str = "semantic_cache"

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200
    max_chunks_per_doc: int = 500

    # Retrieval
    retrieval_top_k: int = 10
    rerank_top_k: int = 5
    cache_similarity_threshold: float = 0.92

    # Regulatory
    regulatory_sources: str = ""
    regulatory_check_interval_hours: int = 24

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def regulatory_source_list(self) -> list[str]:
        if not self.regulatory_sources:
            return []
        return [s.strip() for s in self.regulatory_sources.split(",") if s.strip()]

    @property
    def effective_dd_env(self) -> str:
        """Use explicit DD_ENV if set, otherwise fall back to APP_ENV."""
        return self.dd_env if self.dd_env else self.app_env


settings = Settings()
