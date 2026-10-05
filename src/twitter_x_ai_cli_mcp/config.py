"""Settings: platform config dir + environment. No secrets are ever written to the config file."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field, replace
from pathlib import Path
from typing import Any

from platformdirs import user_config_dir

from twitter_x_ai_cli_mcp.exceptions import XConfigError

APP_NAME = "twitter-x-ai-cli-mcp"
DEFAULT_API_BASE = "https://api.x.com"
DEFAULT_AUTHORIZE_URL = "https://x.com/i/oauth2/authorize"
DEFAULT_REDIRECT_URI = "http://127.0.0.1:8765/callback"

# Keys allowed in config.json. Anything secret-looking is refused on save.
_FILE_KEYS = {"client_id", "redirect_uri", "api_base", "token_store", "timeout"}
_SECRET_KEYS = {"client_secret", "access_token", "refresh_token", "bearer_token"}


def config_dir() -> Path:
    override = os.environ.get("X_AI_CONFIG_DIR")
    return Path(override) if override else Path(user_config_dir(APP_NAME, appauthor=False))


def config_path() -> Path:
    return config_dir() / "config.json"


@dataclass(frozen=True)
class Settings:
    client_id: str | None = None
    client_secret: str | None = field(default=None, repr=False)
    bearer_token: str | None = field(default=None, repr=False)
    access_token: str | None = field(default=None, repr=False)
    redirect_uri: str = DEFAULT_REDIRECT_URI
    api_base: str = DEFAULT_API_BASE
    authorize_url: str = DEFAULT_AUTHORIZE_URL
    token_store: str = "auto"  # auto | keyring | file
    timeout: float = 30.0
    config_dir: Path = field(default_factory=config_dir)

    @classmethod
    def load(cls, env: dict[str, str] | None = None) -> Settings:
        """File values first, then environment variables override them."""
        environ = os.environ if env is None else env
        directory = (
            Path(environ["X_AI_CONFIG_DIR"])
            if environ.get("X_AI_CONFIG_DIR")
            else config_dir()
        )
        file_values = _read_file(directory / "config.json")
        settings = cls(config_dir=directory)
        settings = replace(settings, **{k: v for k, v in file_values.items() if k in _FILE_KEYS})
        env_map = {
            "X_CLIENT_ID": "client_id",
            "X_CLIENT_SECRET": "client_secret",
            "X_BEARER_TOKEN": "bearer_token",
            "X_ACCESS_TOKEN": "access_token",
            "X_REDIRECT_URI": "redirect_uri",
            "X_API_BASE": "api_base",
            "X_AI_TOKEN_STORE": "token_store",
        }
        overrides: dict[str, Any] = {
            attr: environ[name] for name, attr in env_map.items() if environ.get(name)
        }
        if environ.get("X_AI_TIMEOUT"):
            overrides["timeout"] = float(environ["X_AI_TIMEOUT"])
        settings = replace(settings, **overrides)
        if settings.token_store not in {"auto", "keyring", "file"}:
            raise XConfigError(
                f"token_store must be auto, keyring or file, not {settings.token_store!r}"
            )
        return settings

    def public_view(self) -> dict[str, Any]:
        """What `config show` prints: presence of secrets, never their values."""
        data = asdict(self)
        for key in _SECRET_KEYS:
            data[key] = "set" if data.get(key) else None
        data["config_dir"] = str(self.config_dir)
        data["config_file"] = str(self.config_dir / "config.json")
        return data


def _read_file(path: Path) -> dict[str, Any]:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise XConfigError(f"Cannot read config file {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise XConfigError(f"Config file {path} must contain a JSON object")
    return data


def save_value(key: str, value: str | None, directory: Path | None = None) -> Path:
    if key in _SECRET_KEYS:
        raise XConfigError(
            f"{key} is a secret: pass it via environment or `x-ai auth login`, "
            "it is never stored in the config file"
        )
    if key not in _FILE_KEYS:
        raise XConfigError(f"Unknown config key {key!r}; known: {', '.join(sorted(_FILE_KEYS))}")
    base = directory or config_dir()
    path = base / "config.json"
    data = _read_file(path)
    if value is None:
        data.pop(key, None)
    else:
        data[key] = float(value) if key == "timeout" else value
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path
