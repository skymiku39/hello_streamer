"""#129: log what a paused player that stopped loading shows; no actions."""

from __future__ import annotations

from unittest.mock import Mock

from stream_monitor import twitch_page_assist as assist
from stream_monitor.viewer_engagement_model import ViewerEngagementSettings
from tests.test_twitch_page_assist_flows import dom_browser, set_dom  # noqa: F401

URL = "https://www.twitch.tv/example"
BLOCKED = {"hasVideo": True, "readyState": 0, "paused": True}
DIAG = {"playerPresent": True, "hasVideo": True, "readyState": 0, "paused": True,
        "currentTime": 0, "networkState": 3, "mediaError": None, "source": "none",
        "targets": ["player-overlay"], "markers": ["subscribe-button"],
        "buttons": ["訂閱"], "text": "訂閱即可繼續觀看"}


def _worker(monkeypatch, clock):
    w = assist._PageAssistWorker(URL, 1234, ViewerEngagementSettings())
    monkeypatch.setattr(w, "_sleep", lambda seconds: not w._stop.is_set())
    monkeypatch.setattr(assist.time, "monotonic", lambda: clock[0])
    return w


def _diag_lines(caplog):
    return [r.getMessage() for r in caplog.records
            if "player blocked diagnostics" in r.getMessage()]


def test_blocked_player_is_logged_after_a_minute_then_every_ten(monkeypatch, caplog):
    clock = [1000.0]
    w = _worker(monkeypatch, clock)
    client = Mock()
    client.evaluate.return_value = DIAG
    with caplog.at_level("INFO"):
        for at in (0, 30, 59):
            clock[0] = 1000.0 + at
            w._track_player_block(client, BLOCKED)
        assert _diag_lines(caplog) == []
        clock[0] = 1060.0
        w._track_player_block(client, BLOCKED)
        clock[0] = 1600.0
        w._track_player_block(client, BLOCKED)
        clock[0] = 1660.0
        w._track_player_block(client, BLOCKED)
    lines = _diag_lines(caplog)
    assert len(lines) == 2
    assert "reason=paused_not_loading_60s" in lines[0]
    assert "markers=['subscribe-button']" in lines[0]
    assert "text='訂閱即可繼續觀看'" in lines[0]
    assert "reason=paused_not_loading_660s" in lines[1]


def test_playing_or_user_paused_video_is_not_logged(monkeypatch, caplog):
    clock = [0.0]
    w = _worker(monkeypatch, clock)
    client = Mock()
    client.evaluate.return_value = DIAG
    with caplog.at_level("INFO"):
        for at, ready in ((0, BLOCKED), (50, {"hasVideo": True, "readyState": 4,
                                              "paused": False}),
                          (70, BLOCKED), (120, BLOCKED),
                          (200, {"hasVideo": True, "readyState": 4, "paused": True})):
            clock[0] = float(at)
            w._track_player_block(client, ready)
    # Progress at 50 s restarts the minute; a playable pause is never logged.
    assert len(_diag_lines(caplog)) == 0
    clock[0] = 300.0
    w._track_player_block(client, BLOCKED)
    clock[0] = 360.0
    with caplog.at_level("INFO"):
        w._track_player_block(client, BLOCKED)
    assert len(_diag_lines(caplog)) == 1


def test_player_ready_timeout_logs_diagnostics(monkeypatch, caplog):
    clock = [0.0]
    w = _worker(monkeypatch, clock)
    monkeypatch.setattr(w, "_probe_page_ready", lambda c: {})

    def wait(seconds):
        clock[0] += seconds
        return True

    monkeypatch.setattr(w, "_sleep_until_page_action", wait)
    client = Mock(connected=True)
    client.evaluate.return_value = DIAG
    with caplog.at_level("INFO"):
        assert w._wait_for_player_ready(client) is False
    lines = _diag_lines(caplog)
    assert len(lines) == 1
    assert "reason=not_ready_after_load" in lines[0]


def test_diagnostics_failure_is_quiet(monkeypatch, caplog):
    clock = [0.0]
    w = _worker(monkeypatch, clock)
    client = Mock()
    client.evaluate.side_effect = RuntimeError("closed")
    with caplog.at_level("INFO"):
        w._log_player_block(client, "not_ready_after_load")
    assert _diag_lines(caplog) == []


def test_diagnostics_probe_reads_player_overlay(dom_browser):  # noqa: F811
    set_dom(dom_browser, """
      <div data-a-target="video-player" style="width:480px;height:270px">
        <video style="width:480px;height:270px"></video>
        <div data-a-target="player-overlay-subscribe" style="width:200px;height:40px">
          訂閱即可繼續觀看
          <button aria-label="訂閱" style="width:80px;height:30px">訂閱</button>
        </div>
        <div data-a-target="hidden-thing" style="display:none">hidden</div>
      </div>
      <div data-a-target="subscribe-button" style="width:80px;height:30px">sub</div>
      <div class="chat-shell">
        <div data-a-target="sub-gift-in-chat" style="width:80px;height:30px">x</div>
      </div>
    """)
    diag = dom_browser.evaluate(assist._PLAYER_BLOCK_DIAG_JS)
    assert diag["playerPresent"] is True
    assert diag["hasVideo"] is True
    assert diag["readyState"] == 0
    assert diag["paused"] is True
    assert diag["source"] == "none"
    assert diag["targets"] == ["player-overlay-subscribe"]
    assert diag["markers"] == ["player-overlay-subscribe", "subscribe-button"]
    assert diag["buttons"] == ["訂閱 訂閱"]
    assert "訂閱即可繼續觀看" in diag["text"]
    assert "hidden" not in diag["text"]
