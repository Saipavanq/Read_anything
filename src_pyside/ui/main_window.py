"""Main window for the PySide6 MVP — calm Read/Stop/gear shell with two tabs.

This module defines the ``MainWindow`` widget and helper views.  It does not
contain any Tkinter code; everything is pure PySide6 / Qt Widgets.
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import Qt, QSize, QTimer, Signal, Slot
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QSizePolicy,
    QSlider,
)

from src_pyside.messages import get
from src_pyside.services.hotkeys import describe, validate_hotkeys
from src_pyside.services.tts import TtsEngine
from src_pyside.services.voice import parse_command, VoiceCommandListener
from src_pyside.services.selection import capture_selected_text

log = logging.getLogger("read_aloud")


# ---------------------------------------------------------------------
# Colours / palette (kept simple – QSS will override at runtime)
# ---------------------------------------------------------------------

PRIMARY_BG = "#1e1e1e"
ACCENT = "#5a9bd5"
TEXT = "#f0f0f0"
MUTED = "#aaaaaa"
SUBTLE = "#333333"
WHITE = "#ffffff"


# ------------------------------------------------------------------
# Home view – the "Read" tab content (selection + controls)
# ------------------------------------------------------------------


class HomeView(QWidget):
    """Read tab: text area, voice/engine controls, playback disclosure."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent)
        self.setStyleSheet(
            f"""
            QWidget {{
                background: {PRIMARY_BG};
                color: {TEXT};
                font-size: 14px;
            }}
            QGroupBox {{
                font-weight: 600;
                border: 1px solid {SUBTLE};
                border-radius: 6px;
                margin-top: 12px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
            }}
            QPushButton {{
                min-width: 80px;
                min-height: 30px;
                background: {ACCENT};
                color: white;
                border-radius: 6px;
            }}
            QSlider::groove:horizontal {{
                height: 8px;
                background: {SUBTLE};
                border-radius: 4px;
            }}
            QSlider::handle:horizontal {{
                background: {ACCENT};
                width: 18px;
                margin: -2px 0;
                border-radius: 4px;
            }}
            QComboBox {{
                min-height: 28px;
                border: 1px solid {SUBTLE};
                border-radius: 4px;
                padding: 2px 4px;
                background: {SUBTLE};
                color: {TEXT};
            }}
            QLabel {{
                line-height: 1.4;
            }}
        """
        )

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 20, 20, 20)
        lay.setSpacing(12)

        # --- Top: greeting + status ---
        top = QVBoxLayout()
        top.setSpacing(4)

        self.greeting = QLabel("Ready to listen?")
        self.greeting.setAccessibleName("greeting")
        self.greeting.setStyleSheet("font-size: 24px; font-weight: SemiBold;")
        top.addWidget(self.greeting)

        self.status = QLabel("Select text and press Read")
        self.status.setAccessibleName("status")
        self.status.setStyleSheet("font-size: 13px; color: " + MUTED)
        top.addWidget(self.status)

        lay.addLayout(top)

        # --- Text area ---
        self.text_area = QLabel(
            "Select text on any screen, or paste it below, then press **Read**."
        )
        self.text_area.setAccessibleName("text area")
        self.text_area.setWordWrap(True)
        self.text_area.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.text_area.setStyleSheet(
            f"""
            QLabel {{
                background: {SUBTLE};
                color: {TEXT};
                border-radius: 6px;
                padding: 12px;
                min-height: 120px;
            }}
            """
        )
        lay.addWidget(self.text_area)

        # --- Voice / Engine group ---
        g_voice = QGroupBox("Voice and playback")
        gv = QVBoxLayout(g_voice)
        gv.setSpacing(6)

        self.engine_cb = QComboBox()
        self.engine_cb.setAccessibleName("speech engine")
        self.engine_cb.addItems(["SAPI (offline)", "Piper (local)", "Edge (online)"])
        gv.addWidget(QLabel("Speech engine"))
        gv.addWidget(self.engine_cb)

        self.voice_cb = QComboBox()
        self.voice_cb.setAccessibleName("voice")
        gv.addWidget(QLabel("Voice"))
        gv.addWidget(self.voice_cb)

        self.speed_slider.setAccessibleName("speed slider")
        self.speed_slider.setRange(50, 300)
        self.speed_slider.setValue(100)
        gv.addWidget(QLabel("Speed"))
        gv.addWidget(self.speed_slider)

        self.volume_slider.setAccessibleName("volume slider")
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(100)
        gv.addWidget(QLabel("Volume"))
        gv.addWidget(self.volume_slider)

        lay.addWidget(g_voice)

        # --- Capture group ---
        g_cap = QGroupBox("Capture mode")
        gc = QVBoxLayout(g_cap)
        gc.setSpacing(4)

        self.capture_uia = QPushButton("UI Automation")
        self.capture_uia.setAccessibleName("UI Automation capture button")
        self.capture_uia.clicked.connect(self._capture_uia)
        gc.addWidget(self.capture_uia)

        self.capture_clipboard = QPushButton("Clipboard (Ctrl+C)")
        self.capture_clipboard.setAccessibleName("Clipboard capture button")
        self.capture_clipboard.clicked.connect(self._capture_clipboard)
        gc.addWidget(self.capture_clipboard)

        lay.addWidget(g_cap)

        # --- Activity summary ---
        g_act = QGroupBox("Activity")
        ga = QVBoxLayout(g_act)
        ga.setSpacing(2)
        self.activity_label = QLabel("No activity yet.")
        self.activity_label.setAccessibleName("activity summary")
        ga.addWidget(self.activity_label)
        lay.addWidget(g_act)

        # --- Read / Stop buttons ---
        btns = QHBoxLayout()
        self.btn_read = QPushButton("Read")
        self.btn_read.setDefault(True)
        self.btn_read.clicked.connect(self._on_read)
        btns.addWidget(self.btn_read)

        self.btn_stop = QPushButton("Stop")
        self.btn_stop.clicked.connect(self._on_stop)
        btns.addWidget(self.btn_stop)

        lay.addLayout(btns)

        # Initial state
        self._update_controls(False)

    # -----------------------------------------------------------------
    # API
    # -----------------------------------------------------------------

    def set_read_handler(self, handler) -> None:
        """Called by the parent window to handle the Read action."""
        self._read_handler = handler

    def set_stop_handler(self, handler) -> None:
        """Called by the parent window to handle the Stop action."""
        self._stop_handler = handler

    def set_voice_engine(self, engine: str) -> None:
        """Set the TTS engine combo selection."""
        idx = self.engine_cb.findText(engine)
        if idx >= 0:
            self.engine_cb.setCurrentIndex(idx)

    def set_voice(self, voice: str) -> None:
        """Set the voice combo selection."""
        idx = self.voice_cb.findText(voice)
        if idx >= 0:
            self.voice_cb.setCurrentIndex(idx)

    def set_activity(self, text: str) -> None:
        """Append a new activity entry."""
        self.activity_label.setText(
            (self.activity_label.text().strip() + " | " + text).strip()
        )

    def set_reading(self, reading: bool) -> None:
        """Enable / disable controls while a read is in progress."""
        self._update_controls(reading)

    # -----------------------------------------------------------------
    # Slots
    # -----------------------------------------------------------------

    @Slot()
    def _on_read(self) -> None:
        if hasattr(self, "_read_handler") and self._read_handler:
            self._read_handler()

    @Slot()
    def _on_stop(self) -> None:
        if hasattr(self, "_stop_handler") and self._stop_handler:
            self._stop_handler()

    @Slot()
    def _capture_uia(self) -> None:
        text = capture_selected_text("uia")
        if text:
            self.text_area.setText(text)
            self.set_activity("UIA capture (" + str(len(text)) + " chars)")

    @Slot()
    def _capture_clipboard(self) -> None:
        text = capture_selected_text("clipboard")
        if text:
            self.text_area.setText(text)
            self.set_activity("Clipboard capture (" + str(len(text)) + " chars)")

    def _update_controls(self, busy: bool) -> None:
        en = not busy
        self.engine_cb.setEnabled(en)
        self.voice_cb.setEnabled(en)
        self.speed_slider.setEnabled(en)
        self.volume_slider.setEnabled(en)
        self.capture_uia.setEnabled(en)
        self.capture_clipboard.setEnabled(en)
        self.btn_read.setEnabled(en)
        self.btn_stop.setEnabled(not en)

    # ---- Settings dialog wiring ----

    def _on_settings_accepted(self) -> None:
        """Called when the user clicks Save in the settings dialog."""
        log.info("Settings saved")
        # In a full implementation, we'd persist the config here.
        # For the MVP, just accept and close.
        self._settings_dialog = None

    def _on_settings_rejected(self) -> None:
        """Called when the user clicks Close/Cancel in the settings dialog."""
        log.info("Settings closed without saving")
        self._settings_dialog = None