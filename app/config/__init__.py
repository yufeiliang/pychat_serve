import os

from app.config.dev import DevConfig
from app.config.prod import ProdConfig


def get_config():
    env = os.getenv("ENV", "dev").lower()

    if env == "prod":
        return ProdConfig()

    return DevConfig()


settings = get_config()