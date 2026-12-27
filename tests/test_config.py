from pathlib import Path

import pytest

from twitter_x_ai_cli_mcp.config import Settings, save_value
from twitter_x_ai_cli_mcp.exceptions import XConfigError


def test_environment_overrides_the_file(tmp_path: Path) -> None:
    save_value("client_id", "from-file", tmp_path)
    save_value("timeout", "5", tmp_path)
    settings = Settings.load({"X_AI_CONFIG_DIR": str(tmp_path), "X_CLIENT_ID": "from-env"})
    assert (settings.client_id, settings.timeout) == ("from-env", 5.0)


def test_secrets_are_neither_saved_nor_shown(tmp_path: Path) -> None:
    with pytest.raises(XConfigError):
        save_value("access_token", "value", tmp_path)
    assert not (tmp_path / "config.json").exists()
    settings = Settings.load({"X_AI_CONFIG_DIR": str(tmp_path), "X_ACCESS_TOKEN": "value"})
    assert settings.public_view()["access_token"] == "set"
