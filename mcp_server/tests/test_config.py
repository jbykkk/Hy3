from pathlib import Path

import pytest

from hy3_code_review_mcp.config import ConfigurationError, Settings


def test_settings_from_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HY3_API_KEY", "secret")
    monkeypatch.setenv("HY3_BASE_URL", "http://localhost:8000/v1/")
    monkeypatch.setenv("HY3_WORKSPACE_ROOT", str(tmp_path))
    monkeypatch.setenv("HY3_REASONING_EFFORT", "low")

    settings = Settings.from_env()

    assert settings.api_key == "secret"
    assert settings.base_url == "http://localhost:8000/v1"
    assert settings.workspace_root == tmp_path.resolve()
    assert settings.reasoning_effort == "low"


def test_settings_require_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HY3_API_KEY", raising=False)
    monkeypatch.setenv("HY3_BASE_URL", "http://localhost:8000/v1")

    with pytest.raises(ConfigurationError, match="HY3_API_KEY"):
        Settings.from_env()


@pytest.mark.parametrize("value", ["0", "-1", "not-a-number"])
def test_settings_reject_invalid_limit(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("HY3_API_KEY", "secret")
    monkeypatch.setenv("HY3_BASE_URL", "http://localhost:8000/v1")
    monkeypatch.setenv("HY3_MAX_DIFF_CHARS", value)

    with pytest.raises(ConfigurationError, match="HY3_MAX_DIFF_CHARS"):
        Settings.from_env()
