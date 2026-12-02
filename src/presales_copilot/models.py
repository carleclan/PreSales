"""Typed data models for call analysis and deal state.

The CallAnalysis schema doubles as the tool schema sent to Claude, so the
model is forced to return structured, validated output rather than prose.
"""

from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class MeddpiccElement(str, Enum):
    METRICS = "Metrics"
    ECONOMIC_BUYER = "Economic Buyer"
    DECISION_CRITERIA = "Decision Criteria"
    DECISION_PROCESS = "Decision Process"
    PAPER_PROCESS = "Paper Process"
    IDENTIFY_PAIN = "Identify Pain"
    CHAMPION = "Champion"
    COMPETITION = "Competition"


ELEMENT_ORDER = list(MeddpiccElement)

Status = Literal["confirmed", "partial", "unknown"]


class ElementScore(BaseModel):
    element: MeddpiccElement
    status: Status = Field(description="confirmed = evidenced in the call; partial = hinted; unknown = not covered")
    score: int = Field(ge=0, le=3, description="0 none, 1 weak, 2 good, 3 fully qualified")
    evidence: list[str] = Field(default_factory=list, description="Short verbatim quotes from the transcript")
    gap: str = Field(default="", description="What is still missing")
    next_question: str = Field(default="", description="The single best question to close the gap")


class Stakeholder(BaseModel):
    name: str
    role: str = ""
    sentiment: Literal["supportive", "neutral", "sceptical", "unknown"] = "unknown"
    note: str = ""


class Risk(BaseModel):
    risk: str
    severity: Literal["high", "medium", "low"]
    mitigation: str


class NextStep(BaseModel):
    owner: str
    action: str
    due: str = Field(default="", description="Date or timeframe if stated, else empty")


class Email(BaseModel):
    subject: str
    body: str


class CallAnalysis(BaseModel):
    summary: str = Field(description="3 to 5 sentence executive summary of the call")
    meddpicc: list[ElementScore] = Field(description="Exactly one entry per MEDDPICC element")
    stakeholders: list[Stakeholder] = Field(default_factory=list)
    risks: list[Risk] = Field(default_factory=list)
    next_steps: list[NextStep] = Field(default_factory=list)
    follow_up_email: Email
    crm_note: str = Field(description="Concise CRM activity note, under 120 words")

    def score_for(self, element: MeddpiccElement) -> ElementScore | None:
        return next((e for e in self.meddpicc if e.element == element), None)


class Deal(BaseModel):
    id: str
    account: str
    opportunity: str
    stage: str = "Discovery"
    value_gbp: int | None = None
    target_close: str = ""
    meddpicc: list[ElementScore] = Field(default_factory=list)
    analysed_calls: list[str] = Field(default_factory=list)
