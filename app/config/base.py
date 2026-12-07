from pathlib import Path

from pydantic_settings import BaseSettings


class BaseConfig(BaseSettings):
    ENV: str = "dev"

    PREFIX_HEAD: str = "/api"

    APP_NAME: str = "rag-system"
    DEBUG: bool = False

    HOST: str = "0.0.0.0"
    PORT: int = 8000

    DB_URL: str = ("mysql+pymysql://root:123456@127.0.0.1:3306/rag_db")

    REDIS_HOST: str = "127.0.0.1"

    REDIS_PORT: int = 6379

    REDIS_DB: int = 0

    REDIS_PASSWORD: str = ""

    # ========================= #
    # AI 配置
    # ========================= #
    # Ollama
    OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
    # Chat Model
    # LLM_MODEL: str = "qwen2:1.5b"
    LLM_MODEL: str = "qwen2:latest"
    AGENT_MAX_ROUNDS: int = 4
    AGENT_MAX_TOOL_CALLS: int = 8
    AGENT_TIMEOUT_SECONDS: float = 180
    TOOL_TIMEOUT_SECONDS: float = 15
    WEB_SEARCH_TIMEOUT_SECONDS: int = 8
    WEB_SEARCH_MAX_RESULTS: int = 5
    # Embedding Model
    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    EMBEDDING_REVISION: str = "main"
    EMBEDDING_MODEL_PATH: Path = Path("model-dir/bge-m3")

    @property
    def embedding_model_path(self) -> Path:
        # Resolve relative paths against the project, not the launch directory.
        path = self.EMBEDDING_MODEL_PATH.expanduser()
        if not path.is_absolute():
            path = Path(__file__).resolve().parents[2] / path
        return path.resolve()
    # Temperature
    LLM_TEMPERATURE: float = 0.7
    # 最大召回数量
    RETRIEVAL_TOP_K: int = 3
    # Chunk Size
    CHUNK_SIZE: int = 500
    # Chunk Overlap
    CHUNK_OVERLAP: int = 50

    UPLOAD_DIR: str = "uploads"

    # 向量库类型
    VECTOR_STORE_TYPE: str = "chroma"

    # Chroma路径
    CHROMA_PERSIST_DIR: str = "./data/chroma"

    LOG_LEVEL: str = "INFO"

    JWT_SECRET_KEY: str = "rag-secret-key-123"
    JWT_ALGORITHM: str = "HS256"

    # token过期时间（分钟）
    JWT_EXPIRE_MINUTES: int = 60

    class Config:
        env_file = ".env"
