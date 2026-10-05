"""Normalize what humans and agents paste: post URLs, @handles, numeric IDs."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from twitter_x_ai_cli_mcp.exceptions import XValidationError

_ID = re.compile(r"^\d{1,19}$")
_USERNAME = re.compile(r"^[A-Za-z0-9_]{1,15}$")
_POST_HOSTS = {
    "x.com",
    "www.x.com",
    "mobile.x.com",
    "twitter.com",
    "www.twitter.com",
    "mobile.twitter.com",
}
_STATUS_PATH = re.compile(r"^/(?:[A-Za-z0-9_]{1,15}|i(?:/web)?)/status(?:es)?/(\d{1,19})(?:/|$)")


def parse_post_id(value: str) -> str:
    """Return the numeric post ID from an ID or an x.com / twitter.com status URL."""
    raw = value.strip()
    if _ID.match(raw):
        return raw
    candidate = raw if "://" in raw else f"https://{raw}"
    parsed = urlparse(candidate)
    if (parsed.hostname or "").lower() in _POST_HOSTS:
        match = _STATUS_PATH.match(parsed.path)
        if match:
            return match.group(1)
    raise XValidationError(f"Not a post ID or x.com status URL: {value!r}")


def normalize_username(value: str) -> str:
    """Strip whitespace, a leading @ and an x.com profile URL down to the handle."""
    raw = value.strip()
    if "://" in raw or raw.lower().startswith(("x.com/", "twitter.com/", "www.")):
        parsed = urlparse(raw if "://" in raw else f"https://{raw}")
        if (parsed.hostname or "").lower() in _POST_HOSTS:
            raw = parsed.path.strip("/").split("/", 1)[0]
    raw = raw.removeprefix("@")
    if not _USERNAME.match(raw):
        raise XValidationError(f"Not a valid X username: {value!r}")
    return raw


def is_user_id(value: str) -> bool:
    return bool(_ID.match(value.strip()))
