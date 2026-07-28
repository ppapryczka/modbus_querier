from typing import Literal

import structlog
from pydantic_settings import BaseSettings


class Config(BaseSettings):
    mongodb_host: str
    mongodb_port: int
    api_port: int = 5000
    log_level: Literal["critical", "error", "warning", "info", "debug"] = "info"

    page_size: int = 100


CONFIG = Config()


def setup_logging():
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.TimeStamper(fmt="%Y-%m-%d %H:%M:%S", utc=False),
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(CONFIG.log_level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=False,
    )


setup_logging()
