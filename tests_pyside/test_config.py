"""Tests for the PySide6 configuration service."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from contextlib import contextmanager
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src_pyside.config import DEFAULTS, ConfigService


@contextmanager
def temp_config(data=None):
    """Yield a temporary settings.json path, optionally seeded with *data*."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "settings.json"
        if data is not None:
            path.write_text(json.dumps(data), encoding="utf-8")
        yield path


class ConfigServiceTests(unittest.TestCase):
    def test_unknown_keys_survive_and_defaults_exist(self):
        with temp_config({"legacy_key": "keep", "hotkey_read": "Ctrl+Alt+R"}) as path:
            cfg = ConfigService(path).load()
            self.assertEqual("keep", cfg["legacy_key"])
            self.assertEqual("Ctrl+Alt+R", cfg["hotkey_read"])
            ConfigService(path).save(cfg)
            stored = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual("keep", stored["legacy_key"])
            self.assertEqual("Ctrl+Alt+R", stored["hotkey_read"])

    def test_missing_file_returns_defaults(self):
        with temp_config() as path:
            cfg = ConfigService(path).load()
            self.assertEqual(DEFAULTS, cfg)

    def test_corrupt_json_falls_back_to_defaults(self):
        with temp_config() as path:
            path.write_text("{bad json", encoding="utf-8")
            self.assertEqual(DEFAULTS, ConfigService(path).load())

    def test_tkinter_config_round_trips(self):
        """A config written by the Tkinter app loads and saves unchanged."""
        stored = {
            "hotkey_read": "ctrl+alt+r",
            "hotkey_voice": "ctrl+alt+v",
            "hotkey_stop": "ctrl+alt+x",
            "capture_method": "clipboard",
            "tts_engine": "edge",
            "offline_voice": "",
            "sapi_rate": -3,
            "edge_voice": "en-US-JennyNeural",
            "edge_rate": "+10%",
            "volume": 42,
            "max_chars": 1200,
            "llm_enabled": True,
            "llm_base_url": "http://localhost:1234/v1",
            "llm_model": "local-model",
            "llm_mode": "summarize",
            "llm_translate_to": "French",
            "llm_prompt": "Be brief",
            "llm_timeout": 30,
            "whisper_cache": "C:\\voicebox models",
            "whisper_model_path": "",
            "whisper_model": "Systran/faster-whisper-base",
            "voice_seconds": 3.5,
            "input_device": None,
            "whisper_language": "en",
        }
        self.assertEqual(set(DEFAULTS), set(stored))
        with temp_config(stored) as path:
            cfg = ConfigService(path).load()
            self.assertEqual(stored, cfg)
            ConfigService(path).save(cfg)
            self.assertEqual(stored, json.loads(path.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
