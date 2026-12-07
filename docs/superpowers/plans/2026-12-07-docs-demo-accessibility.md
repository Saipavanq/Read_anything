# Docs, Demo GIF and Accessibility Verification Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rewrite the README for both apps, produce a real demo GIF from the shipped C# build, and verify keyboard/screen-reader accessibility across both implementations.

**Architecture:** Documentation-only plus a small capture script. No product code changes except accessibility fixes found during verification.

**Tech Stack:** Markdown, PowerShell screen capture, Pillow GIF assembly (ffmpeg if available), WPF UI Automation, Qt `QAccessible` introspection.

**Spec:** `docs/superpowers/specs/2026-12-07-ui-ux-modernization-design.md`

## Global Constraints

- Tagline: **"Read anything, hands-free — calm, offline-first text-to-speech for Windows."**
- Demo must show a state a shipped build can reproduce.
- Feature table marks LLM modes/voice commands Python-only; Piper, history and floating bar C#-only.
- Committed author email is `156502419+Saipavanq@users.noreply.github.com`.

## Review Focus

- GIF must not show the removed mini player, Stop button, Dismiss button or percentage.
- README quick-start must name both launchers and the correct config paths.
- Troubleshooting must cover no-selection, engine failure, hidden startup, and onboarding.
- Accessibility claims must be backed by an automated name check.

---

### Task 1: README overhaul

**Files:**
- Modify: `README.md`
- Test: `tests/test_readme.py` (Python unittest, no Qt needed)

**Interfaces:**
- Produces: documented sections `tagline`, `Demo`, `Features`, `Quick start`, `Keyboard`, `Accessibility`, `Troubleshooting`.

- [ ] **Step 1: Write failing test**

```python
def test_readme_required_sections():
    text = Path("README.md").read_text(encoding="utf-8")
    for section in ("Read anything, hands-free", "## Demo", "## Features",
                    "## Quick start", "## Keyboard", "## Accessibility",
                    "## Troubleshooting"):
        assert section in text
    assert "docs/demo.gif" in text
```

- [ ] **Step 2: Run to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests.test_readme -v`

- [ ] **Step 3: Rewrite README**

Include the tagline, both launchers (`run-pyside.bat`, `dist-cs\ReadAloud.exe`), config paths, feature table with C#/PySide6 columns, keyboard map, accessibility notes, and a troubleshooting matrix with the four Review Focus cases.

- [ ] **Step 4: Run to verify it passes**

- [ ] **Step 5: Commit**

`git commit -m "docs: rewrite README with tagline, features and troubleshooting"`

---

### Task 2: Demo GIF

**Files:**
- Create: `docs/capture_demo.ps1`
- Create: `docs/demo.gif`
- Modify: `README.md`

**Interfaces:**
- Produces: `docs/demo.gif` (≤ 8 seconds, ≤ 12 MB).

- [ ] **Step 1: Write failing test**

```python
def test_demo_gif_exists_and_is_small():
    gif = Path("docs/demo.gif")
    assert gif.exists()
    assert gif.stat().st_size <= 12 * 1024 * 1024
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Capture and assemble**

`docs/capture_demo.ps1` launches the installed C# exe, sets text via UI Automation, invokes Read, captures the top-centre region at ~10 fps for 5 seconds into PNG frames, then assembles `docs/demo.gif` with Pillow (or ffmpeg if available). Delete raw frames after assembly. Verify visually that no removed control appears.

- [ ] **Step 4: Run to verify it passes**

- [ ] **Step 5: Commit**

`git commit -m "docs: add recorded demo GIF"`

---

### Task 3: Accessibility verification

**Files:**
- Create: `tests/test_accessibility_csharp.py`
- Create: `tests/test_accessibility_pyside.py`
- Modify: any UI file where a name is missing

**Interfaces:**
- Consumes: shipped C# exe and `run-pyside.bat`.

- [ ] **Step 1: Write failing tests**

C#: launch exe, use UI Automation to assert every primary control (`Read`, `Stop`, `Settings`, tab items, text box) exposes a non-empty `AutomationElement.Name`.
Qt: launch offscreen, assert `accessibleName()` non-empty for the same controls.

- [ ] **Step 2: Run to verify they fail**

- [ ] **Step 3: Fix any unnamed controls** and rerun.

- [ ] **Step 4: Run both tests; PASS**

- [ ] **Step 5: Commit**

`git commit -m "test(a11y): verify screen-reader names in both apps"`
