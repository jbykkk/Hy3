"""Async client for an OpenAI-compatible Hy3 endpoint."""

from __future__ import annotations

from typing import Protocol

from openai import APIConnectionError, APIStatusError, APITimeoutError, AsyncOpenAI

from .config import Settings


class Hy3ClientError(RuntimeError):
    """Raised when Hy3 cannot return a usable analysis."""


class Analyzer(Protocol):
    """Interface used by the review service and test doubles."""

    async def analyze(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        reasoning_effort: str | None = None,
    ) -> str: ...


class Hy3Client:
    """Call Hy3 through an OpenAI-compatible Chat Completions endpoint."""

    def __init__(self, settings: Settings, client: AsyncOpenAI | None = None) -> None:
        self.settings = settings
        self._client = client or AsyncOpenAI(
            api_key=settings.api_key,
            base_url=settings.base_url,
            timeout=settings.timeout,
        )

    async def analyze(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        reasoning_effort: str | None = None,
    ) -> str:
        """Request a grounded analysis and normalize API failures."""
        effort = reasoning_effort or self.settings.reasoning_effort
        try:
            response = await self._client.chat.completions.create(
                model=self.settings.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.2,
                top_p=1.0,
                extra_body={"chat_template_kwargs": {"reasoning_effort": effort}},
            )
        except APITimeoutError as exc:
            raise Hy3ClientError("Hy3 request timed out") from exc
        except APIConnectionError as exc:
            raise Hy3ClientError("could not connect to the Hy3 endpoint") from exc
        except APIStatusError as exc:
            raise Hy3ClientError(f"Hy3 API returned HTTP {exc.status_code}") from exc

        if not response.choices:
            raise Hy3ClientError("Hy3 returned no choices")
        content = response.choices[0].message.content
        if not isinstance(content, str) or not content.strip():
            raise Hy3ClientError("Hy3 returned an empty text response")
        return content.strip()
