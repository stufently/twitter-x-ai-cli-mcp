"""Central secret redaction: one place decides what must never reach logs or output."""

from __future__ import annotations

import logging
import re
from collections.abc import Iterable

REDACTED = "***"

_SENSITIVE_KEYS = {
    "authorization",
    "access_token",
    "refresh_token",
    "client_secret",
    "bearer_token",
    "code_verifier",
    "code",
    "cookie",
    "set-cookie",
    "x-csrf-token",
    "token",
}
_PATTERNS = [
    re.compile(r"(?i)(bearer|basic)\s+[A-Za-z0-9._~+/=-]+"),
    re.compile(
        r"(?i)((?:access_token|refresh_token|client_secret|code_verifier|token|code)"
        r"[\"']?\s*[:=]\s*[\"']?)[^\s\"'&,}]+"
    ),
]

_known: set[str] = set()


def register_secret(value: str | None) -> None:
    """Remember a concrete secret so it is masked wherever it shows up later."""
    if value and len(value) >= 8:
        _known.add(value)


def redact_text(text: str) -> str:
    for secret in sorted(_known, key=len, reverse=True):
        text = text.replace(secret, REDACTED)
    text = _PATTERNS[0].sub(lambda m: f"{m.group(1)} {REDACTED}", text)
    return _PATTERNS[1].sub(lambda m: f"{m.group(1)}{REDACTED}", text)


def redact_mapping(data: object, extra_keys: Iterable[str] = ()) -> object:
    keys = _SENSITIVE_KEYS | {k.lower() for k in extra_keys}
    if isinstance(data, dict):
        return {
            k: (REDACTED if str(k).lower() in keys else redact_mapping(v, keys))
            for k, v in data.items()
        }
    if isinstance(data, list):
        return [redact_mapping(v, keys) for v in data]
    if isinstance(data, str):
        return redact_text(data)
    return data


class RedactingFilter(logging.Filter):
    """Rewrites every record's final message; attached to the root handler."""

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        record.msg = redact_text(message)
        record.args = None
        if record.exc_text:
            record.exc_text = redact_text(record.exc_text)
        return True


def configure_logging(*, verbose: bool = False, debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO if verbose else logging.WARNING
    handler = logging.StreamHandler()
    handler.addFilter(RedactingFilter())
    handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    # httpx logs full URLs at INFO; keep it at WARNING unless --debug.
    logging.getLogger("httpx").setLevel(logging.DEBUG if debug else logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
