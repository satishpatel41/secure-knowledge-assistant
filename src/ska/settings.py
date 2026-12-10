from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """OpenAI is the primary and documented path for production/C2 eval."""

    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: str | None = Field(default=None, validation_alias="OPENAI_API_KEY")
    openai_embedding_model: str = Field(
        default="text-embedding-3-small",
        validation_alias="OPENAI_EMBEDDING_MODEL",
    )
    openai_chat_model: str = Field(
        default="gpt-4o-mini",
        validation_alias="OPENAI_CHAT_MODEL",
    )
    skip_openai_check: bool = Field(default=False, validation_alias="SKIP_OPENAI_CHECK")
    data_dir: Path = Field(default=ROOT / "data", validation_alias="SKA_DATA_DIR")
    index_dir: Path = Field(default=ROOT / "data" / "index", validation_alias="SKA_INDEX_DIR")
    audit_log: Path = Field(
        default=ROOT / "data" / "logs" / "audit.jsonl",
        validation_alias="SKA_AUDIT_LOG",
    )
    sample_docs_dir: Path = Field(default=ROOT / "data" / "sample_docs")
    api_port: int = Field(default=8000, validation_alias="API_PORT")
    mcp_port: int = Field(default=8001, validation_alias="MCP_PORT")
    revoked_api_keys: str = Field(default="", validation_alias="REVOKED_API_KEYS")
    handbook_chunk_level: str = Field(default="subsection")  # subsection | chapter

    def resolved_sample_docs(self) -> Path:
        p = self.sample_docs_dir
        if not p.is_absolute():
            p = ROOT / p
        return p

    def resolved_index_dir(self) -> Path:
        p = self.index_dir
        if not p.is_absolute():
            p = ROOT / p
        return p

    def openai_configured(self) -> bool:
        return bool(self.openai_api_key and self.openai_api_key.strip())

    def require_openai_for_eval(self) -> None:
        if self.skip_openai_check:
            return
        if not self.openai_configured():
            raise RuntimeError(
                "OPENAI_API_KEY is required for full C2 evaluation. "
                "Set SKIP_OPENAI_CHECK=true only for offline retrieval smoke tests."
            )

    def revoked_keys_set(self) -> set[str]:
        if not self.revoked_api_keys.strip():
            return set()
        return {k.strip() for k in self.revoked_api_keys.split(",") if k.strip()}


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if os.environ.get("SKA_ROOT"):
        pass
    return s