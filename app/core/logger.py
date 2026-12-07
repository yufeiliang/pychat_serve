import os
import logging

from logging.handlers import (
    TimedRotatingFileHandler
)

# 日志目录
LOG_DIR = "logs"

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# 日志格式
LOG_FORMAT = (
    "%(asctime)s"
    " | %(levelname)s"
    " | %(filename)s"
    ":%(lineno)d"
    " | %(message)s"
)

formatter = logging.Formatter(
    LOG_FORMAT
)

# 获取logger
logger = logging.getLogger("app")

# 日志等级
logger.setLevel(logging.INFO)

# 防止重复日志
logger.propagate = False

# 控制台日志
console_handler = logging.StreamHandler()

console_handler.setFormatter(
    formatter
)

logger.addHandler(console_handler)

# 普通日志
app_handler = TimedRotatingFileHandler(
    filename="logs/app.log",
    when="midnight",
    interval=1,
    backupCount=7,
    encoding="utf-8"
)

app_handler.setFormatter(
    formatter
)

logger.addHandler(app_handler)

# 错误日志
error_handler = TimedRotatingFileHandler(
    filename="logs/error.log",
    when="midnight",
    interval=1,
    backupCount=30,
    encoding="utf-8"
)

error_handler.setLevel(
    logging.ERROR
)

error_handler.setFormatter(
    formatter
)

logger.addHandler(error_handler)
