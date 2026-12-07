"""Fault-injection contracts for App non-UI keep-alive / recovery paths."""

from __future__ import annotations

import logging
import threading
import types
from pathlib import Path
from types import SimpleNamespace

import pytest

from stream_monitor import app as app_module
from stream_monitor.app import App
from stream_monitor.channel_policy import (
    TRIGGER_MODE,
    TRIGGER_ONCE_MODE,
    WATCH_ONCE_MODE,
    mode_for_silent_start,
)


class _SchedulerProbe:
    def __init__(self) -> None:
        self._truly_quitting = False
        self.after_calls: list[tuple[int, object]] = []

    def after(self, delay_ms: int, callback: object) -> str:
        self.after_calls.append((delay_ms, callback))
        return "after-token"


def test_monitor_health_check_reschedules_after_controller_failure() -> None:
    probe = _SchedulerProbe()
    probe._monitor_health_check = types.MethodType(  # type: ignore[method-assign]
        App._monitor_health_check, probe
    )

    def boom() -> None:
        raise RuntimeError("health boom")

    probe.maybe_restart_dead_monitor = boom  # type: ignore[attr-defined]

    probe._monitor_health_check()

    assert len(probe.after_calls) == 1
    assert probe.after_calls[0][0] == 10_000
    assert probe.after_calls[0][1] == probe._monitor_health_check


def test_poll_events_reschedules_after_tick_failure() -> None:
    probe = _SchedulerProbe()
    probe._poll_events = types.MethodType(App._poll_events, probe)  # type: ignore[method-assign]
    probe._controller = SimpleNamespace(  # type: ignore[attr-defined]
        tick=lambda: (_ for _ in ()).throw(RuntimeError("tick boom"))
    )

    probe._poll_events()

    assert len(probe.after_calls) == 1
    assert probe.after_calls[0][0] == 80
    assert probe.after_calls[0][1] == probe._poll_events


def test_save_config_keeps_app_alive_on_oserror(monkeypatch) -> None:
    probe = SimpleNamespace(
        config={},
        _cancel_scheduled_config_save=lambda: None,
        geometry=lambda: "800x600",
    )

    def boom(_config):
        raise OSError("disk locked")

    monkeypatch.setattr(app_module.config_manager, "save", boom)

    App._save_config(probe)  # type: ignore[arg-type]


def test_save_config_keeps_the_channel_dicts_rows_hold(monkeypatch, tmp_path) -> None:
    # Rows mutate their own channel dict on pause/rename; after a save those
    # dicts must still be the ones in the config, or the edit never lands.
    monkeypatch.setattr(
        app_module.config_manager, "_config_path", lambda: tmp_path / "config.json"
    )
    row_channel = {"platform": "twitch", "name": "foo"}
    config = {"channels": [row_channel]}
    probe = SimpleNamespace(
        config=config,
        _cancel_scheduled_config_save=lambda: None,
        geometry=lambda: "800x600",
    )

    App._save_config(probe)  # type: ignore[arg-type]
    row_channel["enabled"] = False
    App._save_config(probe)  # type: ignore[arg-type]

    assert probe.config is config
    assert probe.config["channels"][0] is row_channel
    assert app_module.config_manager.load()["channels"][0]["enabled"] is False


def test_reset_persist_config_still_propagates_oserror(monkeypatch) -> None:
    """Durable reset path must not swallow save failures (unlike _save_config)."""

    class _Probe:
        config: dict = {"channels": []}
        _db = object()
        _controller = object()
        _action_coordinator = object()
        _channel_rows: list = []

        def _cancel_scheduled_config_save(self) -> None:
            return None

        def geometry(self) -> str:
            return "800x600"

    probe = _Probe()

    def boom(_config):
        raise OSError("config locked")

    def fake_reset(**kwargs):
        kwargs["persist_config"](probe.config)
        return SimpleNamespace(ok=True, error_key=None)

    monkeypatch.setattr(app_module.config_manager, "save", boom)
    monkeypatch.setattr(app_module, "reset_launch_records", fake_reset)
    monkeypatch.setattr(app_module, "portable_paths", lambda: SimpleNamespace())

    with pytest.raises(OSError, match="config locked"):
        App._reset_launch_records_action(probe)  # type: ignore[arg-type]


def test_silent_start_recovers_one_shot_and_rejects_non_str_mode() -> None:
    saved_mode: object = TRIGGER_ONCE_MODE
    if not isinstance(saved_mode, str):
        saved_mode = TRIGGER_MODE
    recovered = mode_for_silent_start(saved_mode)
    assert recovered == TRIGGER_MODE
    assert recovered != TRIGGER_ONCE_MODE

    saved_mode = WATCH_ONCE_MODE
    recovered = mode_for_silent_start(saved_mode)
    assert recovered == "watch"

    saved_mode = 123
    if not isinstance(saved_mode, str):
        saved_mode = TRIGGER_MODE
    assert mode_for_silent_start(saved_mode) == TRIGGER_MODE


def test_report_callback_exception_logs_tk_failure(caplog) -> None:
    probe = object.__new__(App)
    with caplog.at_level(logging.CRITICAL, logger=app_module.logger.name):
        App.report_callback_exception(
            probe, RuntimeError, RuntimeError("tk boom"), None
        )
    assert "Unhandled Tk callback exception" in caplog.text


def test_main_releases_lock_when_app_constructor_fails(
    monkeypatch, tmp_path: Path
) -> None:
    released: list[bool] = []

    class _Lock:
        _on_show = None

        def try_lock(self) -> bool:
            return True

        def release(self) -> None:
            released.append(True)

    class _NoFileHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            return None

    monkeypatch.setattr(app_module, "SingleInstance", _Lock)
    monkeypatch.setattr(app_module, "_check_writable", lambda _path: None)
    monkeypatch.setattr(
        app_module,
        "portable_paths",
        lambda: SimpleNamespace(
            root=tmp_path,
            logs_dir=tmp_path / "logs",
            application_log=tmp_path / "logs" / "app.log",
        ),
    )
    monkeypatch.setattr(
        app_module.config_manager,
        "load",
        lambda: {"language": "en-US"},
    )
    monkeypatch.setattr(app_module.i18n, "set_language", lambda *_a, **_k: None)
    monkeypatch.setattr(app_module.i18n, "normalize", lambda value: value)
    monkeypatch.setattr(app_module.sys, "argv", ["stream-monitor"])
    monkeypatch.setattr(
        app_module.logging.handlers,
        "RotatingFileHandler",
        lambda *_a, **_k: _NoFileHandler(),
    )
    monkeypatch.setattr(
        app_module,
        "App",
        lambda silent=False: (_ for _ in ()).throw(RuntimeError("boot failed")),
    )

    previous_hook = threading.excepthook
    try:
        with pytest.raises(RuntimeError, match="boot failed"):
            app_module.main()
    finally:
        threading.excepthook = previous_hook

    assert released == [True]
    import json

    session = json.loads((tmp_path / "logs" / "runtime-session.json").read_text())
    assert session["state"] == "exited"
    assert session["exit_reason"] == "unhandled_exception"


def test_tray_quit_defers_all_teardown_to_ui_thread():
    scheduled = []
    events = []
    probe = SimpleNamespace(
        after=lambda delay, callback: scheduled.append(callback),
        quit_app=lambda **kw: events.append((threading.current_thread(), kw)),
    )
    worker = threading.Thread(target=lambda: App.quit_app(probe, reason="tray_menu"))
    worker.start()
    worker.join(timeout=2)
    assert not worker.is_alive()
    assert events == []
    assert len(scheduled) == 1
    scheduled[0]()
    assert events == [(threading.main_thread(), {"reason": "tray_menu"})]


@pytest.mark.parametrize("mode", ["trigger", "trigger_once", "watch", "watch_once"])
def test_start_resumes_only_owned_live_trigger_players(monkeypatch, mode):
    channels = [dict(platform="twitch", name=name, **options) for name, options in (
        ("live", {}), ("offline", {}), ("disabled", {"enabled": False}),
        ("monitor", {"channel_mode": "monitor"}), ("notify", {"channel_mode": "notify"}),
        ("unmanaged", {}),
    )]
    statuses = {f'twitch:{ch["name"]}': SimpleNamespace(
        url=f'https://www.twitch.tv/{ch["name"]}', is_live=ch["name"] != "offline",
    ) for ch in channels}
    calls = []
    monkeypatch.setattr(app_module, "managed_window_is_open", lambda url: not url.endswith("unmanaged"))
    monkeypatch.setattr(app_module, "resume_managed_window_assists",
                        lambda urls, settings: calls.append(urls))
    probe = SimpleNamespace(
        _collect_monitor_config=lambda: (channels, 10),
        refresh_points_priority_allocation=lambda: None,
        _monitor_seed_args=lambda: (statuses, 0),
        _controller=SimpleNamespace(start=lambda *args, **kwargs: True),
        config={}, _save_config=lambda: None, _sync_selectors_from_mode=lambda mode: None,
        _apply_monitor_mode_buttons=lambda: None, _set_status_text=lambda *args: None,
        _tray=SimpleNamespace(update_tooltip_key=lambda key: None),
        current_browser_settings=lambda: {},
    )
    App._start_monitor_mode(probe, mode, "status", "color", "tooltip")
    assert calls == ([["https://www.twitch.tv/live"]] if mode.startswith("trigger") else [])


class _FakeVar:
    def __init__(self, value: str) -> None:
        self.value = value
        self.set_calls: list[str] = []

    def get(self) -> str:
        return self.value

    def set(self, value: str) -> None:
        self.set_calls.append(value)
        self.value = value


@pytest.mark.parametrize("typed", ["", "5", "abc"])
def test_health_check_does_not_rewrite_interval_field(typed: str) -> None:
    interval_var = _FakeVar(typed)
    restarted: list[int] = []

    def restart_if_dead(channels, interval) -> bool:
        restarted.append(interval)
        return False

    probe = SimpleNamespace(
        interval_var=interval_var,
        config={"channels": [], "check_interval": 45},
        _controller=SimpleNamespace(
            mode=app_module.WATCH_MODE, restart_if_dead=restart_if_dead
        ),
        _persist_trigger_settings=lambda **_kw: None,
    )
    probe._collect_monitor_config = (  # type: ignore[attr-defined]
        lambda **kw: App._collect_monitor_config(probe, **kw)
    )

    App.maybe_restart_dead_monitor(probe)

    assert interval_var.set_calls == []
    assert interval_var.value == typed
    assert probe.config["check_interval"] == 45
    assert restarted == [45]


def test_collect_monitor_config_still_normalizes_on_user_action() -> None:
    interval_var = _FakeVar("5")
    probe = SimpleNamespace(
        interval_var=interval_var,
        config={"channels": []},
        _persist_trigger_settings=lambda **_kw: None,
    )

    _channels, interval = App._collect_monitor_config(probe)

    assert interval == 10
    assert interval_var.value == "10"
    assert probe.config["check_interval"] == 10


def _close_on_stop_probe(active_rounds: int):
    state = {"active": active_rounds, "closed": 0}
    scheduled: list = []

    def has_active_work():
        state["active"] -= 1
        return state["active"] >= 0

    probe = SimpleNamespace(
        _controller=SimpleNamespace(generation=5, mode="idle"),
        _platform=SimpleNamespace(window=SimpleNamespace(
            close_all=lambda: state.__setitem__("closed", state["closed"] + 1) or 0
        )),
        _action_coordinator=SimpleNamespace(has_active_work=has_active_work),
        after=lambda _ms, callback: scheduled.append(callback),
        _CLOSE_ON_STOP_RECHECKS=App._CLOSE_ON_STOP_RECHECKS,
        _CLOSE_ON_STOP_RECHECK_MS=App._CLOSE_ON_STOP_RECHECK_MS,
    )
    probe._close_all_on_stop = lambda gen, rechecks=None: App._close_all_on_stop(
        probe, gen, rechecks
    )
    return probe, state, scheduled


def test_close_on_stop_sweeps_again_while_opens_are_in_flight() -> None:
    # An open past its cancellation check registers its window after the
    # first sweep; it used to survive Stop (and keep the PC awake).
    probe, state, scheduled = _close_on_stop_probe(active_rounds=2)

    App._close_all_on_stop(probe, 5)
    while scheduled:
        scheduled.pop(0)()

    assert state["closed"] == 3


def test_close_on_stop_recheck_stops_once_monitoring_restarts() -> None:
    probe, state, scheduled = _close_on_stop_probe(active_rounds=5)

    App._close_all_on_stop(probe, 5)
    probe._controller.generation = 6
    probe._controller.mode = "trigger"
    while scheduled:
        scheduled.pop(0)()

    assert state["closed"] == 1


def test_close_on_stop_recheck_is_bounded() -> None:
    probe, state, scheduled = _close_on_stop_probe(active_rounds=10_000)

    App._close_all_on_stop(probe, 5)
    while scheduled:
        scheduled.pop(0)()

    assert state["closed"] == App._CLOSE_ON_STOP_RECHECKS + 1


def _session_end_probe(events, run_scheduled):
    def after(delay, callback):
        events.append("scheduled")
        if run_scheduled:
            threading.Thread(target=callback).start()

    return SimpleNamespace(
        _exit_recorder=lambda reason: events.append(("record", reason)),
        after=after,
        quit_app=lambda **kw: events.append(("quit", kw)),
    )


def test_session_end_records_exit_before_shutdown():
    # #132: Windows may kill the process as soon as WM_ENDSESSION returns, so
    # the exit record is written first, then the normal shutdown is awaited.
    events = []
    probe = _session_end_probe(events, run_scheduled=True)
    App._on_system_session_end(probe)
    assert events == [
        ("record", "system_shutdown"),
        "scheduled",
        ("quit", {"reason": "system_shutdown"}),
    ]


def test_session_end_wait_is_bounded(monkeypatch, caplog):
    monkeypatch.setattr(app_module, "SESSION_END_SHUTDOWN_TIMEOUT_SECONDS", 0.05)
    events = []
    probe = _session_end_probe(events, run_scheduled=False)
    with caplog.at_level(logging.WARNING):
        App._on_system_session_end(probe)
    assert events == [("record", "system_shutdown"), "scheduled"]
    assert "did not finish within" in caplog.text
