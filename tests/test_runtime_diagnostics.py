from __future__ import annotations

import json
import logging

from stream_monitor import runtime_diagnostics as rd


def test_unfinished_session_is_retained_and_reported(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(rd.faulthandler, "is_enabled", lambda: True)
    first = rd.RuntimeDiagnostics(tmp_path)
    first.start("test")
    old = json.loads(first.path.read_text())

    with caplog.at_level(logging.WARNING):
        restarted = rd.RuntimeDiagnostics(tmp_path)
        restarted.start("test")

    assert "ended without an exit record" in caplog.text
    assert json.loads((tmp_path / "runtime-session.previous.json").read_text()) == old
    restarted.finish("tray_menu")
    saved = json.loads(restarted.path.read_text())
    assert saved["state"] == "exited"
    assert saved["exit_reason"] == "tray_menu"
    assert saved["ended_at"] >= saved["started_at"]


def test_normal_exit_is_not_reported_as_crash(tmp_path, monkeypatch, caplog):
    monkeypatch.setattr(rd.faulthandler, "is_enabled", lambda: True)
    first = rd.RuntimeDiagnostics(tmp_path)
    first.start("test")
    first.finish("window_close")
    with caplog.at_level(logging.WARNING):
        second = rd.RuntimeDiagnostics(tmp_path)
        second.start("test")
        second.finish("requested")
    assert "ended without an exit record" not in caplog.text
    assert not (tmp_path / "runtime-session.previous.json").exists()


def test_unwritable_diagnostics_do_not_prevent_start_or_exit(tmp_path, monkeypatch):
    monkeypatch.setattr(rd.faulthandler, "is_enabled", lambda: True)
    blocked = tmp_path / "not-a-directory"
    blocked.write_text("occupied")
    session = rd.RuntimeDiagnostics(blocked)
    session.start("test")
    session.finish("requested")


def test_native_crash_file_stays_open_until_handler_is_disabled(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(rd.faulthandler, "is_enabled", lambda: False)
    monkeypatch.setattr(rd.faulthandler, "enable", lambda **kw: calls.append(kw))
    session = rd.RuntimeDiagnostics(tmp_path)
    session.start("test")
    output = calls[0]["file"]
    assert not output.closed
    assert calls[0]["all_threads"] is True

    def disable():
        assert not output.closed
        calls.append("disabled")

    monkeypatch.setattr(rd.faulthandler, "disable", disable)
    session.finish("requested")
    assert calls[-1] == "disabled"
    assert output.closed


def test_application_log_keeps_about_a_week(tmp_path):
    # #130: the deployed build writes about 7.5 MB a day; keep at least 7 days.
    total = rd.APPLICATION_LOG_MAX_BYTES * (rd.APPLICATION_LOG_BACKUP_COUNT + 1)
    assert total >= 7 * 7.5 * 1024 * 1024
    # Still size-capped (#44): no more than 100 MB on disk.
    assert total <= 100 * 1024 * 1024


def test_application_log_handler_rotates_within_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(rd, "APPLICATION_LOG_MAX_BYTES", 200)
    monkeypatch.setattr(rd, "APPLICATION_LOG_BACKUP_COUNT", 3)
    log_file = tmp_path / "stream_monitor.log"
    handler = rd.create_application_log_handler(log_file)
    handler.setFormatter(logging.Formatter("%(message)s"))
    test_logger = logging.getLogger("test_application_log_rotation")
    test_logger.propagate = False
    test_logger.addHandler(handler)
    try:
        for index in range(100):
            test_logger.warning("line %03d %s", index, "x" * 40)
    finally:
        test_logger.removeHandler(handler)
        handler.close()
    names = sorted(path.name for path in tmp_path.iterdir())
    assert names == [
        "stream_monitor.log",
        "stream_monitor.log.1",
        "stream_monitor.log.2",
        "stream_monitor.log.3",
    ]
    assert all(path.stat().st_size <= 200 for path in tmp_path.iterdir())
    assert "line 099" in log_file.read_text(encoding="utf-8")


def test_finish_keeps_the_first_exit_reason(tmp_path, monkeypatch):
    # #132: a Windows session end records system_shutdown from the tray thread
    # before main()'s normal exit path calls finish() again.
    monkeypatch.setattr(rd.faulthandler, "is_enabled", lambda: True)
    diagnostics = rd.RuntimeDiagnostics(tmp_path)
    diagnostics.start("test")
    diagnostics.finish("system_shutdown")
    first = json.loads(diagnostics.path.read_text())
    diagnostics.finish("tray_menu")
    assert json.loads(diagnostics.path.read_text()) == first
    assert first["exit_reason"] == "system_shutdown"
