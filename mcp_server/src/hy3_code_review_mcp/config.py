"""Environment-based configuration for the MCP server."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


class ConfigurationError(ValueError):
    """Raised when required server configuration is invalid or missing."""


_VALID_REASONING_EFFORTS = {"high", "low", "no_think"}


@dataclass(frozen=True, slots=True)
class Settings:
    """Runtime settings loaded exclusively from environment variables."""

    api_key: str
    base_url: str
    model: str = "hy3"
    reasoning_effort: str = "high"
    timeout: float = 120.0
    max_diff_chars: int = 120_000
    workspace_root: Path = Path.cwd()

    @classmethod
    def from_env(cls) -> Settings:
        """Load and validate settings without reading a local dotenv file."""
        api_key = os.environ.get("HY3_API_KEY", "").strip()
        base_url = os.environ.get("HY3_BASE_URL", "").strip().rstrip("/")
        model = os.environ.get("HY3_MODEL", "hy3").strip()
        reasoning_effort = os.environ.get("HY3_REASONING_EFFORT", "high").strip()
        workspace = os.environ.get("HY3_WORKSPACE_ROOT", str(Path.cwd())).strip()

        if not api_key:
            raise ConfigurationError("HY3_API_KEY is required")
        if not base_url:
            raise ConfigurationError("HY3_BASE_URL is required")
        if not model:
            raise ConfigurationError("HY3_MODEL must not be empty")
        if reasoning_effort not in _VALID_REASONING_EFFORTS:
            allowed = ", ".join(sorted(_VALID_REASONING_EFFORTS))
            raise ConfigurationError(f"HY3_REASONING_EFFORT must be one of: {allowed}")

        timeout = _positive_float("HY3_TIMEOUT", 120.0)
        max_diff_chars = _positive_int("HY3_MAX_DIFF_CHARS", 120_000)
        workspace_root = Path(workspace).expanduser().resolve()
        if not workspace_root.is_dir():
            raise ConfigurationError(
                f"HY3_WORKSPACE_ROOT is not an existing directory: {workspace_root}"
            )

        return cls(
            api_key=api_key,
            base_url=base_url,
            model=model,
            reasoning_effort=reasoning_effort,
            timeout=timeout,
            max_diff_chars=max_diff_chars,
            workspace_root=workspace_root,
        )


def _positive_float(name: str, default: float) -> float:
    raw = os.environ.get(name, str(default))
    try:
        value = float(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be a number") from exc
    if value <= 0:
        raise ConfigurationError(f"{name} must be greater than zero")
    return value


def _positive_int(name: str, default: int) -> int:
    raw = os.environ.get(name, str(default))
    try:
        value = int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc
    if value <= 0:
        raise ConfigurationError(f"{name} must be greater than zero")
    return value
