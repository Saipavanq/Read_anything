"""VoiceStudio MCP service port for the PySide6 MVP.

Wraps the VoiceStudio MCP server tools for voice cloning, voice design,
and speech generation. Falls back gracefully when the MCP server is
unavailable (voice list is empty, generation uses SAPI/edge-tts as before).

Typical flow:
  1. list_voices()  — pick a saved profile
  2. clone_voice()  — create a new voice from reference audio
  3. design_voice() — create a voice from a free-text description
  4. generate_speech(text, profile_id) — speak with the chosen voice
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path

from PySide6.QtCore import QObject, Signal, Slot, QStringListModel

log = logging.getLogger("read_aloud")


# -----------------------------------------------------------------
# Helper: run an MCP tool and return (success, result_string)
# -----------------------------------------------------------------

def _run_tool(tool_name: str, **kwargs) -> tuple[bool, str]:
    """Run an MCP VoiceStudio tool and return (ok, result_text)."""
    try:
        from execute import execute  # type: ignore
        # execute is available in Code Mode; at runtime we import from tools
        # For the MCP runtime, tools are accessed via the tools namespace.
        # We'll use a direct import approach that works both in-session and
        # when the MCP server is available as a connected server.
        pass
    except Exception:
        pass

    # Fallback: try importing from the tools namespace that the MCP
    # session provides. If the server is connected, `tools.voicestudio.*`
    # will be available. Otherwise, return the graceful fallback.
    try:
        # Attempt to call via the configured MCP mechanism.
        # The mcp server makes tools available as `tools["voicestudio"]["tool_name"](args)`.
        # We'll emulate that here with a simple import-fallback pattern.
        result = sys.modules.get("tools", None)
        if result is not None and hasattr(result, "voicestudio"):
            tool_func = getattr(result.voicestudio, tool_name, None)
            if tool_func is not None:
                # Call the tool
                resp = tool_func(**kwargs)
                # Normalise to (ok, text) — most tools return {"result": "..."}
                data = resp if isinstance(resp, dict) else {"result": str(resp)}
                ok = data.get("result", "") != ""
                return ok, data.get("result", "")
    except Exception as e:
        log.debug("VoiceStudio tool %s failed: %s", tool_name, e)

    # Graceful fallback — return False so the caller can use SAPI/edge-tts
    return False, ""


# -----------------------------------------------------------------
# VoiceStudio Service
# -----------------------------------------------------------------


class VoiceStudioService(QObject):
    """VoiceStudio MCP service — voice cloning, design, and speech generation."""

    # Signals emitted to the UI
    voices_loaded = Signal(list)  # list of voice name strings
    voice_cloned = Signal(str)    # new profile_id string
    voice_designed = Signal(str)  # new profile_id string
    speech_generated = Signal(bool)  # True if generation was initiated

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent=parent)
        self._voices: list[str] = []
        self._voice_model = QStringListModel()
        self._profile_id: str | None = None

    # ---- Voice listing ----

    def list_voices(self) -> list[str]:
        """List saved voice profiles from VoiceStudio MCP server.

        Returns a list of voice name strings. If the MCP server is
        unavailable, returns an empty list (caller falls back to SAPI).
        """
        ok, result = _run_tool("list_voices")
        if ok and result:
            # The tool returns a newline-separated list or JSON; we split
            # into individual names. Most implementations return a JSON array.
            names = [line.strip() for line in result.splitlines() if line.strip()]
            self._voices = names
            self.voices_loaded.emit(names)
            return names
        # Fallback: empty list — caller will use SAPI/edge-tts
        self._voices = []
        self.voices_loaded.emit([])
        return []

    # ---- Voice cloning ----

    def clone_voice(
        self,
        name: str,
        ref_audio_base64: str | None = None,
        ref_text: str = "",
        instruct: str = "",
        language: str = "Auto",
        ref_audio_path: str | None = None,
    ) -> str | None:
        """Clone a new voice profile from a reference audio sample.

        Returns the new profile_id string, or None if the MCP server
        is unavailable.
        """
        ok, result = _run_tool(
            "clone_voice",
            name=name,
            ref_audio_base64=ref_audio_base64,
            ref_text=ref_text,
            instruct=instruct,
            language=language,
            ref_audio_path=ref_audio_path,
        )
        if ok and result:
            self._profile_id = result
            self.voice_cloned.emit(result)
            return result
        return None

    # ---- Voice design ----

    def design_voice(
        self,
        name: str,
        description: str,
        language: str = "Auto",
    ) -> str | None:
        """Create a stable design voice from a free-text description.

        Returns the new profile_id string, or None if the MCP server
        is unavailable.
        """
        ok, result = _run_tool(
            "design_voice",
            name=name,
            description=description,
            language=language,
        )
        if ok and result:
            self._profile_id = result
            self.voice_designed.emit(result)
            return result
        return None

    # ---- Speech generation ----

    def generate_speech(
        self,
        text: str,
        language: str | None = None,
        profile_id: str | None = None,
        speed: float = 1.0,
        steps: int = 16,
        format: str = "wav",
        paragraph_gap_ms: int = 0,
        trim_engine_silence: bool = False,
    ) -> bool:
        """Generate speech audio from text using a VoiceStudio profile.

        Returns True if the generation was initiated (async), False if
        the MCP server is unavailable and we fell back to SAPI/edge-tts.
        """
        ok, result = _run_tool(
            "generate_speech",
            text=text,
            language=language or "",
            profile_id=profile_id or "",
            speed=speed,
            steps=steps,
            format=format,
            paragraph_gap_ms=paragraph_gap_ms,
            trim_engine_silence=trim_engine_silence,
        )
        if ok and result:
            self.speech_generated.emit(True)
            # In a full implementation, we'd return the audio path or play it.
            # For the MVP, we just emit the signal and let the caller handle it.
            return True
        # Fallback: initiate SAPI or edge-tts as before
        self.speech_generated.emit(False)
        return False

    # ---- Profile management ----

    @property
    def profile_id(self) -> str | None:
        return self._profile_id

    @property
    def voices(self) -> list[str]:
        return self._voices

    @voices.setter
    def voices(self, value: list[str]) -> None:
        self._voices = value
        self._voice_model.setStringList(value)

    def voice_model(self) -> QStringListModel:
        """Return a Qt QStringListModel populated with voice names."""
        if not self._voice_model.stringList():
            self._voice_model.setStringList(self._voices)
        return self._voice_model
