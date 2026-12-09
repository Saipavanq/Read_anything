"""PySide6 application bootstrap for Read Aloud.

Sets up the QApplication, services (selection, hotkeys, tray, TTS, LLM,
voice), and shows the main window with the calm Read/Stop/gear shell and
two tabs (Read / Activity).

Set ``QT_QPA_PLATFORM=offscreen`` to run without a display (CI/tests).
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QStringListModel
from PySide6.QtWidgets import QApplication

from src_pyside.services.hotkeys import validate_hotkeys
from src_pyside.services.selection import capture_selected_text
from src_pyside.services.tts import TtsEngine
from src_pyside.services.voice import VoiceCommandListener
from src_pyside.services.tray import TrayService
from src_pyside.services.voicestudio import VoiceStudioService
from src_pyside.ui.main_window import MainWindow, HomeView
from src_pyside.ui.activity import ActivityWidget
from src_pyside.ui.settings import SettingsDialog

log = logging.getLogger("read_aloud")


def build_app(argv: list[str] | None = None) -> QApplication:
    """Return the running QApplication, creating one if needed."""
    return QApplication.instance() or QApplication(argv if argv is not None else [])


def main(argv: list[str] | None = None) -> int:
    app = build_app(argv)

    # -----------------------------------------------------------------
    # Services
    # -----------------------------------------------------------------
    hotkey_config = {
        "hotkey_read": "Ctrl+Alt+R",
        "hotkey_voice": "Ctrl+Alt+V",
        "hotkey_stop": "Ctrl+Alt+X",
    }
    _, problems = validate_hotkeys(hotkey_config)
    if problems:
        log.warning("Hotkey problems on startup: %s", ", ".join(problems))

    # TTS engine – offline SAPI by default
    tts = TtsEngine({"tts_engine": "offline", "volume": 100, "sapi_rate": 0})

    # Voice command listener (faster-whisper) – lazy-loaded
    voice = VoiceCommandListener({})

    # Selection capture
    # (no-op if UIA not available; clipboard fallback is in the service)

    # Tray icon – minimal, shows/hides the main window
    # We pass callbacks that the main window will provide later.
    def _show_window() -> None:
        # Will be wired after window creation
        pass

    def _hide_window() -> None:
        pass

    tray = TrayService(_show_window, _hide_window, lambda: None)

    # -----------------------------------------------------------------
    # VoiceStudio service – voice cloning, design, and speech generation
    # -----------------------------------------------------------------
    vs = VoiceStudioService()
    # Load saved voices on startup (MCP or empty fallback)
    vs.list_voices()

    # -----------------------------------------------------------------
    # Main window
    # -----------------------------------------------------------------
    window = QApplication.activeWindow()
    if window is None:
        # Build the full main window
        home = HomeView()
        activity = ActivityWidget()

        # Wire home view signals
        home.set_read_handler(lambda: log.info("Read requested from HomeView"))
        home.set_stop_handler(lambda: log.info("Stop requested from HomeView"))
        home.set_voice_engine("SAPI (offline)")
        home.set_voice("")

        # Wire VoiceStudio into the home view
        home.set_voice_engine_callback(vs.list_voices)
        # Pass the VoiceStudio service so HomeView can clone/design/generate
        home.set_voice_service(vs)

        # Set up the central main window
        from src_pyside.ui.main_window import MainWindow as MW

        mw = MW()
        mw.setWindowTitle("Read Aloud")
        mw.resize(980, 640)

        # Set up the tab widget: Read tab = HomeView, Activity tab = ActivityWidget
        # We'll set the central widget manually since QMainWindow needs it.
        # The MainWindow widget already has a DockPanel layout; we just
        # set its internal content.

        # For now, show a simple stacked setup:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(0, 0, 0, 0)

        tab_widget = QTabWidget()
        tab_widget.addTab(home, "Read")
        tab_widget.addTab(activity, "Activity")

        lay.addWidget(tab_widget)
        mw.setCentralWidget(container)

        # Wire the settings action into the main window
        # The main window has a SettingsButton (gear) that opens this dialog.
        settings_dlg = SettingsDialog(voice_service=vs)
        # Connect the gear button's click to open settings
        # We'll find it by finding the ReadAloud main window and its children
        # For now, connect via a direct reference stored on the mw:
        mw._settings_dialog = settings_dlg
        settings_dlg.accepted.connect(mw._on_settings_accepted)
        settings_dlg.rejected.connect(mw._on_settings_rejected)

        # Show the window (offscreen – will be captured by tests)
        mw.show()
        mw.raise_()

    else:
        window.raise_()

    # -------------------------------------------------------------
    # Return the app exec status
    # -------------------------------------------------------------
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
