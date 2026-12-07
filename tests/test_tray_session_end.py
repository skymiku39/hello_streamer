"""#132: the tray window must not veto Windows logoff/shutdown."""

from __future__ import annotations

import sys
from types import SimpleNamespace

import pytest

from stream_monitor import tray


def _icon() -> SimpleNamespace:
    return SimpleNamespace(_message_handlers={})


def test_query_end_session_allows_the_session_to_end():
    icon = _icon()
    assert tray.install_session_end_handlers(icon, lambda: None)
    assert icon._message_handlers[tray.WM_QUERYENDSESSION](0, 0) == 1


def test_confirmed_end_session_runs_the_callback():
    calls = []
    icon = _icon()
    tray.install_session_end_handlers(icon, lambda: calls.append("end"))
    assert icon._message_handlers[tray.WM_ENDSESSION](1, 0) == 0
    assert calls == ["end"]


def test_cancelled_end_session_does_not_shut_down():
    calls = []
    icon = _icon()
    tray.install_session_end_handlers(icon, lambda: calls.append("end"))
    icon._message_handlers[tray.WM_ENDSESSION](0, 0)
    assert calls == []


def test_end_session_callback_failure_is_logged_not_raised(caplog):
    def boom() -> None:
        raise RuntimeError("boom")

    icon = _icon()
    tray.install_session_end_handlers(icon, boom)
    assert icon._message_handlers[tray.WM_ENDSESSION](1, 0) == 0
    assert "Windows session end handler failed" in caplog.text


def test_icon_without_handler_table_is_reported(caplog):
    assert not tray.install_session_end_handlers(SimpleNamespace(), lambda: None)
    assert "shutdown handling not installed" in caplog.text


@pytest.mark.skipif(sys.platform != "win32", reason="pystray win32 backend")
def test_pystray_dispatcher_returns_our_answer():
    from pystray import _win32

    hwnd = 0x7FFF0132
    icon = _icon()
    _win32.Icon._HWND_TO_ICON[hwnd] = icon
    try:
        # Without a handler pystray answers 0, which Windows treats as a veto.
        assert _win32._dispatcher(hwnd, tray.WM_QUERYENDSESSION, 0, 0) == 0
        tray.install_session_end_handlers(icon, lambda: None)
        assert _win32._dispatcher(hwnd, tray.WM_QUERYENDSESSION, 0, 0) == 1
    finally:
        del _win32.Icon._HWND_TO_ICON[hwnd]
