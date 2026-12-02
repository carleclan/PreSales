import pytest

from presales_copilot import cli
from presales_copilot.deals import DealNotFound, DealStore
from presales_copilot.models import CallAnalysis, MeddpiccElement as M

CALL = "2026-11-18-discovery.md"


def test_store_reads_sample_deal(deals_dir):
    store = DealStore(deals_dir)
    assert store.list_ids() == ["hartwell-freight"]
    assert store.load("hartwell-freight").account == "Hartwell Freight"
    assert CALL in store.list_calls("hartwell-freight")
    assert "SAN" in store.read_call("hartwell-freight", CALL)


@pytest.mark.parametrize("bad", ["../etc", "Hartwell", "nope"])
def test_unknown_or_unsafe_ids_rejected(deals_dir, bad):
    with pytest.raises(DealNotFound):
        DealStore(deals_dir).load(bad)


def test_path_traversal_on_calls_blocked(deals_dir):
    with pytest.raises(FileNotFoundError):
        DealStore(deals_dir).read_call("hartwell-freight", "../deal.json")


def test_record_analysis_updates_and_never_downgrades(deals_dir, analysis_payload):
    store = DealStore(deals_dir)
    store.record_analysis("hartwell-freight", CALL, CallAnalysis.model_validate(analysis_payload))
    deal = store.load("hartwell-freight")
    assert len(deal.meddpicc) == 8 and deal.analysed_calls == [CALL]

    for s in analysis_payload["meddpicc"]:
        s["score"], s["status"] = 0, "unknown"
    store.record_analysis("hartwell-freight", "second-call.md", CallAnalysis.model_validate(analysis_payload))
    pain = next(s for s in store.load("hartwell-freight").meddpicc if s.element == M.IDENTIFY_PAIN)
    assert pain.score == 3


def test_cli_analyse_and_save(deals_dir, fake_client, monkeypatch, capsys):
    monkeypatch.setattr(cli, "analyse_call", lambda t, c="": __import__(
        "presales_copilot.analyzer", fromlist=["x"]).analyse_call(t, c, client=fake_client))
    code = cli.main(["--deals-dir", str(deals_dir), "analyse", "hartwell-freight", CALL, "--save"])
    assert code == 0
    assert "MEDDPICC scorecard" in capsys.readouterr().out
    assert DealStore(deals_dir).load("hartwell-freight").analysed_calls == [CALL]


def test_cli_unknown_deal_exit_code(deals_dir, capsys):
    assert cli.main(["--deals-dir", str(deals_dir), "show", "nope"]) == 2
    assert "Deal not found" in capsys.readouterr().err
