"""Structured (JSON) logging for Cloud Run / Cloud Logging.

Cloud Run collects everything the app writes to stdout. If a line is valid JSON,
Cloud Logging stores it as a *structured* entry (jsonPayload) instead of plain text,
so you can filter on fields, e.g.  jsonPayload.endpoint="/add"  or  severity>=ERROR.

Special field names Cloud Logging understands:
  "severity"  -> the log level shown in the Logs Explorer (INFO, WARNING, ERROR...)
  "message"   -> the main text of the entry. If it contains a Python stack trace,
                 Error Reporting automatically groups it as an error.
"""

import json
import logging
import sys


class JsonFormatter(logging.Formatter):
    """Turn a Python log record into one JSON line."""

    def format(self, record: logging.LogRecord) -> str:
        entry = {
            "severity": record.levelname,  # Python's level names match Cloud Logging's
            "message": record.getMessage(),
            "logger": record.name,
        }

        # Extra key/value fields: logger.info("msg", extra={"fields": {"a": 1}})
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            entry.update(fields)

        # If an exception is being logged, append the stack trace to the message,
        # which is what Error Reporting looks for.
        if record.exc_info:
            entry["message"] += "\n" + self.formatException(record.exc_info)

        return json.dumps(entry, default=str)


def setup_logging(level: str = "INFO") -> None:
    """Send all logs (ours and uvicorn's) to stdout as JSON."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())

    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)

    # uvicorn sets up its own plain-text handlers; remove them and let its messages
    # flow up to the root logger, so they come out as JSON too.
    for name in ("uvicorn", "uvicorn.error"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers[:] = []
        uvicorn_logger.propagate = True

    # Turn off uvicorn's per-request "access log": Cloud Run already writes a
    # request log for every request (method, URL, status, latency), so it would
    # only be a duplicate.
    logging.getLogger("uvicorn.access").disabled = True
