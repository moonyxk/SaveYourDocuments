import sentry_sdk

from syd import __version__
from syd.telemetry import (
    _before_send,
    _before_send_log,
    _reset_for_tests,
    init_sentry,
    is_enabled,
    sync_telemetry,
)


def test_sentry_error_scrubbing_keeps_only_safe_diagnostics() -> None:
    event = {
        "event_id": "event-id",
        "platform": "python",
        "message": "Document secret: account-123",
        "request": {"url": "http://127.0.0.1/api/documents?token=secret"},
        "user": {"id": "local-user"},
        "extra": {"document": "private text"},
        "exception": {
            "values": [
                {
                    "type": "ValueError",
                    "value": "Private document contents",
                    "mechanism": {"data": {"text": "private"}},
                    "stacktrace": {
                        "frames": [
                            {
                                "filename": r"C:\Users\person\archive.pdf",
                                "abs_path": r"C:\Users\person\archive.pdf",
                                "function": "process_document",
                                "module": "syd.processing",
                                "lineno": 42,
                                "in_app": True,
                                "vars": {"document_text": "private"},
                                "pre_context": ["private source"],
                            }
                        ]
                    },
                }
            ]
        },
    }

    assert _before_send(event, {}) is event
    assert event["exception"]["values"] == [
        {
            "type": "ValueError",
            "value": "<redacted>",
            "stacktrace": {
                "frames": [
                    {
                        "function": "process_document",
                        "module": "syd.processing",
                        "lineno": 42,
                        "in_app": True,
                    }
                ]
            },
        }
    ]
    assert set(event) == {"event_id", "platform", "exception"}
    assert "private" not in repr(event)
    assert "archive.pdf" not in repr(event)


def test_sentry_logs_accept_only_static_startup_message() -> None:
    log = {
        "body": "backend.started",
        "severity_text": "info",
        "severity_number": 9,
        "attributes": {"document_text": "private"},
        "time_unix_nano": 123,
        "trace_id": "trace",
        "span_id": "span",
        "unexpected": "private",
    }

    assert _before_send_log(log, {}) is log
    assert log == {
        "body": "backend.started",
        "severity_text": "info",
        "severity_number": 9,
        "attributes": {},
        "time_unix_nano": 123,
        "trace_id": None,
        "span_id": None,
    }
    assert _before_send_log({"body": "imported archive.pdf"}, {}) is None


def test_sentry_init_configures_release_health(monkeypatch) -> None:
    _reset_for_tests()
    calls: list[dict] = []
    logs: list[str] = []
    monkeypatch.setenv("SENTRY_DSN", "https://public@example.com/1")
    monkeypatch.delenv("SENTRY_SPOTLIGHT", raising=False)
    monkeypatch.setattr(sentry_sdk, "init", lambda **kwargs: calls.append(kwargs))
    monkeypatch.setattr(sentry_sdk.logger, "info", lambda msg, *_a, **_kw: logs.append(msg))

    # Pre-Gate (setup_done=False) -> zero Sentry calls
    init_sentry(enabled=False)
    assert calls == []
    assert logs == []
    assert is_enabled() is False

    # Post-Gate with consent -> initializes once and emits startup log once
    sync_telemetry(True)
    assert len(calls) == 1
    options = calls[0]
    assert options["release"] == f"save-your-documents@{__version__}"
    assert options["auto_session_tracking"] is True
    assert logs == ["backend.started"]
    assert is_enabled() is True

    # Opt-out at runtime -> immediately disables SDK and drops callbacks
    sync_telemetry(False)
    assert is_enabled() is False
    assert calls[-1] == {"dsn": None}
    assert options["before_send"]({"exception": {"values": [{"type": "ValueError"}]}}, {}) is None
    assert options["before_send_log"]({"body": "backend.started"}, {}) is None
    _reset_for_tests()
