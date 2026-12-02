from presales_copilot.health import score_deal
from presales_copilot.models import CallAnalysis, ElementScore, MeddpiccElement as M
from presales_copilot.render import analysis_markdown


def _scores(**overrides):
    return [ElementScore(element=e, status="partial", score=overrides.get(e.name, 2)) for e in M]


def test_health_percent_and_band():
    assert score_deal(_scores()).percent == 67
    assert score_deal(_scores()).band == "Developing"
    assert score_deal([ElementScore(element=e, status="confirmed", score=3) for e in M]).band == "Strong"


def test_missing_critical_element_flags_at_risk():
    h = score_deal(_scores(ECONOMIC_BUYER=0))
    assert M.ECONOMIC_BUYER in h.critical_gaps
    assert h.band == "At risk"
    assert h.weakest[0] == M.ECONOMIC_BUYER


def test_empty_scorecard():
    h = score_deal([])
    assert h.percent == 0 and h.band == "Early / at risk"


def test_markdown_contains_key_sections(analysis_payload):
    md = analysis_markdown(CallAnalysis.model_validate(analysis_payload), "Hartwell")
    for heading in ["## MEDDPICC scorecard", "## Risks", "## Next steps", "## Follow-up email (draft)", "## CRM note"]:
        assert heading in md
    assert "Deal health: 58% (At risk)" in md
