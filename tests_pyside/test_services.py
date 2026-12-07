"""Tests for the PySide6 service ports: selection, hotkeys, tray, TTS, LLM, voice."""

from __future__ import annotations

import sys
import unittest

from src_pyside.services.hotkeys import (
    validate_hotkeys,
    describe,
    to_pynput,
    _is_well_formed,
)
from src_pyside.services.selection import capture_selected_text
from src_pyside.services.llm import build_messages, valid_base_url
from src_pyside.services.voice import parse_command


class HotkeyTests(unittest.TestCase):
    """Validate hotkey config and descriptions."""

    def test_validate_read_hotkey(self):
        bindings, problems = validate_hotkeys(
            {"hotkey_read": "Ctrl+Alt+R", "hotkey_voice": "Ctrl+Alt+V", "hotkey_stop": "Ctrl+Alt+X"}
        )
        self.assertIn("read", bindings)
        self.assertEqual(bindings["read"], "<ctrl>+<alt>+r")

    def test_validate_malformed_hotkey(self):
        bindings, problems = validate_hotkeys(
            {"hotkey_read": "+", "hotkey_voice": "Ctrl+Alt+V", "hotkey_stop": "Ctrl+Alt+X"}
        )
        self.assertTrue(any("malformed" in p for p in problems))

    def test_describe(self):
        self.assertEqual(describe("ctrl+alt+r"), "Ctrl+Alt+R")
        self.assertEqual(describe("ctrl+shift+s"), "Ctrl+Shift+S")

    def test_to_pynput(self):
        self.assertEqual(to_pynput("Ctrl+Alt+R"), "<ctrl>+<alt>+r")
        self.assertEqual(to_pynput("Shift+F1"), "<shift>+<f1>")


class SelectionTests(unittest.TestCase):
    """Selection capture basic sanity (skips UIA if unavailable)."""

    def test_capture_selected_text_returns_string_or_none(self):
        # Should not crash; returns None when no text available in this env.
        result = capture_selected_text("uia")
        self.assertIsNone(result) or isinstance(result, str)


class LlmTests(unittest.TestCase):
    """LLM config and message building."""

    def test_build_messages_summarize(self):
        cfg = {"llm_enabled": True, "llm_translate_to": "English", "llm_prompt": ""}
        msgs = build_messages("Hello world", "summarize", cfg)
        self.assertEqual(len(msgs), 2)
        self.assertEqual(msgs[0]["role"], "system")

    def test_build_messages_translate(self):
        cfg = {
            "llm_enabled": True,
            "llm_translate_to": "Spanish",
            "llm_prompt": "",
        }
        msgs = build_messages("Hello world", "translate", cfg)
        self.assertIn("Spanish", msgs[0]["content"])

    def test_valid_base_url(self):
        self.assertTrue(valid_base_url("http://localhost:1234/v1"))
        self.assertFalse(valid_base_url("localhost:1234"))
        self.assertFalse(valid_base_url(""))


class VoiceTests(unittest.TestCase):
    """Voice command parsing."""

    def test_parse_stop(self):
        self.assertEqual(parse_command("stop"), ("stop", None))

    def test_parse_verb_at(self):
        self.assertEqual(parse_command("read this"), ("read", "verbatim"))

    def test_parse_summarize(self):
        self.assertEqual(parse_command("summarize this"), ("read", "summarize"))

    def test_parse_unknown(self):
        self.assertEqual(parse_command("foo bar"), ("unknown", "foo bar"))


if __name__ == "__main__":
    unittest.main()