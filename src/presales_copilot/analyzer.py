"""Calls Claude with a forced tool call so the output always matches CallAnalysis."""

from __future__ import annotations

import os
from typing import Any, Protocol

from pydantic import ValidationError

from .models import ELEMENT_ORDER, CallAnalysis, ElementScore
from .prompts import SYSTEM_PROMPT, build_user_prompt

DEFAULT_MODEL = os.environ.get("PRESALES_COPILOT_MODEL", "claude-sonnet-5-5")
TOOL_NAME = "record_call_analysis"


class MessagesClient(Protocol):
    """The slice of anthropic.Anthropic we use. Lets tests pass a fake."""

    @property
    def messages(self) -> Any: ...


class AnalysisError(RuntimeError):
    pass


def _tool_definition() -> dict[str, Any]:
    return {
        "name": TOOL_NAME,
        "description": "Record the structured analysis of a presales discovery call.",
        "input_schema": CallAnalysis.model_json_schema(),
    }


def _default_client() -> MessagesClient:
    if not os.environ.get("ANTHROPIC_API_KEY"):
        raise AnalysisError("ANTHROPIC_API_KEY is not set. Copy .env.example and add your key.")
    import anthropic

    return anthropic.Anthropic()


def _normalise(analysis: CallAnalysis) -> CallAnalysis:
    """Guarantee exactly one entry per MEDDPICC element, in canonical order."""
    seen = {s.element: s for s in analysis.meddpicc}
    analysis.meddpicc = [
        seen.get(e) or ElementScore(element=e, status="unknown", score=0, gap="Not covered on the call")
        for e in ELEMENT_ORDER
    ]
    return analysis


def analyse_call(
    transcript: str,
    account_context: str = "",
    *,
    client: MessagesClient | None = None,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 4096,
) -> CallAnalysis:
    if not transcript.strip():
        raise AnalysisError("Transcript is empty.")

    client = client or _default_client()
    response = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=SYSTEM_PROMPT,
        tools=[_tool_definition()],
        tool_choice={"type": "tool", "name": TOOL_NAME},
        messages=[{"role": "user", "content": build_user_prompt(transcript, account_context)}],
    )

    tool_use = next(
        (b for b in response.content if getattr(b, "type", None) == "tool_use" and b.name == TOOL_NAME),
        None,
    )
    if tool_use is None:
        raise AnalysisError("Model did not return a structured analysis.")

    try:
        return _normalise(CallAnalysis.model_validate(tool_use.input))
    except ValidationError as exc:
        raise AnalysisError(f"Model output failed validation: {exc}") from exc
