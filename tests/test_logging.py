import json
import logging
import sys

from app.logging_config import JsonFormatter


def make_record(msg, level=logging.INFO, fields=None, exc_info=None):
    record = logging.LogRecord("test", level, __file__, 1, msg, None, exc_info)
    if fields is not None:
        record.fields = fields
    return record


def test_log_line_is_json_with_severity_and_fields():
    line = JsonFormatter().format(make_record("hello", fields={"a": 1, "path": "/add"}))
    entry = json.loads(line)  # must be valid JSON, or Cloud Logging stores it as plain text
    assert entry["severity"] == "INFO"
    assert entry["message"] == "hello"
    assert entry["a"] == 1
    assert entry["path"] == "/add"


def test_exception_stack_trace_is_in_message():
    try:
        raise ValueError("boom")
    except ValueError:
        record = make_record("failed", level=logging.ERROR, exc_info=sys.exc_info())

    entry = json.loads(JsonFormatter().format(record))
    assert entry["severity"] == "ERROR"
    assert "Traceback" in entry["message"]
    assert "ValueError: boom" in entry["message"]
