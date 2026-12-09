"""Settings dialog for the PySide6 MVP — Basic and Advanced tabs.

Mirroring the C# WPF SettingsWindow layout: two-tab structure with
Basic (appearance, hotkeys, capture, voice/playback, reading bar,
automation) and Advanced (privacy, voice library, history,
startup and background).
"""

from __future__ import annotations

from PySide6.QtCore import Qt, QObject, Signal, Slot, QTimer
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QWidget,
    QScrollArea,
    QGroupBox,
    QStackedLayout,
    QComboBox,
    QCheckBox,
    QSlider,
    QTextBox,
    QGridLayout,
)

from src_pyside.messages import get


# ------------------------------------------------------------------
# Helper: styled combo box
# ------------------------------------------------------------------

def _styled_combo(parent=None):
    cb = QComboBox(parent=parent)
    cb.setStyleSheet(
        """
        QComboBox {
            min-height: 28px;
            border: 1px solid #5a9bd5;
            border-radius: 4px;
            padding: 2px 4px;
            background: #1e1e1e;
            color: #f0f0f0;
        }
        QComboBox QAbstractItemView {
            background: #1e1e1e;
            color: #f0f0f0;
            selection-background-color: #5a9bd5;
        }
        """
    )
    return cb


# ------------------------------------------------------------------
# Settings dialog
# ------------------------------------------------------------------


class SettingsDialog(QDialog):
    """Two-tab (Basic / Advanced) settings dialog for Read Aloud."""

    # Signals emitted when the user changes something
    color_mode_changed = Signal(str)
    theme_changed = Signal(str)
    hotkey_read_changed = Signal(str)
    hotkey_stop_changed = Signal(str)
    capture_method_changed = Signal(str)
    reading_bar_toggled = Signal(bool)
    auto_read_toggled = Signal(bool)
    run_in_background_toggled = Signal(bool)
    start_with_windows_toggled = Signal(bool)
    minimize_to_tray_toggled = Signal(bool)
    history_retention_changed = Signal(int)
    show_activity_toggled = Signal(bool)

    def __init__(
        self,
        config: dict | None = None,
        parent: QWidget | None = None,
        voice_service: object | None = None,
    ) -> None:
        super().__init__(parent=parent)
        self.setWindowTitle("Read Aloud — Settings")
        self.resize(720, 640)
        self.setStyleSheet(
            """
            QDialog {
                background: #1e1e1e;
                color: #f0f0f0;
            }
            QGroupBox {
                border: 1px solid #333333;
                border-radius: 6px;
                margin-top: 12px;
                padding-top: 8px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 3px 0 3px;
                color: #aaaaaa;
            }
            QComboBox {
                min-height: 28px;
                border: 1px solid #5a9bd5;
                border-radius: 4px;
                padding: 2px 4px;
                background: #1e1e1e;
                color: #f0f0f0;
            }
            QComboBox QAbstractItemView {
                background: #1e1e1e;
                color: #f0f0f0;
                selection-background-color: #5a9bd5;
            }
            QSlider::groove:horizontal {
                height: 8px;
                background: #333333;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #5a9bd5;
                width: 18px;
                margin: -2px 0;
                border-radius: 4px;
            }
            QCheckBox {
                color: #f0f0f0;
                spacing: 4px;
            }
            QPushButton {
                min-width: 80px;
                min-height: 30px;
                background: #5a9bd5;
                color: white;
                border-radius: 6px;
            }
            QPushButton:hover { background: #4a8acd; }
            QPushButton:pressed { background: #3a7ab5; }
        """
        )
        # -----------------------------------------------------------------
        # Default / merged config
        # -----------------------------------------------------------------
        default = {
            "color_mode": "system",
            "theme": "aurora",
            "hotkey_read": "Ctrl+Alt+R",
            "hotkey_stop": "Ctrl+Alt+X",
            "capture_method": "clipboardfirst",
            "reading_bar_enabled": False,
            "auto_read_selection": False,
            "run_in_background": False,
            "start_with_windows": False,
            "minimize_to_tray": True,
            "history_retention_days": 30,
            "show_activity_panel": False,
        }
        self.config = dict(default)
        if config:
            self.config.update(config)

        # VoiceStudio service reference (set by main.py)
        self._voice_service = voice_service

        # -----------------------------------------------------------------
        # Layout: button bar + tab widget
        # -----------------------------------------------------------------
        button_lay = QHBoxLayout()
        self.btn_save = QPushButton("Save")
        self.btn_save.clicked.connect(self._on_save)
        self.btn_cancel = QPushButton("Close")
        self.btn_cancel.clicked.connect(self.reject)
        button_lay.addStretch()
        button_lay.addWidget(self.btn_save)
        button_lay.addWidget(self.btn_cancel)

        self.tab_widget = QTabWidget()

        # --- Basic tab ---
        self._build_basic_tab()
        # --- Advanced tab ---
        self._build_advanced_tab()

        self.tab_widget.addTab(self.basic_widget, "Basic")
        self.tab_widget.addTab(self.advanced_widget, "Advanced")

        main_lay = QVBoxLayout(self)
        main_lay.setContentsMargins(20, 20, 20, 20)
        main_lay.setSpacing(12)
        main_lay.addWidget(self.tab_widget)
        main_lay.addLayout(button_lay)

    # ---- Basic tab ----

    def _build_basic_tab(self) -> None:
        self.basic_widget = QWidget()
        lay = QVBoxLayout(self.basic_widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # Appearance
        g_appearance = QGroupBox("Appearance")
        g_appearance.setStyleSheet(
            "QGroupBox { font-weight: 600; } QGroupBox::title { left: 10px; }"
        )
        g_lay = QVBoxLayout(g_appearance)

        self.cb_color_mode = _styled_combo()
        self.cb_color_mode.setAccessibleName("color mode combo")
        self.cb_color_mode.addItems(["Windows default", "Dark", "Light"])
        self.cb_color_mode.setCurrentIndex(
            ["system", "dark", "light"].index(self.config["color_mode"])
        )
        self.cb_color_mode.currentIndexChanged.connect(
            lambda i: self.color_mode_changed.emit(["system", "dark", "light"][i])
        )
        g_lay.addWidget(QLabel("Color mode"))
        g_lay.addWidget(self.cb_color_mode)

        self.cb_theme = _styled_combo()
        self.cb_theme.addItems(["aurora", "orbit"])
        self.cb_theme.setCurrentIndex(
            ["aurora", "orbit"].index(self.config["theme"])
        )
        self.cb_theme.currentIndexChanged.connect(
            lambda i: self.theme_changed.emit(["aurora", "orbit"][i])
        )
        g_lay.addWidget(QLabel("Theme"))
        g_lay.addWidget(self.cb_theme)

        lay.addWidget(g_appearance)

        # Hotkeys
        g_hotkeys = QGroupBox("Hotkeys")
        g_hk_lay = QVBoxLayout(g_hotkeys)

        self.le_hotkey_read = QTextBox()
        self.le_hotkey_read.setReadOnly(True)
        self.le_hotkey_read.setText(self.config["hotkey_read"])
        self.le_hotkey_read.setAccessibleName("read hotkey field")
        g_hk_lay.addWidget(QLabel("Read hotkey"))
        g_hk_lay.addWidget(self.le_hotkey_read)

        self.le_hotkey_stop = QTextBox()
        self.le_hotkey_stop.setReadOnly(True)
        self.le_hotkey_stop.setText(self.config["hotkey_stop"])
        self.le_hotkey_stop.setAccessibleName("stop hotkey field")
        g_hk_lay.addWidget(QLabel("Stop hotkey"))
        g_hk_lay.addWidget(self.le_hotkey_stop)

        lay.addWidget(g_hotkeys)

        # Capture
        g_capture = QGroupBox("Capture")
        gc_lay = QVBoxLayout(g_capture)

        self.cb_capture_method = _styled_combo()
        self.cb_capture_method.setAccessibleName("capture mode combo")
        self.cb_capture_method.addItems(["ClipboardFirst", "ClipboardOnly", "UIAFirst", "UIAOnly"])
        self.cb_capture_method.setCurrentIndex(
            ["clipboardfirst", "clipboardonly", "uiafirst", "uiaonly"].index(
                self.config["capture_method"]
            )
        )
        self.cb_capture_method.currentIndexChanged.connect(
            lambda i: self.capture_method_changed.emit(
                ["clipboardfirst", "clipboardonly", "uiafirst", "uiaonly"][i]
            )
        )
        gc_lay.addWidget(QLabel("Capture mode"))
        gc_lay.addWidget(self.cb_capture_method)

        self.cb_clipboard_restore = QCheckBox("Restore clipboard after capture")
        self.cb_clipboard_restore.setAccessibleName("restore clipboard checkbox")
        self.cb_clipboard_restore.setChecked(self.config["reading_bar_enabled"] is not None and self.config["reading_bar_enabled"])
        # NOTE: reading_bar_enabled maps loosely; we'll wire real logic later
        gc_lay.addWidget(self.cb_clipboard_restore)

        lay.addWidget(g_capture)

        # Voice and playback
        g_voice = QGroupBox("Voice and playback")
        gv_lay = QVBoxLayout(g_voice)

        self.cb_tts_engine = _styled_combo()
        self.cb_tts_engine.setAccessibleName("TTS engine combo")
        self.cb_tts_engine.addItems(["SAPI (offline)", "Piper (local)", "Edge (online)"])
        self.cb_tts_engine.setCurrentIndex(
            ["SAPI (offline)", "Piper (local)", "Edge (online)"].index(
                self.config.get("tts_engine", "offline")
            )
        )
        gv_lay.addWidget(QLabel("Speech engine"))
        gv_lay.addWidget(self.cb_tts_engine)

        self.sb_volume.setAccessibleName("volume slider")
        self.sb_volume.setRange(0, 100)
        self.sb_volume.setValue(self.config.get("volume", 100))
        gv_lay.addWidget(QLabel("Volume"))
        gv_lay.addWidget(self.sb_volume)

        self.sb_speed.setAccessibleName("speed slider")
        self.sb_speed.setRange(50, 300)
        self.sb_speed.setValue(self.config.get("speed", 100))
        gv_lay.addWidget(QLabel("Speed (%)"))
        gv_lay.addWidget(self.sb_speed)

        # VoiceStudio operations
        g_vs = QGroupBox("VoiceStudio")
        g_vs_lay = QVBoxLayout(g_vs)
        self.btn_list_voices = QPushButton("List Saved Voices")
        self.btn_list_voices.setAccessibleName("list voices button")
        self.btn_list_voices.clicked.connect(self._on_list_voices)
        g_vs_lay.addWidget(self.btn_list_voices)

        self.btn_clone_voice = QPushButton("Clone Voice from Audio...")
        self.btn_clone_voice.setAccessibleName("clone voice button")
        self.btn_clone_voice.clicked.connect(self._on_clone_voice)
        g_vs_lay.addWidget(self.btn_clone_voice)

        self.btn_design_voice = QPushButton("Design Voice from Text...")
        self.btn_design_voice.setAccessibleName("design voice button")
        self.btn_design_voice.clicked.connect(self._on_design_voice)
        g_vs_lay.addWidget(self.btn_design_voice)

        self.btn_generate = QPushButton("Generate Speech with Selected Voice")
        self.btn_generate.setAccessibleName("generate speech button")
        self.btn_generate.clicked.connect(self._on_generate_speech)
        g_vs_lay.addWidget(self.btn_generate)

        lay.addWidget(g_vs)

        lay.addWidget(g_voice)

        # Reading bar
        g_bar = QGroupBox("Reading bar")
        g_bar_lay = QVBoxLayout(g_bar)

        self.cb_reading_bar = QCheckBox("Show reading bar at the top of the screen while reading")
        self.cb_reading_bar.setAccessibleName("reading bar enabled checkbox")
        self.cb_reading_bar.setChecked(self.config["reading_bar_enabled"])
        self.cb_reading_bar.toggled.connect(self.reading_bar_toggled.emit)
        g_bar_lay.addWidget(self.cb_reading_bar)

        lay.addWidget(g_bar)

        # Automation
        g_autom = QGroupBox("Automation")
        g_autom_lay = QVBoxLayout(g_autom)

        self.cb_auto_read = QCheckBox("Auto-read selected text on mouse release")
        self.cb_auto_read.setAccessibleName("auto read checkbox")
        self.cb_auto_read.setChecked(self.config["auto_read_selection"])
        self.cb_auto_read.toggled.connect(self.auto_read_toggled.emit)
        g_autom_lay.addWidget(self.cb_auto_read)

        self.cb_run_bg = QCheckBox("Run in background (keep hotkeys active when closed)")
        self.cb_run_bg.setAccessibleName("run in background checkbox")
        self.cb_run_bg.setChecked(self.config["run_in_background"])
        self.cb_run_bg.toggled.connect(self.run_in_background_toggled.emit)
        g_autom_lay.addWidget(self.cb_run_bg)

        self.cb_start_windows = QCheckBox("Start with Windows")
        self.cb_start_windows.setAccessibleName("start with windows checkbox")
        self.cb_start_windows.setChecked(self.config["start_with_windows"])
        self.cb_start_windows.toggled.connect(self.start_with_windows_toggled.emit)
        g_autom_lay.addWidget(self.cb_start_windows)

        self.cb_minimize_tray = QCheckBox("Minimize to tray")
        self.cb_minimize_tray.setAccessibleName("minimize to tray checkbox")
        self.cb_minimize_tray.setChecked(self.config["minimize_to_tray"])
        self.cb_minimize_tray.toggled.connect(self.minimize_to_tray_toggled.emit)
        g_autom_lay.addWidget(self.cb_minimize_tray)

        lay.addWidget(g_autom)

    # ---- Advanced tab ----

    def _build_advanced_tab(self) -> None:
        self.advanced_widget = QWidget()
        lay = QVBoxLayout(self.advanced_widget)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)

        # Privacy
        g_privacy = QGroupBox("Privacy")
        g_p_lay = QVBoxLayout(g_privacy)

        self.cb_history_enabled = QCheckBox("Keep local read history")
        self.cb_history_enabled.setAccessibleName("keep history checkbox")
        self.cb_history_enabled.setChecked(self.config.get("history_enabled", False))
        self.cb_history_enabled.toggled.connect(
            lambda: self.show_activity_toggled.emit(
                self.cb_history_enabled.isChecked()
            )
        )
        g_p_lay.addWidget(self.cb_history_enabled)

        self.sb_retention.setAccessibleName("history retention slider")
        self.sb_retention.setRange(1, 365)
        self.sb_retention.setValue(self.config.get("history_retention_days", 30))
        self.sb_retention.valueChanged.connect(
            lambda v: self.history_retention_changed.emit(v)
        )
        g_p_lay.addWidget(QLabel("History retention (days)"))
        g_p_lay.addWidget(self.sb_retention)

        self.cb_show_activity = QCheckBox("Show activity panel")
        self.cb_show_activity.setAccessibleName("show activity checkbox")
        self.cb_show_activity.setChecked(self.config.get("show_activity", False))
        self.cb_show_activity.toggled.connect(self.show_activity_toggled.emit)
        g_p_lay.addWidget(self.cb_show_activity)

        lay.addWidget(g_privacy)

        # Voice library
        g_vl = QGroupBox("Voice library")
        g_vl_lay = QVBoxLayout(g_vl)
        g_vl_lay.addWidget(QLabel("Voice library management (available in later release)"))
        g_vl_lay.addStretch()
        lay.addWidget(g_vl)

        # History summary
        g_hist = QGroupBox("History")
        g_hist_lay = QVBoxLayout(g_hist)
        g_hist_lay.addWidget(QLabel("History settings grouped under Privacy above."))
        g_hist_lay.addStretch()
        lay.addWidget(g_hist)

        # Startup and background (shared with Basic, but repeat here for completeness)
        g_start = QGroupBox("Startup and Background")
        g_s_lay = QVBoxLayout(g_start)

        self.cb_start_windows2 = QCheckBox("Start with Windows")
        self.cb_start_windows2.setChecked(self.config["start_with_windows"])
        self.cb_start_windows2.toggled.connect(self.start_with_windows_toggled.emit)
        g_s_lay.addWidget(self.cb_start_windows2)

        self.cb_minimize_tray2 = QCheckBox("Minimize to tray")
        self.cb_minimize_tray2.setChecked(self.config["minimize_to_tray"])
        self.cb_minimize_tray2.toggled.connect(self.minimize_to_tray_toggled.emit)
        g_s_lay.addWidget(self.cb_minimize_tray2)

        lay.addWidget(g_start)

    # ---- Slots ----

    # ---- VoiceStudio operation slots ----

    def _on_list_voices(self) -> None:
        """List saved voices from VoiceStudio MCP server."""
        if not self._voice_service:
            QMessageBox.information(self, "VoiceStudio", "VoiceStudio service not available.")
            return
        voices = self._voice_service.list_voices()
        msg = "VoiceStudio saved voices:\n\n" + "\n".join(voices) if voices else "No saved voices (MCP server unavailable or empty).\nUsing SAPI/edge-tts as fallback."
        QMessageBox.information(self, "VoiceStudio – List Voices", msg)
        log.info("VoiceStudio voices listed: %d", len(voices) if voices else 0)

    def _on_clone_voice(self) -> None:
        """Open a simple input dialog to clone a new voice from reference audio."""
        if not self._voice_service:
            QMessageBox.warning(self, "VoiceStudio", "VoiceStudio service not available.")
            return
        text, ok = self._input_dialog("Clone Voice Name", "Enter a name for the new voice:")
        if ok and text:
            profile_id = self._voice_service.clone_voice(
                name=text,
                ref_text="",
                instruct="",
                language="Auto",
            )
            if profile_id:
                QMessageBox.information(self, "VoiceStudio – Clone Voice", f"Voice cloned: {profile_id}")
                log.info("Voice cloned: %s", profile_id)
            else:
                QMessageBox.warning(self, "VoiceStudio – Clone Failed", "Voice clone failed – MCP server unavailable")
                log.warning("Voice clone failed – MCP server unavailable")

    def _on_design_voice(self) -> None:
        """Open a simple input dialog to design a voice from a text description."""
        if not self._voice_service:
            QMessageBox.warning(self, "VoiceStudio", "VoiceStudio service not available.")
            return
        text, ok = self._input_dialog("Design Voice Description", "Enter a description for the new voice (e.g. ' warm, calm, male'):")
        if ok and text:
            profile_id = self._voice_service.design_voice(
                name=text.split()[0] if text.split() else "Custom",
                description=text,
                language="Auto",
            )
            if profile_id:
                QMessageBox.information(self, "VoiceStudio – Design Voice", f"Voice designed: {profile_id}")
                log.info("Voice designed: %s", profile_id)
            else:
                QMessageBox.warning(self, "VoiceStudio – Design Failed", "Voice design failed – MCP server unavailable")
                log.warning("Voice design failed – MCP server unavailable")

    def _on_generate_speech(self) -> None:
        """Generate speech from default text using the selected VoiceStudio voice."""
        if not self._voice_service:
            QMessageBox.warning(self, "VoiceStudio", "VoiceStudio service not available.")
            return
        text = "Hello world – Read Aloud VoiceStudio demo."
        profile_id = self._voice_service.profile_id or ""
        success = self._voice_service.generate_speech(
            text=text,
            profile_id=profile_id,
            speed=1.0,
            steps=16,
            format="wav",
            paragraph_gap_ms=0,
            trim_engine_silence=False,
        )
        if success:
            QMessageBox.information(self, "VoiceStudio – Generate Speech", f"Speech generation started with VoiceStudio voice (profile={profile_id})")
            log.info("Speech generation started with VoiceStudio voice (profile=%s)", profile_id)
        else:
            QMessageBox.warning(self, "VoiceStudio – Generate Failed", "VoiceStudio generation failed – falling back to SAPI/edge-tts")
            log.warning("VoiceStudio generation failed – falling back to SAPI/edge-tts")

    def _input_dialog(self, title: str, label: str) -> tuple[str, bool]:
        """Simple input dialog using QInputDialog."""
        from PySide6.QtWidgets import QInputDialog
        ok = False
        user_text, ok_button = QInputDialog.getText(None, title, label)
        if ok_button and user_text:
            return user_text, True
        return "", False

    def _on_save(self) -> None:
        # Persist config back (in a real app this would write to file)
        self.accept()

    def get_config(self) -> dict:
        """Return the current config as a dict (caller persists)."""
        self.config.update(
            {
                "color_mode": ["system", "dark", "light"][self.cb_color_mode.currentIndex()],
                "theme": ["aurora", "orbit"][self.cb_theme.currentIndex()],
                "hotkey_read": self.le_hotkey_read.toPlainText().strip() or self.config["hotkey_read"],
                "hotkey_stop": self.le_hotkey_stop.toPlainText().strip() or self.config["hotkey_stop"],
                "capture_method": ["clipboardfirst", "clipboardonly", "uiafirst", "uiaonly"][
                    self.cb_capture_method.currentIndex()
                ],
                "reading_bar_enabled": self.cb_reading_bar.isChecked(),
                "auto_read_selection": self.cb_auto_read.isChecked(),
                "run_in_background": self.cb_run_bg.isChecked(),
                "start_with_windows": self.cb_start_windows.isChecked(),
                "minimize_to_tray": self.cb_minimize_tray.isChecked(),
                "history_enabled": self.cb_history_enabled.isChecked(),
                "history_retention_days": self.sb_retention.value(),
                "show_activity": self.cb_show_activity.isChecked(),
                "tts_engine": ["SAPI (offline)", "Piper (local)", "Edge (online)"][
                    self.cb_tts_engine.currentIndex()
                ],
                "volume": self.sb_volume.value(),
                "speed": self.sb_speed.value(),
            }
        )
        return self.config
