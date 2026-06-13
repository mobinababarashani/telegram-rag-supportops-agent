from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_provider: str = "openrouter"
    embedding_provider: str = "openrouter"

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    openrouter_chat_model: str = "deepseek/deepseek-chat-v3-0324:free"
    openrouter_embedding_model: str = "nvidia/llama-nemotron-embed-vl-1b-v2:free"

    chroma_db_path: str = "./chroma_db"
    knowledge_base_path: str = "./knowledge_base"

    rag_top_k: int = 4
    rag_min_confidence: float = 0.45

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )


settings = Settings()
