import publisher.__main__ as main_mod
from helpers import make_clip
from publisher import limits, queue, state
from publisher.config import Config, YouTube


def test_cap_clamped_to_api_limit(cfg):
    cfg.max_uploads_per_day = 500
    cfg.youtube = YouTube(api_daily_upload_limit=100)
    assert limits.daily_cap(cfg) == 100


def test_cap_uses_smaller_number(cfg):
    cfg.max_uploads_per_day = 3
    assert limits.daily_cap(cfg) == 3


def test_daily_cap_limits_eligible(folder, cfg, clock):
    for i in range(5):
        make_clip(folder, i)
    cfg.max_uploads_per_day = 2
    clips, _ = queue.scan(folder)
    eligible, _skipped, waiting = main_mod._decide(clips, state.load(cfg.state_file), cfg, clock)
    assert len(eligible) == 2
    assert len(waiting) == 3


def test_cap_reached_sends_everything_to_waiting(folder, cfg, clock):
    for i in range(3):
        make_clip(folder, i)
    data = state.load(cfg.state_file)
    for i in range(10, 13):
        state.record(data, f"twitch_chan_{i:06d}_abcdef", "youtube",
                     status="uploaded", at=clock.now().isoformat())
    cfg.max_uploads_per_day = 3
    clips, _ = queue.scan(folder)
    eligible, _s, waiting = main_mod._decide(clips, data, cfg, clock)
    assert eligible == []
    assert len(waiting) == 3
    assert all("daily cap" in reason for _clip, reason in waiting)


def test_pass_once_reports_clips_over_the_cap(folder, cfg, clock):
    for i in range(5):
        make_clip(folder, i)
    cfg.max_uploads_per_day = 2
    result = main_mod.pass_once(cfg, clock)
    assert result["eligible"] == 2
    assert result["waiting"] == 3


def test_min_gap_blocks(folder, cfg, clock):
    make_clip(folder, 1)
    data = state.load(cfg.state_file)
    state.record(data, "twitch_chan_000001_abcdef", "youtube",
                 status="uploaded", at=clock.now().isoformat())
    cfg.min_gap_minutes = 60
    clock.advance(minutes=10)
    make_clip(folder, 2)
    clips, _ = queue.scan(folder)
    eligible, _s, waiting = main_mod._decide(clips, data, cfg, clock)
    assert eligible == []
    assert any("gap" in reason for _c, reason in waiting)


def test_min_gap_expires(folder, cfg, clock):
    make_clip(folder, 1)
    data = state.load(cfg.state_file)
    state.record(data, "twitch_chan_000001_abcdef", "youtube",
                 status="uploaded", at=clock.now().isoformat())
    cfg.min_gap_minutes = 60
    clock.advance(minutes=61)
    make_clip(folder, 2)
    clips, _ = queue.scan(folder)
    eligible, _s, _w = main_mod._decide(clips, data, cfg, clock)
    assert [c.clip_id for c in eligible] == ["twitch_chan_000002_abcdef"]


def test_min_score_blocks(folder, cfg, clock):
    make_clip(folder, 1, score=0.2)
    clips, _ = queue.scan(folder)
    eligible, skipped, _w = main_mod._decide(clips, state.load(cfg.state_file), cfg, clock)
    assert eligible == []
    assert "score" in skipped[0][1]


def test_dry_run_builds_no_adapter(folder, cfg, clock, monkeypatch):
    def explode(_cfg):
        raise AssertionError("adapter should not be built")
    monkeypatch.setattr(main_mod, "_adapter", explode)
    make_clip(folder, 1)
    cfg.dry_run = True
    result = main_mod.pass_once(cfg, clock)
    assert result["uploaded"] == 0
    assert result["eligible"] == 1


def test_gap_holds_inside_one_pass(folder, cfg, clock):
    from helpers import FakeAdapter
    for i in range(3):
        make_clip(folder, i)
    cfg.dry_run = False
    adapter = FakeAdapter()
    result = main_mod.pass_once(cfg, clock, adapter=adapter)
    assert len(adapter.calls) == 1
    assert result["uploaded"] == 1
    assert result["waiting"] == 2


def test_no_gap_uploads_everything_eligible(folder, cfg, clock):
    from helpers import FakeAdapter
    for i in range(3):
        make_clip(folder, i)
    cfg.dry_run = False
    cfg.min_gap_minutes = 0
    adapter = FakeAdapter()
    main_mod.pass_once(cfg, clock, adapter=adapter)
    assert len(adapter.calls) == 3


def test_default_config_file_is_read(tmp_path, monkeypatch):
    from publisher import config
    (tmp_path / "config.yaml").write_text("max_uploads_per_day: 2\n", encoding="utf-8")
    monkeypatch.setattr(config, "ROOT", tmp_path)
    assert config.load().max_uploads_per_day == 2
