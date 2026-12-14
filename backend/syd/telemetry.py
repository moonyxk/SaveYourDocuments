"""Privacy-restricted Sentry telemetry for the local backend."""

from __future__ import annotations

import os
from typing import Any

import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.logging import LoggingIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration

from . import __version__

_SAFE_EVENT_FIELDS = frozenset(
    {"event_id", "timestamp", "platform", "level", "release", "environment", "sdk", "exception"}
)
_SAFE_FRAME_FIELDS = frozenset({"function", "module", "lineno", "in_app"})
_SAFE_LOG_FIELDS = frozenset(
    {
        "severity_text",
        "severity_number",
        "body",
        "attributes",
        "time_unix_nano",
        "trace_id",
        "span_id",
    }
)
_SAFE_LOGS = frozenset({"backend.started"})

_enabled: bool = False
_initialized: bool = False
_startup_logged: bool = False


def is_enabled() -> bool:
    return _enabled


def _reset_for_tests() -> None:
    global _enabled, _initialized, _startup_logged
    _enabled = False
    _initialized = False
    _startup_logged = False
    sentry_sdk.init(dsn=None)


def _scrub_exception(exception: Any) -> bool:
    if not isinstance(exception, dict) or not isinstance(exception.get("values"), list):
        return False

    safe_values = []
    for value in exception["values"]:
        if not isinstance(value, dict):
            continue
        safe_value: dict[str, Any] = {}
        if isinstance(value.get("type"), str):
            safe_value["type"] = value["type"]
        safe_value["value"] = "<redacted>"

        stacktrace = value.get("stacktrace")
        if isinstance(stacktrace, dict):
            frames = stacktrace.get("frames")
            safe_frames = []
            if isinstance(frames, list):
                for frame in frames:
                    if isinstance(frame, dict):
                        safe_frames.append(
                            {
                                key: frame[key]
                                for key in _SAFE_FRAME_FIELDS
                                if key in frame and isinstance(frame[key], (str, int, bool))
                            }
                        )
            safe_value["stacktrace"] = {"frames": safe_frames}
        safe_values.append(safe_value)

    if not safe_values:
        return False
    exception.clear()
    exception["values"] = safe_values
    return True


def _before_send(event: dict[str, Any], _hint: dict[str, Any]) -> dict[str, Any] | None:
    if not _scrub_exception(event.get("exception")):
        return None
    for key in tuple(event):
        if key not in _SAFE_EVENT_FIELDS:
            event.pop(key, None)
    return event


def _before_send_log(log: dict[str, Any], _hint: dict[str, Any]) -> dict[str, Any] | None:
    if log.get("body") not in _SAFE_LOGS:
        return None
    log["body"] = "backend.started"
    log["severity_text"] = "info"
    log["severity_number"] = 9
    log["attributes"] = {}
    log["trace_id"] = None
    log["span_id"] = None
    for key in tuple(log):
        if key not in _SAFE_LOG_FIELDS:
            log.pop(key, None)
    return log


def sync_telemetry(enabled: bool) -> None:
    global _enabled, _initialized, _startup_logged
    if not enabled:
        _enabled = False
        if _initialized:
            sentry_sdk.init(dsn=None)
            _initialized = False
        return

    dsn = os.environ.get("SENTRY_DSN") or None
    if not dsn and not os.environ.get("SENTRY_SPOTLIGHT"):
        _enabled = False
        return

    _enabled = True
    if not _initialized:
        sentry_sdk.init(
            dsn=dsn,
            release=f"save-your-documents@{__version__}",
            auto_session_tracking=True,
            integrations=[
                FastApiIntegration(),
                StarletteIntegration(),
                LoggingIntegration(level=None, event_level=None, breadcrumb_level=None),
            ],
            max_breadcrumbs=0,
            before_breadcrumb=lambda _crumb, _hint: None,
            before_send=lambda ev, h: _before_send(ev, h) if _enabled else None,
            before_send_log=lambda lg, h: _before_send_log(lg, h) if _enabled else None,
            data_collection={
                "user_info": False,
                "cookies": {"mode": "off"},
                "http_headers": {"request": {"mode": "off"}},
                "http_bodies": [],
                "url_query_params": {"mode": "off"},
                "database_query_data": False,
                "queues": False,
                "graphql": {"document": False, "variables": False},
                "gen_ai": {"inputs": False, "outputs": False},
                "mcp": {"inputs": False, "outputs": False},
                "stack_frame_variables": False,
                "frame_context_lines": 0,
            },
        )
        _initialized = True
    if not _startup_logged:
        _startup_logged = True
        sentry_sdk.logger.info("backend.started")


def init_sentry(*, enabled: bool = True) -> None:
    sync_telemetry(enabled)
