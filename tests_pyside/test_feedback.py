"""Feedback tests for the PySide6 MVP: messages, toasts, and onboarding."""

from __future__ import annotations

import sys
import unittest

from src_pyside.messages import get

from tests_pyside.test_config import temp_config, ConfigService as CsConfigService


class MessagesTests(unittest.TestCase):
    """Test the friendly‑message catalogue strings."""

    def test_known_keys_return_expected_text(self):
        expected = {
            "no_selection": "Select some text first, then press Ctrl+Alt+R.",
            "empty_text": "There's no text to read yet. Select some text first.",
            "capture_failed": "We couldn't capture the selected text. Please try again.",
            "engine_unavailable": "That voice isn't available right now. Please try another one.",
            "network_voice_failed": "The online voice couldn't be reached. Please try again or use an offline voice.",
            "llm_unavailable": "That reading mode isn't available right now. Please try again.",
            "mic_unavailable": "The microphone isn't available. Please check it and try again.",
            "read_failed": "That read did not start. Please try again.",
        }
        for key, exp in expected.items():
            with self.subTest(key=key):
                self.assertEqual(get(key), exp)

    def test_unknown_key_fallback(self):
        """Unknown keys fall back to the generic friendly text."""
        self.assertEqual(get("nonexistent_key_12345"), "Something went wrong. Please try again.")


class ConfigRoundTripTests(unittest.TestCase):
    """Verify that onboarding_completed survives config load/save."""

    def test_onboarding_flag_defaults_false(self):
        with temp_config({}) as path:
            cfg = CsConfigService(path).load()
            self.assertFalse(cfg.get("onboarding_completed", False))

    def test_onboarding_flag_persists(self):
        with temp_config({"onboarding_completed": True}) as path:
            cfg = CsConfigService(path).load()
            self.assertTrue(cfg["onboarding_completed"])
            CsConfigService(path).save(cfg)
            stored = __import__("json").loads(path.read_text(encoding="utf-8"))
            self.assertTrue(stored["onboarding_completed"])


if __name__ == "__main__":
    unittest.main()