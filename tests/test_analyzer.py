from types import SimpleNamespace

import pytest

from presales_copilot.analyzer import AnalysisError, analyse_call
from presales_copilot.models import ELEMENT_ORDER, MeddpiccElement


def test_returns_validated_analysis(fake_client):
    result = analyse_call("Customer: our DR test failed.", client=fake_client)
    assert [s.element for s in result.meddpicc] == ELEMENT_ORDER
    assert result.score_for(MeddpiccElement.IDENTIFY_PAIN).score == 3


def test_forces_structured_tool_call(fake_client):
    analyse_call("transcript", "brief text", client=fake_client, model="test-model")
    call = fake_client.messages.calls[0]
    assert call["tool_choice"] == {"type": "tool", "name": "record_call_analysis"}
    assert call["model"] == "test-model"
    assert "brief text" in call["messages"][0]["content"]


def test_missing_elements_are_filled_as_unknown(analysis_payload):
    analysis_payload["meddpicc"] = analysis_payload["meddpicc"][:2]
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **_: SimpleNamespace(
        content=[SimpleNamespace(type="tool_use", name="record_call_analysis", input=analysis_payload)])))
    result = analyse_call("t", client=client)
    assert len(result.meddpicc) == 8
    assert result.score_for(MeddpiccElement.COMPETITION).status == "unknown"


def test_empty_transcript_rejected(fake_client):
    with pytest.raises(AnalysisError):
        analyse_call("   ", client=fake_client)


def test_invalid_model_output_raises(analysis_payload):
    analysis_payload["meddpicc"][0]["score"] = 7
    client = SimpleNamespace(messages=SimpleNamespace(create=lambda **_: SimpleNamespace(
        content=[SimpleNamespace(type="tool_use", name="record_call_analysis", input=analysis_payload)])))
    with pytest.raises(AnalysisError, match="validation"):
        analyse_call("t", client=client)


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(AnalysisError, match="ANTHROPIC_API_KEY"):
        analyse_call("transcript")
