import json
import logging
import sys

from datetime import datetime, timezone

from app.core.config import get_settings


class JSONFormatter(logging.Formatter):
    """Convert application log records into JSON."""

    def format(self, record: logging.LogRecord) -> str:
        """Include the event timestamp, severity and message."""

        log_data = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data, ensure_ascii=False)


def configure_logging() -> None:
    """Configure logging based on the application settings."""

    settings = get_settings()

    handler = logging.StreamHandler(sys.stdout)

    if settings.log_format == "json":
        handler.setFormatter(JSONFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(message)s"
            )
        )

    logger = logging.getLogger("app")

    logger.setLevel(settings.log_level)
    # Avoid duplicate handlers when logging is reconfigured.
    logger.handlers.clear()
    logger.addHandler(handler)
    # Prevent records from being logged again by parent loggers.
    logger.propagate = False
