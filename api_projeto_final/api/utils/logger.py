import logging
from logging.config import dictConfig
from api.config.settings import LogConfig

def configure_logging():
    dictConfig(LogConfig().dict())

def get_logger(name: str = "StrokeAPI"):
    return logging.getLogger(name)