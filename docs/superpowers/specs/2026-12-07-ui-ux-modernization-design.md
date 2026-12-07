# UI/UX modernization design (C# WPF + Python PySide6)

Date: 2026-12-07
Status: Draft — awaiting approval

## Decisions made during review

- **C# feature set stays as it is.** It has no LLM reading modes and no voice commands; this work does not add them. The README feature table marks those as Python-only.
- **PySide6 carries the Python MVP feature set only** (per user choice): selection capture, SAPI/offline + Edge voices, LLM reading modes, Whisper voice commands, tray, hotkeys. It does not gain Piper, history, voice library, or the floating bar.
- Playback controls (Pause/Resume, Previous/Next, Speed, Clear) stay available in a collapsed **Playback** disclosure on the Read tab. **Hide to tray** moves to the gear menu. No existing behaviour is deleted.
- The two apps keep their own config paths (`%APPDATA%\Read Aloud\settings.json` for C#, `config/settings.json` for Python), with aligned key names where they overlap. There is no shared single file.
- Window-local `Ctrl+R` / `Ctrl+X` are removed from the design: `Ctrl+X` is Cut. Use the buttons or the existing global `Ctrl+Alt+R` / `Ctrl+Alt+X`.
- Onboarding appears on the first **visible** main window. A hidden startup never forces the window open; the flag is set when the user restores it.

## Problem and intent

Read Aloud has two implementations. The one people actually run is the C# WPF app (`dist-cs\ReadAloud.exe`); it grew organically and now has a dense Home view, a separate mini-player (recently removed), an activity log embedded in the main window, a long single settings dialog, and a floating reading bar that was added incrementally. The older Python/Tkinter MVP (`src\main.py`) still exists and still uses Tkinter.

The user wants both experiences brought to a calm, modern, minimal standard **without losing existing behavior**: global hotkeys, tray residency, selection capture, offline/online voices, LLM reading modes, voice commands, history, and the floating bar. They also want first-run guidance, immediate feedback, friendly errors, reusable documentation, and real keyboard/screen-reader accessibility.

The user explicitly chose **both** implementations (option 3).

## Goals

1. Main window reads as one calm action surface: **Read**, **Stop**, and a **Settings gear**; logs moved to their own **Activity** tab.
2. First launch teaches the three-step flow without blocking keyboard use.
3. Every read action gives instant feedback: a toast and the floating bar visible in the same interaction.
4. Settings split into **Basic** and **Advanced** so everyday controls are one glance away.
5. Floating bar is translucent, compact, unobtrusive, and keeps the pulsing glow from request until the read ends.
6. Raw exceptions/logs never appear in the UI; one central message catalogue supplies friendly text.
7. README gets a tagline, demo GIF, feature table, and troubleshooting section.
8. Keyboard-only and screen-reader users can complete every primary task in both apps.

## Non-goals

- Removing hotkeys, tray behavior, capture fallbacks, speech engines, LLM modes, voice commands, or history.
- Replacing the C# app with the Python one, or merging the codebases.
- Building a macOS/Linux installer; both remain Windows-first.
- Re-recording audio or changing TTS quality.
- Pixel-perfect parity between the two apps — each follows the same design language using its native toolkit.

## Anti-goals (what would make this fail)

- A prettier window where `Ctrl+Alt+R`, stop, tray restore, or selection capture silently stop working.
- An onboarding overlay that traps focus or cannot be dismissed with the keyboard.
- "Accessible" controls with no names, no visible focus, or no live announcements.
- A demo GIF that shows a state no shipped build can reproduce.

## Constraints

- The installed executable is the C# WPF build; it must keep working and be republished locally.
- `PySide6` and `customtkinter` are **not** installed in `.venv` today (`tkinter` is). PySide6 is chosen over CustomTkinter because Qt's accessibility bridge is materially better and the user asked for screen-reader support.
- Existing config JSON must remain readable by both apps; unknown keys are preserved by `ConfigService`.
- `dist-cs/ReadAloud.exe` is a tracked, large (~68 MB) binary; rebuilds are committed.

## Approaches considered

| Approach | What it means | Trade-off | Verdict |
| --- | --- | --- | --- |
| A. C# WPF redesign only | Modernize the app that is actually shipped | Doesn't literally replace Tkinter | Rejected by user |
| B. Python Tkinter → PySide6 only | New PySide6 MVP app | Doesn't change the app on the user's desktop | Rejected by user |
| C. Both | Redesign C# shell, rewrite Python MVP in PySide6, shared docs pass | Largest scope; two build paths | **Chosen** |

## Order of work (agreed by the user's choice of "both")

1. **Phase A — C# WPF redesign.** Highest value: this is the running app. Keep all services; replace the shell/XAML.
2. **Phase B — Python PySide6 rewrite.** Port the MVP feature set into a new `src_pyside/` package with its own launcher and requirements.
3. **Phase C — Docs, demo GIF, accessibility sweep.** One README for both apps, one recorded GIF, final keyboard/screen-reader verification.

## Shared design language

- Warm neutral surfaces, quiet borders, generous whitespace, one teal accent (`#2E7D78` light / `#6FE3DA` dark glow).
- Type: Segoe UI Variable (WPF) / system UI font (Qt), 12px minimum body, 11px minimum secondary.
- Controls: rounded 10–14px, visible focus ring, no colour-only status.
- Motion: 180–260ms ease, respect reduced-motion where the toolkit supports it.
- Tokens live in one place per app (`Themes/` in WPF, `styles.qss` + palette module in Qt).

## Phase A — C# WPF

### Main window

- Replace the left navigation rail with a compact header: product name, **Read** (primary), **Stop**, and a gear button.
- Content area has two tabs: **Read** (large text box, character count, status line, voice/speed summary, and a collapsed **Playback** disclosure holding Pause/Resume, Previous/Next, Speed and Clear) and **Activity** (the existing `ActivityLog` entries, timestamped, scrollable).
- Voice Library and History remain reachable: gear → Settings → Advanced contains links/cards that host the existing `VoiceLibraryView` and `HistoryView`. **Hide to tray** also moves to the gear menu. Nothing is deleted.
- Buttons and tabs get `AutomationProperties.Name`, `AutomationId`, explicit `KeyboardNavigation.TabIndex`, and visible focus visuals. The global `Ctrl+Alt+R` / `Ctrl+Alt+X` hotkeys stay unchanged; no window-local letter shortcuts are added.

### Settings

- `SettingsWindow` becomes a two-tab dialog.
- **Basic**: voice, speech engine, speed, volume, reading bar toggle, onboarding replay button.
- **Advanced**: hotkeys, capture method and clipboard restore, history retention/privacy, startup/background mode, theme/colour mode, "Voice library" and "History" links.
- Existing `SettingsViewModel` properties and `ConfigService` keys are kept; only the presentation is regrouped. Existing tests continue to pass.

### Onboarding and feedback

- `OnboardingService` reads `onboarding_completed` (default false). On the first **visible** main window it shows a small three-step card on the Read tab: select text → press `Ctrl+Alt+R` → stop with `Ctrl+Alt+X`, with **Got it** setting the flag and returning focus to the text box. Esc dismisses without forcing the flag; a hidden startup never forces the window open.
- `ToastService` shows short, friendly, auto-dismissing messages (≈4s) in a bottom-right stack; it raises a live-region announcement for screen readers. The floating bar still appears on the same interaction via the existing `ReadCoordinator` callbacks.

### Floating bar

- Keep the existing `ReadingBarWindow` window/event model. Reduce visual weight: lower opacity background, smaller glow amplitude (≈0.25–0.6), compact height, smaller speaker glyph, subtle progress line, no buttons (already true).
- Keep `PROCESSING…` → reading status transition and the glow from request to completion.
- Bar and toast never steal focus (`ShowActivated=False`, `Focusable=False`).

### Friendly errors

- Add `UserFacingMessages` (static catalogue keyed by failure kind: no selection, empty text, capture failure, engine unavailable, network voice failed, LLM unavailable, mic unavailable).
- Services continue to log raw exceptions to `logs/app.log`; only the catalogue text goes to toasts and the Activity tab.

### Accessibility (WPF)

- Names/descriptions on every interactive and status element; live region for status/toasts; logical tab order; visible focus; keyboard equivalents for all buttons; no colour-only meaning; respect Windows high contrast by using dynamic brushes.

## Phase B — Python PySide6

### Structure

- New folder `src_pyside/` (keeps legacy `src/` untouched until migration is verified):
  - `main.py` — application bootstrap, `QApplication`, tray, global hotkeys.
  - `ui/main_window.py`, `ui/settings_dialog.py`, `ui/onboarding.py`, `ui/toast.py`, `ui/reading_bar.py`, `ui/activity.py`, `styles/palette.py`, `styles/styles.qss`.
  - `services/` — thin ports of selection capture, SAPI/Piper/Edge TTS, LLM modes, voice commands, config, logging.
  - `messages.py` — same friendly catalogue as C#, translated to Python.
- `requirements-pyside.txt` adds `PySide6>=6.8`; existing deps stay.
- `run-pyside.bat` launches the new app offscreen-testable via `QT_QPA_PLATFORM=offscreen` in CI/tests.
- `config/settings.json` remains the Python app's config source of truth; unknown keys are preserved the same way `ConfigService` preserves them in C#. The C# app keeps `%APPDATA%\Read Aloud\settings.json`.

### Behaviour parity (Python MVP feature set only)

- Selection capture (UIA first, clipboard fallback with restore), `Ctrl+Alt+R` read / `Ctrl+Alt+X` stop / voice hotkey, tray menu with Quit, offline SAPI + online Edge voices, LLM modes (verbatim/summarize/simplify/translate/custom), local Whisper voice commands.
- New UI patterns: two-tab main window (Read / Activity), Basic/Advanced settings, onboarding, toasts. Piper, history, voice library and the floating reading bar remain C#-only.

### Accessibility (Qt)

- `setAccessibleName`/`setAccessibleDescription` on all widgets, `QShortcut` equivalents for every button, `QAccessible.updateAccessibility` announcements for status/toasts, tab order, visible focus via QSS, minimum hit target 32px, no colour-only status.

## Phase C — Docs and verification

- README: tagline, "Read anything, hands-free — calm, offline-first text-to-speech for Windows", a `docs/demo.gif` recorded from the finished C# build (Pillow frame capture + GIF assembly if ffmpeg is unavailable), a feature table (Capture, Voices, Offline, LLM, Voice commands, Tray, Floating bar, Accessibility) with C#/PySide6 columns that marks LLM modes and voice commands Python-only, and Piper, history and the floating bar C#-only, quick start for both launchers, keyboard map, and troubleshooting matrix.
- Verify: `dotnet test` and Python unit tests; launch both apps and exercise read/stop/onboarding/settings; keyboard-only pass and screen-reader name check on primary controls.
- Republish `dist-cs/ReadAloud.exe` and copy to `%LOCALAPPDATA%\Programs\ReadAloud\ReadAloud.exe`.

## Left to the builder

- Exact spacing/padding values and final colour hexes within the stated tokens.
- Whether the demo GIF uses ffmpeg (if present) or Pillow frame assembly.
- File-level test layout for the Python app (unittest to match the existing suite).
