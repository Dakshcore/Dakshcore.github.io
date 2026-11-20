from helpers import FakeAdapter, make_clip
from publisher import queue, state
from publisher.__main__ import _decide, pass_once


def test_upload_then_skip_after_restart(folder, cfg, clock):
    make_clip(folder, 1)
    cfg.dry_run = False
    adapter = FakeAdapter()
    pass_once(cfg, clock, adapter=adapter)
    assert len(adapter.calls) == 1

    cfg.max_uploads_per_day = 10
    clock.advance(hours=2)
    second = FakeAdapter()
    pass_once(cfg, clock, adapter=second)
    assert second.calls == []


def test_interrupted_upload_is_not_retried(folder, cfg, clock):
    make_clip(folder, 1)
    cfg.dry_run = False
    pass_once(cfg, clock, adapter=FakeAdapter(fail=True))
    data = state.load(cfg.state_file)
    assert state.status_of(data, "twitch_chan_000001_abcdef") == "failed"

    clock.advance(hours=2)
    second = FakeAdapter()
    pass_once(cfg, clock, adapter=second)
    assert second.calls == []


def test_pending_written_before_the_api_call(folder, cfg, clock):
    seen = {}

    class Peek(FakeAdapter):
        def upload(self, path, metadata):
            seen["status"] = state.status_of(state.load(cfg.state_file), "twitch_chan_000001_abcdef")
            return super().upload(path, metadata)

    make_clip(folder, 1)
    cfg.dry_run = False
    pass_once(cfg, clock, adapter=Peek())
    assert seen["status"] == "pending"


def test_retry_failed_true_retries(folder, cfg, clock):
    make_clip(folder, 1)
    cfg.dry_run = False
    pass_once(cfg, clock, adapter=FakeAdapter(fail=True))

    clock.advance(hours=2)
    cfg.retry_failed = True
    second = FakeAdapter()
    pass_once(cfg, clock, adapter=second)
    assert len(second.calls) == 1
    assert state.status_of(state.load(cfg.state_file), "twitch_chan_000001_abcdef") == "uploaded"


def test_pending_reported_as_interrupted(folder, cfg, clock):
    make_clip(folder, 1)
    data = state.load(cfg.state_file)
    state.record(data, "twitch_chan_000001_abcdef", "youtube", status="pending")
    clips, _ = queue.scan(folder)
    _e, skipped, _w = _decide(clips, data, cfg, clock)
    assert "interrupted" in skipped[0][1]
