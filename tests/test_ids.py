import pytest

from twitter_x_ai_cli_mcp.exceptions import XValidationError
from twitter_x_ai_cli_mcp.ids import normalize_username, parse_post_id


@pytest.mark.parametrize(
    "value",
    ["1234567890", "https://x.com/user/status/1234567890", "x.com/i/web/status/1234567890?s=20"],
)
def test_post_id_from_id_or_url(value: str) -> None:
    assert parse_post_id(value) == "1234567890"


@pytest.mark.parametrize("value", ["@user_1", "user_1", "https://x.com/user_1/"])
def test_username_from_handle_or_url(value: str) -> None:
    assert normalize_username(value) == "user_1"


def test_foreign_or_malformed_input_is_refused() -> None:
    with pytest.raises(XValidationError):
        parse_post_id("https://example.com/user/status/1")
    with pytest.raises(XValidationError):
        normalize_username("not a handle")
