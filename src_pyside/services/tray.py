"""Tray icon port for the PySide6 MVP.

Port of the C# ``TrayService`` / ``TrayIcon`` pattern. Provides a minimal
tray icon with a context menu (Show, Hide, On/Off, Quit) and emits the
signals the main window needs.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path

from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import QSystemTrayIcon, QMenu

log = logging.getLogger("read_aloud")


def _tray_icon_path() -> Path:
    """Locate a small tray icon PNG bundled with the app, if available."""
    # Prefer a file next to the script; fall back to a minimal built-in pixmap.
    cand = Path(__file__).resolve().parent.parent / "resources" / "tray.ico"
    if cand.exists():
        return cand
    return Path()


class TrayService:
    """Minimal tray icon service for the PySide6 MVP.

    Signals (emitted via callbacks, not Qt signals, to keep the port simple):
      - `show_requested`: open the main window
      - `hide_requested`: hide the main window (minimize to tray)
      - `quit_requested`: quit the process
    """

    def __init__(self, on_show, on_hide, on_quit) -> None:
        self._on_show = on_show
        self._on_hide = on_hide
        self._on_quit = on_quit
        self._icon = QSystemTrayIcon()
        self._menu: QMenu | None = None
        self._visible = False

        icon_path = _tray_icon_path()
        if icon_path.exists():
            pixmap = QPixmap(str(icon_path))
            if not pixmap.isNull():
                self._icon.setIcon(QIcon(pixmap))
        else:
            # Minimal built-in icon (16x16 empty)
            self._icon.setIcon(QIcon())

        self._icon.activated.connect(self._on_activated)
        self._build_menu()
        self._icon.setToolTip("Read Aloud")

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.DoubleClick:
            self._on_show()

    def _build_menu(self) -> None:
        menu = QMenu()

        self._show_action = QAction("Show", menu)
        self._show_action.triggered.connect(self._on_show)
        menu.addAction(self._show_action)

        self._hide_action = QAction("Hide", menu)
        self._hide_action.triggered.connect(self._on_hide)
        menu.addAction(self._hide_action)

        menu.addSeparator()

        self._toggle_action = QAction("Minimize to Tray", menu, checkable=True)
        self._toggle_action.setChecked(False)
        self._toggle_action.triggered.connect(self._on_toggle_tray)
        menu.addAction(self._toggle_action)

        menu.addSeparator()

        quit_action = QAction("Quit", menu)
        quit_action.triggered.connect(self._on_quit)
        menu.addAction(quit_action)

        self._menu = menu
        self._icon.setContextMenu(menu)

    def _on_toggle_tray(self, checked: bool) -> None:
        if checked:
            self._hide_action.trigger()
        else:
            self._show_action.trigger()

    # -----------------------------------------------------------------
    # Public API
    # -----------------------------------------------------------------

    def set_visible(self, visible: bool) -> None:
        """Called by the main window to sync the tray menu state."""
        self._visible = visible
        self._toggle_action.setChecked(not visible)
        self._show_action.setEnabled(visible)
        self._hide_action.setEnabled(not visible)
        if visible:
            self._icon.show()
        else:
            self._icon.hide()

    def visible(self) -> bool:
        return self._visible

    def set_tooltip(self, text: str) -> None:
        self._icon.setToolTip(text)

    def show_message(self, title: str, body: str, msecs: int = 2000) -> None:
        self._icon.showMessage(title, body, QSystemTrayIcon.Information, msecs)

    def dispose(self) -> None:
        self._icon.hide()
        self._icon.setContextMenu(None)