"""Logging configuration for enterprise contact center.

Capstone Deliverable: Structured JSON logging setup.
"""

import json
import logging
from datetime import datetime


class JSONFormatter(logging.Formatter):
    """JSON formatter for structured logging."""

    def format(self, record):
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module
        }

        # Add extra fields
        extras = [
            "call_id", "customer_id", "function_name",
            "duration_ms", "ticket_id", "error_type"
        ]
        for key in extras:
            if hasattr(record, key):
                log_data[key] = getattr(record, key)

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger.

    Args:
        name: Logger name

    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(JSONFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger


# Security logger - separate for audit purposes
_security_logger = None


def get_security_logger() -> logging.Logger:
    """Get the security audit logger."""
    global _security_logger

    if _security_logger is None:
        _security_logger = logging.getLogger("security")
        handler = logging.FileHandler("security.log")
        handler.setFormatter(JSONFormatter())
        _security_logger.addHandler(handler)
        _security_logger.setLevel(logging.INFO)

    return _security_logger


def log_security_event(event_type: str, data: dict):
    """Log a security event.

    Args:
        event_type: Type of security event
        data: Event data (sensitive fields will be excluded)
    """
    logger = get_security_logger()

    # Remove sensitive fields
    sensitive = ["pin", "password", "ssn", "card_number", "cvv"]
    safe_data = {k: v for k, v in data.items() if k not in sensitive}

    logger.info(f"{event_type}: {json.dumps(safe_data)}")
