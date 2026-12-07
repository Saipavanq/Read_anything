# C# WPF UI/UX Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give the shipped C# WPF app a calm Read/Stop/gear shell, Activity tab, first-run onboarding, toasts, friendly errors, Basic/Advanced settings, and a subtler glowing bar without losing any current behavior.

**Architecture:** Keep the existing MVVM service graph in `App.xaml.cs`. Add small services (messages, toasts, onboarding, accessibility announcer) alongside the current ones; replace presentation XAML only. `ReadCoordinator` callbacks continue to drive the floating bar.

**Tech Stack:** C# / .NET 8 WPF, xUnit tests via `dotnet test`, SDK at `%LOCALAPPDATA%\Microsoft\dotnet\dotnet.exe`.

**Spec:** `docs/superpowers/specs/2026-12-07-ui-ux-modernization-design.md`

## Global Constraints

- No removal of hotkeys, tray residency, capture methods, SAPI/Piper/Edge voices, history, voice library, or the floating bar.
- Config keys are preserved; new key is `onboarding_completed` (default `false`).
- C# gains no LLM modes and no voice commands.
- Committed author email is `156502419+Saipavanq@users.noreply.github.com`.
- Publish output must be republished to `dist-cs/ReadAloud.exe` and copied to `%LOCALAPPDATA%\Programs\ReadAloud\ReadAloud.exe`.

## Review Focus

- First-run with a hidden launch must not open the window; onboarding waits for first visible window — test in `OnboardingServiceTests`.
- `Ctrl+X` must remain Cut in the text box; no window-local stop shortcut — test by asserting no `Ctrl+X` InputBinding in `MainWindow.xaml`.
- Playback controls must stay reachable (collapsed disclosure) — XAML content test.
- Toast/bar must never steal focus — assert `ShowActivated=False` and `Focusable=False` in XAML content test.
- Friendly message for every known failure kind, raw exception only in log — test catalogue lookup.

---

### Task 1: Friendly message catalogue

**Files:**
- Create: `src-cs/ReadAloud/Services/UserFacingMessages.cs`
- Test: `src-cs/ReadAloud.Tests/UserFacingMessagesTests.cs`

**Interfaces:**
- Produces: `public static class UserFacingMessages` with `public static string Get(string key)` and keys `no_selection`, `empty_text`, `capture_failed`, `engine_unavailable`, `network_voice_failed`, `llm_unavailable`, `mic_unavailable`, `read_failed`.

- [ ] **Step 1: Write failing test for known and unknown keys**

```csharp
[Theory]
[InlineData("no_selection", "Select some text first, then press Ctrl+Alt+R.")]
[InlineData("read_failed", "That read did not start. Please try again.")]
public void Get_KnownKey_ReturnsFriendlyText(string key, string expected) =>
    Assert.Equal(expected, UserFacingMessages.Get(key));

[Fact]
public void Get_UnknownKey_ReturnsGenericFriendlyText() =>
    Assert.Equal("Something went wrong. Please try again.", UserFacingMessages.Get("nope"));
```

Exact strings above are authoritative.

- [ ] **Step 2: Run test to verify it fails**

Run: `dotnet test src-cs/ReadAloud.sln --filter UserFacingMessagesTests`
Expected: FAIL — type not found.

- [ ] **Step 3: Implement catalogue**

Implement `Get` as a dictionary lookup with the exact strings from Step 1 and the generic fallback.

- [ ] **Step 4: Run test to verify it passes**

Run: same command. Expected: PASS.

- [ ] **Step 5: Commit**

`git commit -m "feat(messages): add friendly error catalogue"`

---

### Task 2: Toast service and view

**Files:**
- Create: `src-cs/ReadAloud/Services/ToastService.cs`
- Create: `src-cs/ReadAloud/Views/ToastWindow.xaml` + `.xaml.cs`
- Create: `src-cs/ReadAloud/ViewModels/ToastViewModel.cs`
- Modify: `src-cs/ReadAloud/App.xaml.cs`
- Test: `src-cs/ReadAloud.Tests/ToastTests.cs`

**Interfaces:**
- Consumes: `UserFacingMessages.Get(string key)` from Task 1.
- Produces: `ToastService.Show(string message, TimeSpan? duration = null)`, `ToastService.DismissAll()`, event `ToastShown(Action? announce)`.

- [ ] **Step 1: Write failing tests**

```csharp
[Fact]
public void Show_QueuesMessageAndRaisesAnnouncement()
{
    var h = new Harness();
    Action? announced = null;
    h.Service.ToastShown += a => announced = a;
    h.Service.Show("Select some text first, then press Ctrl+Alt+R.");
    Assert.Single(h.Service.Visible);
    Assert.NotNull(announced);
}

[Fact]
public void Show_UsesFriendlyKey()
{
    var h = new Harness();
    h.Service.ShowKey("no_selection");
    Assert.Contains("Select some text first", h.Service.Visible.Single());
}
```

- [ ] **Step 2: Run to verify it fails** — `dotnet test ... --filter ToastTests`, FAIL.

- [ ] **Step 3: Implement service and window**

`ToastWindow`: borderless, `AllowsTransparency=True`, `ShowInTaskbar=False`, `ShowActivated=False`, `Focusable=False`, bottom-right, rounded translucent card, auto-dismiss after 4s via `DispatcherTimer`. `ToastService` owns an `ObservableCollection<string> Visible` and raises `ToastShown` with an announce action. Wire creation in `App.OnStartup` next to the reading bar.

- [ ] **Step 4: Run to verify it passes** — same command, PASS.

- [ ] **Step 5: Commit**

`git commit -m "feat(toast): add non-focusing friendly toast stack"`

---

### Task 3: First-run onboarding

**Files:**
- Modify: `src-cs/ReadAloud/Models/AppConfig.cs` (add `bool OnboardingCompleted { get; set; }`)
- Modify: `src-cs/ReadAloud/Services/ConfigService.cs` (KnownKeys, Save, Apply)
- Create: `src-cs/ReadAloud/Services/OnboardingService.cs`
- Modify: `src-cs/ReadAloud/App.xaml.cs`
- Test: `src-cs/ReadAloud.Tests/OnboardingTests.cs`

**Interfaces:**
- Produces: `OnboardingService(bool completed, Action save)`, `bool ShouldShow`, `void Complete()`, `void Dismiss()`.

- [ ] **Step 1: Write failing tests**

```csharp
[Fact]
public void ShouldShow_TrueUntilCompleted() { /* default false -> true; Complete -> false */ }
[Fact]
public void HiddenStart_DoesNotForceWindow() { /* service has no ShowWindow call */ }
[Fact]
public void Config_RoundTripsOnboardingCompleted() { /* ConfigService save/load */ }
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Implement service and config key**

`ShouldShow => !_completed`; `Complete()` sets flag and invokes save; `Dismiss()` leaves flag unchanged. In `App`, show the onboarding card only from `ShowMainWindow()` when `ShouldShow`, never from `--hidden` startup.

- [ ] **Step 4: Run to verify it passes**

- [ ] **Step 5: Commit**

`git commit -m "feat(onboarding): add first-run three-step card"`

---

### Task 4: Main window shell and Activity tab

**Files:**
- Modify: `src-cs/ReadAloud/Views/MainWindow.xaml` + `.xaml.cs`
- Modify: `src-cs/ReadAloud/Views/HomeView.xaml`
- Modify: `src-cs/ReadAloud/ViewModels/MainViewModel.cs`
- Modify: `src-cs/ReadAloud/ViewModels/HomeViewModel.cs`
- Test: `src-cs/ReadAloud.Tests/ShellTests.cs`

**Interfaces:**
- Consumes: `ToastService`, `OnboardingService`, existing `MainViewModel.Home/History/VoiceLibrary`.
- Produces: `HomeViewModel.ShowPlayback`, `HomeViewModel.TogglePlaybackCommand`, `MainViewModel.ShowActivity`.

- [ ] **Step 1: Write failing XAML/content tests**

```csharp
[Fact]
public void Shell_HasReadStopGear()
{
    var xaml = File.ReadAllText(Resolve("src-cs/ReadAloud/Views/HomeView.xaml"));
    Assert.Contains("PrimaryButtonText", xaml);
    Assert.Contains("StopCommand", xaml);
    Assert.Contains("SettingsRequested", xaml);
}

[Fact]
public void Shell_HasNoCtrlXBinding()
{
    var xaml = File.ReadAllText(Resolve("src-cs/ReadAloud/Views/MainWindow.xaml"));
    Assert.DoesNotContain("Key=\"X\"", xaml);
}
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Restructure XAML and wire friendly errors**

Replace the sidebar with a header (title, Read, Stop, gear). Two tabs: Read and Activity; Activity hosts the existing `ItemsControl` bound to `Activity`. Add collapsed `Playback` disclosure containing the existing speed/skip/pause controls. `Hide to tray` becomes a gear-menu action. Preserve all bindings. Replace user-facing exception text in `HomeViewModel` and `ReadCoordinator` with `ToastService.ShowKey(...)`, keeping raw details in `logs/app.log` only. Add a test asserting a failed read shows a friendly toast and not a raw exception string.

- [ ] **Step 4: Run full test suite; expected PASS (198+ tests)**

- [ ] **Step 5: Commit**

`git commit -m "refactor(shell): calm Read/Stop/gear window with Activity tab"`

---

### Task 5: Settings Basic/Advanced tabs

**Files:**
- Modify: `src-cs/ReadAloud/Views/SettingsWindow.xaml`
- Modify: `src-cs/ReadAloud/ViewModels/SettingsViewModel.cs`
- Test: `src-cs/ReadAloud.Tests/SettingsTests.cs`

**Interfaces:**
- Consumes: all existing `SettingsViewModel` properties (unchanged names).
- Produces: `SettingsViewModel.SelectedTab` (`"basic"` / `"advanced"`), `ReplayOnboardingCommand`.

- [ ] **Step 1: Write failing test**

```csharp
[Fact]
public void Settings_RetainsEveryExistingPropertyAfterRegrouping()
{
    // Assert the same ApplyTo fields are present (no dropped config keys).
}
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Regroup XAML into two TabItems without changing bindings**

Basic: voice, engine, speed, volume, reading bar, replay onboarding. Advanced: hotkeys, capture, history/privacy, startup/background, theme, voice library, history.

- [ ] **Step 4: Run tests; PASS**

- [ ] **Step 5: Commit**

`git commit -m "refactor(settings): split Basic and Advanced tabs"`

---

### Task 6: Subtler translucent glowing bar

**Files:**
- Modify: `src-cs/ReadAloud/Views/ReadingBarWindow.xaml`
- Modify: `src-cs/ReadAloud/Views/ReadingBarWindow.xaml.cs`
- Test: `src-cs/ReadAloud.Tests/ReadingBarTests.cs`

**Interfaces:**
- Consumes: existing `ReadingBarService`, `ReadingBarViewModel`.

- [ ] **Step 1: Write failing XAML assertions**

```csharp
[Fact]
public void Bar_IsTranslucentAndNonFocusing()
{
    var xaml = File.ReadAllText(Resolve("src-cs/ReadAloud/Views/ReadingBarWindow.xaml"));
    Assert.Contains("AllowsTransparency=\"True\"", xaml);
    Assert.Contains("Focusable=\"False\"", xaml);
    Assert.DoesNotContain("Button", xaml);
}
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Tune visuals**

Lower gradient opacities, reduce glow pulse to `0.25–0.6`, reduce height to ~64, soften shadow blur to ~16, keep `PROCESSING…` and glow lifecycle.

- [ ] **Step 4: Run tests; PASS**

- [ ] **Step 5: Commit**

`git commit -m "style(reading-bar): make translucent and unobtrusive"`

---

### Task 7: Accessibility pass and republish

**Files:**
- Modify: `src-cs/ReadAloud/Views/*.xaml`
- Modify: `src-cs/ReadAloud/Services/ToastService.cs` (announcement)
- Modify: `README.md` (keyboard/accessibility note)
- Test: `src-cs/ReadAloud.Tests/AccessibilityTests.cs`

**Interfaces:**
- Produces: XAML content assertions for names and tab order.

- [ ] **Step 1: Write failing test**

```csharp
[Fact]
public void PrimaryControls_HaveAutomationNames()
{
    foreach (var file in new[] { "HomeView.xaml", "MainWindow.xaml", "SettingsWindow.xaml", "ReadingBarWindow.xaml" })
    {
        var xaml = File.ReadAllText(Resolve("src-cs/ReadAloud/Views/" + file));
        Assert.Contains("AutomationProperties.Name", xaml);
    }
}
```

- [ ] **Step 2: Run to verify it fails**

- [ ] **Step 3: Add names, descriptions, tab indices, live-region announcement**

- [ ] **Step 4: Run tests; PASS**

- [ ] **Step 5: Publish and install locally**

```bash
& "$env:LOCALAPPDATA\Microsoft\dotnet\dotnet.exe" publish src-cs/ReadAloud/ReadAloud.csproj -c Release -r win-x64 --self-contained true /p:PublishSingleFile=true /p:EnableCompressionInSingleFile=true /p:IncludeNativeLibrariesForSelfExtract=true -o dist-cs
Copy-Item dist-cs\ReadAloud.exe "$env:LOCALAPPDATA\Programs\ReadAloud\ReadAloud.exe" -Force
```

- [ ] **Step 6: Commit**

`git commit -m "feat(a11y): name all controls and republish app"`
