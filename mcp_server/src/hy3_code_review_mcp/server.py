"""FastMCP stdio entry point and public tools."""

from __future__ import annotations

import argparse
import sys
from functools import lru_cache
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import Field

from . import __version__
from .config import ConfigurationError, Settings
from .git_service import DiffSource, GitService
from .hy3_client import Hy3Client
from .review_service import ReviewService

RepositoryPath = Annotated[
    str,
    Field(description="Repository path inside the configured HY3_WORKSPACE_ROOT."),
]
DiffSourceInput = Annotated[
    DiffSource,
    Field(description="Diff source: working_tree, staged, refs, or provided."),
]
BaseRef = Annotated[
    str | None,
    Field(description="Base Git revision; required when source is refs."),
]
TargetRef = Annotated[
    str | None,
    Field(description="Optional target Git revision used with source refs."),
]
ProvidedDiff = Annotated[
    str | None,
    Field(description="Raw unified diff; required when source is provided."),
]
Focus = Annotated[
    Literal["all", "correctness", "security", "performance", "maintainability"],
    Field(description="Review all areas or prioritize one quality dimension."),
]
OutputLanguage = Annotated[
    str,
    Field(description="Human language requested for the analysis result."),
]
TestFramework = Annotated[
    str | None,
    Field(description="Optional preferred test framework, such as pytest or Vitest."),
]


@lru_cache(maxsize=1)
def _default_service() -> ReviewService:
    """Create one shared service per process instead of one HTTP client per tool call."""
    settings = Settings.from_env()
    return ReviewService(
        git_service=GitService(settings.workspace_root, settings.max_diff_chars),
        analyzer=Hy3Client(settings),
    )


def create_server(service: ReviewService | None = None) -> FastMCP:
    """Create the server; an injected service keeps tests independent of real credentials."""
    mcp = FastMCP(
        "Hy3 Code Review",
        instructions=(
            "Read-only code review tools powered by Hy3. Use repository paths inside the "
            "configured workspace, or pass a diff directly with source='provided'."
        ),
    )

    def get_service() -> ReviewService:
        return service or _default_service()

    @mcp.tool(structured_output=False)
    async def review_git_diff(
        repository_path: RepositoryPath = ".",
        source: DiffSourceInput = "working_tree",
        base_ref: BaseRef = None,
        target_ref: TargetRef = None,
        provided_diff: ProvidedDiff = None,
        focus: Focus = "all",
        language: OutputLanguage = "Chinese",
    ) -> str:
        """Review a Git diff with Hy3 and report evidence-based findings.

        Args:
            repository_path: Repository path inside HY3_WORKSPACE_ROOT.
            source: working_tree, staged, refs, or provided.
            base_ref: Required base revision when source is refs.
            target_ref: Optional target revision; omitted means compare base_ref to working tree.
            provided_diff: Required raw unified diff when source is provided.
            focus: Review all areas or prioritize one quality dimension.
            language: Human language requested for the result.
        """
        return await get_service().run(
            task="review",
            repository_path=repository_path,
            source=source,
            base_ref=base_ref,
            target_ref=target_ref,
            provided_diff=provided_diff,
            focus=focus,
            language=language,
            reasoning_effort="high",
        )

    @mcp.tool(structured_output=False)
    async def explain_code_changes(
        repository_path: RepositoryPath = ".",
        source: DiffSourceInput = "working_tree",
        base_ref: BaseRef = None,
        target_ref: TargetRef = None,
        provided_diff: ProvidedDiff = None,
        language: OutputLanguage = "Chinese",
    ) -> str:
        """Explain the purpose, behavior impact, compatibility, and risks of a code diff.

        Args:
            repository_path: Repository path inside HY3_WORKSPACE_ROOT.
            source: working_tree, staged, refs, or provided.
            base_ref: Required base revision when source is refs.
            target_ref: Optional target revision.
            provided_diff: Required raw unified diff when source is provided.
            language: Human language requested for the result.
        """
        return await get_service().run(
            task="explain",
            repository_path=repository_path,
            source=source,
            base_ref=base_ref,
            target_ref=target_ref,
            provided_diff=provided_diff,
            language=language,
            reasoning_effort="low",
        )

    @mcp.tool(structured_output=False)
    async def suggest_test_cases(
        repository_path: RepositoryPath = ".",
        source: DiffSourceInput = "working_tree",
        base_ref: BaseRef = None,
        target_ref: TargetRef = None,
        provided_diff: ProvidedDiff = None,
        test_framework: TestFramework = None,
        language: OutputLanguage = "Chinese",
    ) -> str:
        """Generate evidence-based tests for a code diff using Hy3.

        Args:
            repository_path: Repository path inside HY3_WORKSPACE_ROOT.
            source: working_tree, staged, refs, or provided.
            base_ref: Required base revision when source is refs.
            target_ref: Optional target revision.
            provided_diff: Required raw unified diff when source is provided.
            test_framework: Optional preferred framework, such as pytest or Vitest.
            language: Human language requested for the result.
        """
        return await get_service().run(
            task="tests",
            repository_path=repository_path,
            source=source,
            base_ref=base_ref,
            target_ref=target_ref,
            provided_diff=provided_diff,
            test_framework=test_framework,
            language=language,
            reasoning_effort="high",
        )

    @mcp.tool(structured_output=False)
    async def generate_pr_summary(
        repository_path: RepositoryPath = ".",
        source: DiffSourceInput = "working_tree",
        base_ref: BaseRef = None,
        target_ref: TargetRef = None,
        provided_diff: ProvidedDiff = None,
        language: OutputLanguage = "Chinese",
    ) -> str:
        """Generate a grounded pull request title, summary, risks, and validation checklist.

        Args:
            repository_path: Repository path inside HY3_WORKSPACE_ROOT.
            source: working_tree, staged, refs, or provided.
            base_ref: Required base revision when source is refs.
            target_ref: Optional target revision.
            provided_diff: Required raw unified diff when source is provided.
            language: Human language requested for the result.
        """
        return await get_service().run(
            task="pr_summary",
            repository_path=repository_path,
            source=source,
            base_ref=base_ref,
            target_ref=target_ref,
            provided_diff=provided_diff,
            language=language,
            reasoning_effort="no_think",
        )

    return mcp


mcp = create_server()


def main() -> None:
    """Validate CLI options, then run the local MCP server over stdio."""
    parser = argparse.ArgumentParser(
        prog="hy3-code-review-mcp",
        description="Read-only code review MCP server powered by Hy3.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "--check-config",
        action="store_true",
        help="validate environment variables and exit without starting the MCP server",
    )
    args = parser.parse_args()

    if args.check_config:
        try:
            settings = Settings.from_env()
        except ConfigurationError as exc:
            parser.error(str(exc))
        print(
            "Configuration valid: "
            f"model={settings.model}, base_url={settings.base_url}, "
            f"workspace_root={settings.workspace_root}",
            file=sys.stderr,
        )
        return

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
