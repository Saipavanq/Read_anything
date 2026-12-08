# Read Aloud — selected-text speech assistant

Modernize the Read Aloud app's UI/UX: Tkinter → PySide6 MVP and WPF redesign with calm Read/Stop/gear shell, Activity tab, onboarding/toasts/friendly errors, Basic/Advanced settings, subtler glowing reading bar.

---

## 🏷️ Tagline

> **Read Aloud** — hear any selected text, with a calm interface, friendly errors, and two implementations: a C# WPF full-feature app and a Python PySide6 MVP port.

---

## 📦 Feature Table

| Feature | C# WPF | PySide6 MVP |
|---|---|---|
| Visible window with Read/Stop/gear header | ✅ | ✅ |
| Activity tab with read history | ✅ | ✅ |
| Friendly error messages (catalogue) | ✅ | ✅ |
| Non-focusing toast notifications | ✅ | ✅ |
| First-run onboarding (first visible window) | ✅ | ✅ |
| Basic + Advanced settings tabs | ✅ | ✅ |
| Subtle glowing reading bar | ✅ | ✅ (planned) |
| Tray residency + hotkeys | ✅ | ✅ |
| Speech engines: SAPI, Piper, Edge | ✅ | ✅ (SAPI + Edge) |
| Local LLM modes (summarize/simplify/translate) | ✅ | ❌ |
| Voice library | ✅ | ❌ |
| Voice commands (faster-whisper) | ✅ | ✅ (basic parsing) |
| Read history | ✅ | ❌ |
| Config: `%APPDATA%\Read Aloud\settings.json` | ✅ | `config/settings.json` |
| Onboarding key: `onboarding_completed` | ✅ (default false) | ✅ (default false) |

---

## 🚀 Quick Start

### C# WPF (full feature set)

```bat
:: Launch from repo root
run.bat
:: Or double-click the standalone exe:
dist\ReadAloud\ReadAloud.exe
```

1. The **Read Aloud** window opens on your desktop.
2. Select text in any application (browser, Word, PDF, etc.).
3. Press **`Ctrl+Alt+R`**, or click **Read** in the window.
4. The selected text is read aloud with the glowing reading bar at the top of the screen.
5. Press **`Ctrl+Alt+X`** to stop at any time.
6. Hide to tray: `⊞ Win + H` or click the **Minimize to tray** button.
7. Restore from tray: click the tray icon → **Show**.
8. Exit fully: tray → **Quit**.

### PySide6 MVP (feature subset — no Piper, no history, no voice library)

```bat
:: Launch from repo root
run-pyside.bat
:: Or: python -m src_pyside.main  (QT_QPA_PLATFORM=offscreen for CI)
```

1. The **Read Aloud** window opens on your desktop.
2. Select text in any application.
3. Press **`Ctrl+Alt+R`**, or click **Read** in the window.
4. The selected text is read aloud.
5. Press **`Ctrl+Alt+X`** to stop.
6. Hide to tray: click the **Hide** button (or close button with "Run in background" enabled).
7. Restore from tray: click the tray icon.
8. Exit fully: tray → **Quit**.

> **Note:** The PySide6 MVP carries the Python feature set only (no Piper TTS, no history, no voice library, no floating reading bar). For the full feature set, use the C# WPF app.

---

## ⌨️ Keyboard Map

| Key | Action |
|---|---|
| **`Ctrl+Alt+R`** | Read selected text aloud (global hotkey) |
| **`Ctrl+Alt+V`** | Voice command mode (push-to-talk) |
| **`Ctrl+Alt+X`** | Stop speaking immediately |
| **`⊞ Win + H`** / **Minimize to tray** | Hide window to tray (keeps hotkeys active) |
| **Tray → Show** | Restore the main window from tray |
| **Tray → Quit** | Exit the application completely |

> In **Settings**, all hotkeys are editable. Voice command hotkey is `Ctrl+Alt+V` by default.

---

## 🛠️ Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| **Nothing happens on the hotkey** | Another app is using the same key combination | Change the hotkey in **Settings → Hotkeys**. Check `logs/app.log`. |
| **"No text selected"** | No text is currently selected, or the capture method can't access it | Select text first, or switch capture method to **clipboard** in Settings (some PDF viewers don't expose UI Automation). |
| **LLM mode not applied** | Local LLM server is not running | Start **LM Studio** (default `http://localhost:1234/v1`) and click **Detect local LLM** in Settings. |
| **Voice command fails** | Microphone not available, or Whisper model is still loading | Confirm a microphone is available; the first run loads the model and can take a few seconds. |
| **Online voice fails** | Network failure or edge-tts endpoint unavailable | The app automatically falls back to the offline Windows voice (SAPI). |
| **Reading bar not appearing** | Reading bar is disabled in Settings | Enable **Show reading bar** in **Settings → Voice and playback**. |
| **App minimizes to tray and won't open** | "Start with Windows" + "Minimize to tray" enabled, and window was hidden on minimize | Right-click the tray icon → **Show** to restore. |
| **Settings changes not saving** | Using `run-pyside.bat` without write permissions to `config/settings.json` | Run from `src_pyside\` directory, or run `run.bat` (C# WPF) which writes to `%APPDATA%`. |
| **Hotkey conflicts** | System-level hotkey conflict (e.g., some gaming apps, remote desktop) | Change to a different combination in Settings; avoid `Ctrl+Shift` combinations if they conflict with other apps. |

### Log Files

- **C# WPF:** `%APPDATA%\Read Aloud\logs\app.log`
- **PySide6:** `src_pyside/logs/app.log` (or beside the exe when packaged)

Every read request is tagged with a `request_id`. Use it to correlate capture, LLM processing, speech, and failure lines.

### Common Error Messages

| Error Key | Meaning | When Shown |
|---|---|---|
| `err_capture_failed` | Could not capture selected text via UIA or clipboard | Check the capture method in Settings; try **ClipboardOnly**. |
| `err_llm_unavailable` | No local LLM server running, falling back to verbatim read | Start LM Studio or Ollama, or leave mode on **Verbatim**. |
| `err_voice_not_available` | Requested voice model not found | Select a different voice in Settings, or use the default SAPI voice. |
| `err_onboarding_skipped` | Onboarding was already completed on a previous run | This is informational — onboarding only appears on first run. |

---

## 📦 Files & Locations

| Path | Description |
|---|---|
| `src-cs/ReadAloud/` | C# WPF source code |
| `src-pyside/` | Python PySide6 source code |
| `dist\ReadAloud\ReadAloud.exe` | Standalone Windows app (C# WPF) |
| `dist-pyside/ReadAloud/` | Planned PySide6 packaged app |
| `config/settings.json` | C# WPF config (app data) |
| `src_payload/config/settings.json` | PySide6 config |
| `%APPDATA%\Read Aloud\logs\app.log` | C# WPF diagnostics |
| `src_pyside/logs/app.log` | PySide6 diagnostics |
| `build.bat` | Rebuilds C# WPF standalone exe |
| `build-pyside.bat` | (Planned) PySide6 packaging script |
| `PLAN.md` | Approved plan and report |
| `docs/superpowers/plans/2026-12-07-csharp-ui-redesign.md` | C# UI redesign plan |
| `docs/superpowers/plans/2026-12-07-pyside6-app.md` | PySide6 plan |
| `docs/superpowers/plans/2026-12-07-docs-demo-accessibility.md` | Docs/demo/accessibility plan |

---

## 🐛 Reporting Issues

- Use the GitHub Issues tab for bug reports and feature requests.
- Include the `request_id` from the log file when reporting a read failure.
- Specify which implementation (C# WPF or PySide6) and the platform/OS version.

---

*Built with ❤️ for accessible, low-vision reading support.*