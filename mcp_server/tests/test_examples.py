import json
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parents[1] / "examples"


@pytest.mark.parametrize("filename", ["cursor.mcp.json", "codebuddy.mcp.json"])
def test_client_config_is_valid_and_secret_free(filename: str) -> None:
    config = json.loads((EXAMPLES / filename).read_text())

    server = config["mcpServers"]["hy3-code-review"]
    assert server["command"].startswith("${")
    assert server["env"]["HY3_API_KEY"].startswith("${")
    assert "HY3_BASE_URL" in server["env"]
    assert "HY3_WORKSPACE_ROOT" in server["env"]


def test_demo_diff_contains_no_secret_placeholders() -> None:
    demo = (EXAMPLES / "demo-security-bug.diff").read_text()

    assert "diff --git" in demo
    assert "API_KEY" not in demo
    assert "PRIVATE KEY" not in demo
