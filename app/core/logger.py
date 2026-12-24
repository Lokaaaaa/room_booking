import logging

import structlog


def setup_logging() -> None:
    structlog.configure(
        processors=[
            # Подтягивает request_id и другие переменные из контекста текущей задачи
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            # format_exc_info автоматически разворачивает полный Traceback при вызове logger.exception()
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )
