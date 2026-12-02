"""Markdown rendering for analyses and scorecards."""

from __future__ import annotations

from .health import score_deal
from .models import CallAnalysis, Deal, ElementScore

_BAR = {0: "○○○", 1: "●○○", 2: "●●○", 3: "●●●"}


def scorecard_table(scores: list[ElementScore]) -> str:
    rows = ["| Element | Score | Status | Gap | Next question |", "| --- | --- | --- | --- | --- |"]
    for s in scores:
        rows.append(
            f"| {s.element.value} | {_BAR[s.score]} {s.score}/3 | {s.status} | "
            f"{_cell(s.gap)} | {_cell(s.next_question)} |"
        )
    return "\n".join(rows)


def _cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ") or "-"


def analysis_markdown(analysis: CallAnalysis, title: str = "Call analysis") -> str:
    health = score_deal(analysis.meddpicc)
    out = [f"# {title}", "", f"**{health.as_text().splitlines()[0]}**", "", "## Summary", "", analysis.summary, ""]

    out += ["## MEDDPICC scorecard", "", scorecard_table(analysis.meddpicc), ""]

    evidence = [(s.element.value, q) for s in analysis.meddpicc for q in s.evidence]
    if evidence:
        out += ["### Evidence from the call", ""]
        out += [f"- **{el}:** \"{q}\"" for el, q in evidence]
        out.append("")

    if analysis.stakeholders:
        out += ["## Stakeholders", "", "| Name | Role | Sentiment | Note |", "| --- | --- | --- | --- |"]
        out += [f"| {p.name} | {p.role} | {p.sentiment} | {_cell(p.note)} |" for p in analysis.stakeholders]
        out.append("")

    if analysis.risks:
        out += ["## Risks", ""]
        out += [f"- **{r.severity.upper()}:** {r.risk} *Mitigation:* {r.mitigation}" for r in analysis.risks]
        out.append("")

    if analysis.next_steps:
        out += ["## Next steps", ""]
        out += [f"- [ ] **{n.owner}:** {n.action}" + (f" (by {n.due})" if n.due else "") for n in analysis.next_steps]
        out.append("")

    out += [
        "## Follow-up email (draft)",
        "",
        f"**Subject:** {analysis.follow_up_email.subject}",
        "",
        analysis.follow_up_email.body,
        "",
        "## CRM note",
        "",
        analysis.crm_note,
        "",
    ]
    return "\n".join(out)


def deal_markdown(deal: Deal, brief_excerpt: str = "") -> str:
    health = score_deal(deal.meddpicc)
    value = f"£{deal.value_gbp:,}" if deal.value_gbp else "TBC"
    out = [
        f"# {deal.account}: {deal.opportunity}",
        "",
        f"Stage: {deal.stage} | Value: {value} | Target close: {deal.target_close or 'TBC'}",
        "",
        health.as_text(),
        "",
    ]
    if deal.meddpicc:
        out += [scorecard_table(deal.meddpicc), ""]
    else:
        out += ["No calls analysed yet.", ""]
    if deal.analysed_calls:
        out += ["Calls analysed: " + ", ".join(deal.analysed_calls), ""]
    if brief_excerpt:
        out += ["## Account brief", "", brief_excerpt]
    return "\n".join(out)
