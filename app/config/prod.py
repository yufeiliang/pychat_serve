from app.config.base import BaseConfig


class ProdConfig(BaseConfig):
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"