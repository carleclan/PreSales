"""Deterministic deal health scoring. No AI involved, so it is cheap,
repeatable and explainable in a forecast call."""

from __future__ import annotations

from dataclasses import dataclass

from .models import ELEMENT_ORDER, ElementScore, MeddpiccElement

MAX_PER_ELEMENT = 3

# Elements that sink a deal on their own if missing.
CRITICAL = {MeddpiccElement.ECONOMIC_BUYER, MeddpiccElement.IDENTIFY_PAIN, MeddpiccElement.CHAMPION}


@dataclass
class Health:
    percent: int
    band: str
    weakest: list[MeddpiccElement]
    critical_gaps: list[MeddpiccElement]

    def as_text(self) -> str:
        lines = [f"Deal health: {self.percent}% ({self.band})"]
        if self.critical_gaps:
            lines.append("Critical gaps: " + ", ".join(e.value for e in self.critical_gaps))
        if self.weakest:
            lines.append("Focus next on: " + ", ".join(e.value for e in self.weakest))
        return "\n".join(lines)


def score_deal(scores: list[ElementScore]) -> Health:
    by_element = {s.element: s.score for s in scores}
    values = [by_element.get(e, 0) for e in ELEMENT_ORDER]
    percent = round(100 * sum(values) / (MAX_PER_ELEMENT * len(ELEMENT_ORDER)))

    critical_gaps = [e for e in ELEMENT_ORDER if e in CRITICAL and by_element.get(e, 0) <= 1]

    if critical_gaps and percent >= 50:
        band = "At risk"  # good overall, but a critical element is missing
    elif percent >= 75:
        band = "Strong"
    elif percent >= 50:
        band = "Developing"
    else:
        band = "Early / at risk"

    ranked = sorted(ELEMENT_ORDER, key=lambda e: (by_element.get(e, 0), ELEMENT_ORDER.index(e)))
    weakest = [e for e in ranked if by_element.get(e, 0) < MAX_PER_ELEMENT][:3]
    return Health(percent=percent, band=band, weakest=weakest, critical_gaps=critical_gaps)
