"""MCP server: exposes the deal store and call analysis to Claude Desktop,
Claude Code or any MCP client.

Design choice: read-only tools (list, show, health, transcripts) need no API
key, because the client's own Claude can reason over them. Only
`analyse_call` makes its own model call, so the structured scorecard is
validated and saved consistently.
"""

from __future__ import annotations

import functools

from mcp.server.fastmcp import FastMCP

from .analyzer import AnalysisError, analyse_call as _analyse
from .deals import DealNotFound, DealStore
from .health import score_deal
from .prompts import DISCOVERY_PREP_TEMPLATE
from .render import analysis_markdown, deal_markdown, scorecard_table

mcp = FastMCP("presales-copilot")
store = DealStore()


def _safe(fn):
    """Turn expected errors into readable tool output instead of stack traces."""

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except DealNotFound as exc:
            return f"Deal not found: {exc}. Available: {', '.join(store.list_ids()) or 'none'}"
        except (FileNotFoundError, AnalysisError) as exc:
            return f"Error: {exc}"

    return wrapper


@mcp.tool()
@_safe
def list_deals() -> str:
    """List all deals with account, opportunity and stage."""
    lines = []
    for deal_id in store.list_ids():
        d = store.load(deal_id)
        lines.append(f"- {deal_id}: {d.account}, {d.opportunity} ({d.stage}), {score_deal(d.meddpicc).percent}% health")
    return "\n".join(lines) or "No deals yet."


@mcp.tool()
@_safe
def get_deal(deal_id: str, include_brief: bool = True) -> str:
    """Show a deal's details, MEDDPICC scorecard, health and (optionally) the account brief."""
    return deal_markdown(store.load(deal_id), store.brief(deal_id) if include_brief else "")


@mcp.tool()
@_safe
def deal_health(deal_id: str) -> str:
    """Deterministic deal health score with critical gaps and where to focus next."""
    return score_deal(store.load(deal_id).meddpicc).as_text()


@mcp.tool()
@_safe
def list_calls(deal_id: str) -> str:
    """List call transcripts stored for a deal."""
    return "\n".join(store.list_calls(deal_id)) or "No transcripts for this deal."


@mcp.tool()
@_safe
def read_call(deal_id: str, call_name: str) -> str:
    """Return the full text of a stored call transcript."""
    return store.read_call(deal_id, call_name)


@mcp.tool()
@_safe
def analyse_call(deal_id: str, call_name: str, save: bool = True) -> str:
    """Analyse a stored transcript: MEDDPICC scorecard, risks, next steps,
    follow-up email draft and CRM note. With save=True the deal scorecard is updated.
    Requires ANTHROPIC_API_KEY in the server environment."""
    analysis = _analyse(store.read_call(deal_id, call_name), store.brief(deal_id))
    if save:
        store.record_analysis(deal_id, call_name, analysis)
    return analysis_markdown(analysis, f"{store.load(deal_id).account}: {call_name}")


@mcp.prompt()
def discovery_prep(deal_id: str) -> str:
    """Prep for the next customer call using the brief and current qualification gaps."""
    deal = store.load(deal_id)
    scorecard = scorecard_table(deal.meddpicc) if deal.meddpicc else "No calls analysed yet."
    return DISCOVERY_PREP_TEMPLATE.format(brief=store.brief(deal_id), scorecard=scorecard)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
