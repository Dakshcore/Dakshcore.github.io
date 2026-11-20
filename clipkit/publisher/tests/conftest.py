import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from helpers import FakeAdapter, FakeClock, make_clip  # noqa: E402


@pytest.fixture
def folder(tmp_path):
    out = tmp_path / "out"
    out.mkdir()
    return out


@pytest.fixture
def cfg(folder, tmp_path):
    from publisher.config import Config
    return Config(out_dir=folder, state_file=tmp_path / "state.json", secrets_dir=tmp_path / ".secrets")


@pytest.fixture
def clock():
    return FakeClock()
