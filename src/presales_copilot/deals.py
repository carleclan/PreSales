"""A tiny file-based deal store. Each deal is a folder:

deals/<deal-id>/
    deal.json       opportunity details + current MEDDPICC state
    brief.md        account brief (context for the model)
    calls/*.md      call transcripts
    analyses/*.json saved call analyses

Plain files keep the demo transparent and diff-able in git. Swapping this for
a CRM (Salesforce, HubSpot) would only touch this module.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from .models import ELEMENT_ORDER, CallAnalysis, Deal

_SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class DealNotFound(KeyError):
    pass


def default_root() -> Path:
    env = os.environ.get("PRESALES_DEALS_DIR")
    if env:
        return Path(env)
    return Path(__file__).resolve().parents[2] / "deals"


class DealStore:
    def __init__(self, root: Path | str | None = None):
        self.root = Path(root) if root else default_root()

    def _dir(self, deal_id: str) -> Path:
        if not _SAFE_ID.match(deal_id):
            raise DealNotFound(deal_id)
        path = self.root / deal_id
        if not (path / "deal.json").exists():
            raise DealNotFound(deal_id)
        return path

    def list_ids(self) -> list[str]:
        if not self.root.exists():
            return []
        return sorted(p.name for p in self.root.iterdir() if (p / "deal.json").exists())

    def load(self, deal_id: str) -> Deal:
        return Deal.model_validate_json((self._dir(deal_id) / "deal.json").read_text())

    def save(self, deal: Deal) -> None:
        path = self._dir(deal.id) / "deal.json"
        path.write_text(deal.model_dump_json(indent=2) + "\n")

    def brief(self, deal_id: str) -> str:
        path = self._dir(deal_id) / "brief.md"
        return path.read_text() if path.exists() else ""

    def list_calls(self, deal_id: str) -> list[str]:
        calls = self._dir(deal_id) / "calls"
        return sorted(p.name for p in calls.glob("*.md")) if calls.exists() else []

    def read_call(self, deal_id: str, call_name: str) -> str:
        calls = self._dir(deal_id) / "calls"
        path = (calls / call_name).resolve()
        if path.parent != calls.resolve() or not path.exists():
            raise FileNotFoundError(f"No call named {call_name!r} for deal {deal_id!r}")
        return path.read_text()

    def record_analysis(self, deal_id: str, call_name: str, analysis: CallAnalysis) -> Deal:
        """Save the analysis and roll its MEDDPICC scores into the deal.

        Scores only move up: a later call that doesn't revisit an element
        should not wipe out what an earlier call established.
        """
        out_dir = self._dir(deal_id) / "analyses"
        out_dir.mkdir(exist_ok=True)
        stem = Path(call_name).stem
        (out_dir / f"{stem}.json").write_text(analysis.model_dump_json(indent=2) + "\n")

        deal = self.load(deal_id)
        current = {s.element: s for s in deal.meddpicc}
        for new in analysis.meddpicc:
            old = current.get(new.element)
            if old is None or new.score >= old.score:
                current[new.element] = new
        deal.meddpicc = [current[e] for e in ELEMENT_ORDER if e in current]
        if call_name not in deal.analysed_calls:
            deal.analysed_calls.append(call_name)
        self.save(deal)
        return deal
