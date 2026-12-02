import json
import shutil
from pathlib import Path
from types import SimpleNamespace

import pytest

FIXTURES = Path(__file__).parent / "fixtures"
REPO_DEALS = Path(__file__).resolve().parents[1] / "deals"


@pytest.fixture
def analysis_payload() -> dict:
    return json.loads((FIXTURES / "hartwell_analysis.json").read_text())


class FakeMessages:
    def __init__(self, payload, tool_name="record_call_analysis"):
        self.payload = payload
        self.tool_name = tool_name
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        block = SimpleNamespace(type="tool_use", name=self.tool_name, input=self.payload)
        return SimpleNamespace(content=[block])


@pytest.fixture
def fake_client(analysis_payload):
    return SimpleNamespace(messages=FakeMessages(analysis_payload))


@pytest.fixture
def deals_dir(tmp_path) -> Path:
    """A throwaway copy of the sample deals so tests never modify the repo."""
    dest = tmp_path / "deals"
    shutil.copytree(REPO_DEALS, dest)
    return dest
