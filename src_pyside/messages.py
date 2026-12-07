"""Friendly error messages for the PySide6 UI — same catalogue as the C# app.

All strings are intentionally plain (no markup) so they render correctly
in toast notifications and onboarding cards alike.
"""

# Friendly message catalogue (8 keys, matching the C# UserFacingMessages).
MESSAGES = {
    "no_selection": "Select some text first, then press Ctrl+Alt+R.",
    "empty_text": "There's no text to read yet. Select some text first.",
    "capture_failed": "We couldn't capture the selected text. Please try again.",
    "engine_unavailable": "That voice isn't available right now. Please try another one.",
    "network_voice_failed": "The online voice couldn't be reached. Please try again or use an offline voice.",
    "llm_unavailable": "That reading mode isn't available right now. Please try again.",
    "mic_unavailable": "The microphone isn't available. Please check it and try again.",
    "read_failed": "That read did not start. Please try again.",
}


def get(key: str) -> str:
    """Return the friendly message for *key*, or a generic fallback."""
    return MESSAGES.get(key, "Something went wrong. Please try again.")