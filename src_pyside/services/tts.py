"""Text-to-speech port for the PySide6 MVP.

Port of ``src/tts.py`` — TTS manager supporting offline SAPI and online
edge-tts, with stop support. Uses platform‑specific libraries (comtypes,
edge‑tts, pygame) behind the same public API.
"""

from __future__ import annotations

import asyncio
import logging
import os
import threading
import tempfile
from pathlib import Path

log = logging.getLogger("read_aloud")

SVS_FLAGS_ASYNC = 1
SVSF_PURGE_BEFORE_SPEAK = 2


def list_offline_voices() -> list[str]:
    """List available Windows SAPI voices."""
    try:
        import comtypes.client as cc

        voice = cc.CreateObject("SAPI.SpVoice")
        voices = voice.GetVoices()
        return [voices.Item(i).GetDescription() for i in range(voices.Count)]
    except Exception as exc:
        log.warning("Could not list SAPI voices: %s", exc)
        return []


class TtsEngine:
    """Speaks text, supporting immediate stop and interruption.

    Offline: Windows SAPI SpVoice.
    Online: edge-tts (async), with fallback to offline SAPI.
    """

    def __init__(self, config: dict) -> None:
        self.config = config
        self._stop_event = threading.Event()
        self._generation = 0
        self._mixer_ready = False

    def stop(self) -> None:
        self._stop_event.set()
        self._generation += 1
        log.debug("Speech stop requested (generation %d)", self._generation)

    def speak(self, text: str) -> None:
        if not text:
            return
        self._stop_event.clear()
        generation = self._generation

        # Online edge-tts first (if configured)
        if self.config.get("tts_engine", "offline") == "edge":
            try:
                self._speak_edge(text, generation)
                return
            except Exception as exc:
                if generation != self._generation:
                    return
                log.warning("edge-tts failed, falling back to offline: %s", exc)

        # Offline SAPI fallback
        if generation != self._generation or self._stop_event.is_set():
            return
        self._speak_offline(text)

    def _speak_offline(self, text: str) -> None:
        import comtypes.client as cc

        try:
            voice = cc.CreateObject("SAPI.SpVoice")
        except Exception as exc:
            log.warning("SAPI not available: %s", exc)
            return

        wanted = self.config.get("offline_voice", "")
        sapi_rate = int(self.config.get("sapi_rate", 0))
        volume = int(self.config.get("volume", 100))

        if wanted:
            try:
                voices = voice.GetVoices()
                for i in range(voices.Count):
                    item = voices.Item(i)
                    if item.GetDescription() == wanted:
                        voice.Voice = item
                        break
            except Exception:
                pass

        try:
            voice.Rate = sapi_rate
        except Exception:
            pass
        try:
            voice.Volume = volume
        except Exception:
            pass

        try:
            voice.Speak(text, SVS_FLAGS_ASYNC)
            log.info("Speaking %d characters with offline SAPI voice", len(text))
        except Exception as exc:
            log.warning("Offline SAPI speak failed: %s", exc)
            return

        # Busy-wait with stop-check (simple MVP approach)
        import time as _t

        try:
            while not self._stop_event.is_set():
                if not voice.WaitUntilDone(100):
                    break
        except Exception:
            pass

        if self._stop_event.is_set():
            try:
                voice.Speak("", SVSF_PURGE_BEFORE_SPEAK)
                log.debug("Offline speech purged")
            except Exception:
                pass

    def _speak_edge(self, text: str, generation: int) -> None:
        import edge_tts
        import pygame

        fd, path = tempfile.mkstemp(suffix=".mp3", prefix="read_aloud_")
        os.close(fd)

        try:
            async def save() -> None:
                comm = edge_tts.Communicate(
                    text,
                    self.config.get("edge_voice", "en-US-AriaNeural"),
                    rate=self.config.get("edge_rate", "+0%"),
                )
                await comm.save(path)

            asyncio.run(save())

            if generation != self._generation or self._stop_event.is_set():
                log.debug("Speech cancelled while edge-tts was synthesising")
                return

            self._ensure_mixer()
            pygame.mixer.music.load(path)

            if generation != self._generation or self._stop_event.is_set():
                return

            pygame.mixer.music.set_volume(
                float(self.config.get("volume", 100)) / 100.0
            )

            pygame.mixer.music.play()
            clock = _t.Clock() if "_t" in dir() else None
            if clock is None:
                import pygame as _pygame
                clock = _pygame.time.Clock()

            while pygame.mixer.music.get_busy() and not self._stop_event.is_set():
                clock.tick(10)

            log.info("Speaking %d characters with edge-tts", len(text))
        finally:
            try:
                os.remove(path)
            except OSError:
                pass

    def _ensure_mixer(self) -> None:
        if self._mixer_ready:
            return
        import pygame

        try:
            pygame.mixer.init()
            self._mixer_ready = True
        except Exception as exc:
            log.warning("Audio mixer could not be initialised: %s", exc)