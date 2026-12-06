using System;
using System.Collections.Generic;
using ReadAloud.Models;
using ReadAloud.Services;
using ReadAloud.ViewModels;

namespace ReadAloud.Tests;

public sealed class ReadingBarTests
{
    [Fact]
    public void EnabledByDefault()
    {
        Assert.True(new AppConfig().ReadingBarEnabled);
    }

    [Fact]
    public void ShowProcessing_ShowsBarBeforePlayback()
    {
        var h = new Harness();

        h.Service.ShowProcessing();

        Assert.True(h.Service.IsVisible);
        Assert.Equal(1, h.View.ShowCalls);
    }

    [Fact]
    public void ShowProcessing_DoesNothingWhenDisabled()
    {
        var h = new Harness();
        h.Config.ReadingBarEnabled = false;

        h.Service.ShowProcessing();

        Assert.False(h.Service.IsVisible);
        Assert.Equal(0, h.View.ShowCalls);
    }

    [Fact]
    public void ProcessingStatus_ShowsPlaceholderThenClearsOnPlayback()
    {
        var h = new Harness();

        h.ViewModel.BeginProcessing();
        Assert.True(h.ViewModel.IsProcessing);
        Assert.Equal("PROCESSING…", h.ViewModel.StatusText);
        Assert.Equal("Getting your text ready…", h.ViewModel.DisplayText);

        h.ViewModel.UpdateDisplay(State(PlaybackStatus.Playing));
        Assert.False(h.ViewModel.IsProcessing);
        Assert.Equal("READING ALOUD", h.ViewModel.StatusText);
    }

    [Fact]
    public void Playing_ShowsBarAndForwardsState()
    {
        var h = new Harness();
        var state = State(PlaybackStatus.Playing);

        h.Service.UpdateState(state);

        Assert.True(h.Service.IsVisible);
        Assert.Equal(1, h.View.ShowCalls);
        Assert.Same(state, h.View.LastState);
    }

    [Fact]
    public void Playing_UpdatesWithoutShowingTwice()
    {
        var h = new Harness();

        h.Service.UpdateState(State(PlaybackStatus.Playing));
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        Assert.Equal(1, h.View.ShowCalls);
        Assert.Equal(2, h.View.UpdateCalls);
    }

    [Fact]
    public void Disabled_NeverShows()
    {
        var h = new Harness();
        h.Config.ReadingBarEnabled = false;

        h.Service.UpdateState(State(PlaybackStatus.Playing));

        Assert.False(h.Service.IsVisible);
        Assert.Equal(0, h.View.ShowCalls);
    }

    [Fact]
    public void Paused_KeepsBarVisible()
    {
        var h = new Harness();
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        h.Service.UpdateState(State(PlaybackStatus.Paused));

        Assert.True(h.Service.IsVisible);
        Assert.Equal(1, h.View.ShowCalls);
    }

    [Fact]
    public void Completed_AndStopped_HideBar()
    {
        var h = new Harness();
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        h.Service.UpdateState(State(PlaybackStatus.Completed));
        Assert.False(h.Service.IsVisible);
        Assert.Equal(1, h.View.HideCalls);

        h.Service.UpdateState(State(PlaybackStatus.Playing));
        h.Service.UpdateState(State(PlaybackStatus.Stopped));
        Assert.False(h.Service.IsVisible);
        Assert.Equal(2, h.View.HideCalls);
    }

    [Fact]
    public void Hide_ThenPlayingShowsAgain()
    {
        var h = new Harness();
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        h.Service.Hide();
        Assert.Equal(1, h.View.HideCalls);
        Assert.False(h.Service.IsVisible);

        h.Service.UpdateState(State(PlaybackStatus.Playing));
        Assert.Equal(2, h.View.ShowCalls);
        Assert.True(h.Service.IsVisible);
    }

    [Fact]
    public void DisabledWhileVisible_Hides()
    {
        var h = new Harness();
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        h.Config.ReadingBarEnabled = false;
        h.Service.UpdateState(State(PlaybackStatus.Playing));

        Assert.False(h.Service.IsVisible);
        Assert.Equal(1, h.View.HideCalls);
    }

    [Fact]
    public async Task ViewModel_ShowsCurrentSentenceStatusAndProgress()
    {
        var h = new Harness();
        h.Speech.AutoComplete = false;

        await h.Playback.PlayAsync("First sentence. Second sentence.", new VoiceOptions("Voice", 0, 100));

        Assert.Equal("READING ALOUD", h.ViewModel.StatusText);
        Assert.Equal("First sentence.", h.ViewModel.DisplayText);

        h.Speech.RaiseProgress(20, 1);
        Assert.True(h.ViewModel.ProgressPercent > 0);
    }

    [Fact]
    public void UpdateDisplay_DoesNotTriggerShowHideService()
    {
        var h = new Harness();

        // The window uses this for display-only updates; it must not recurse
        // back into the service and start an update/show/update loop.
        h.ViewModel.UpdateDisplay(State(PlaybackStatus.Playing));

        Assert.Equal("READING ALOUD", h.ViewModel.StatusText);
        Assert.False(h.Service.IsVisible);
        Assert.Equal(0, h.View.ShowCalls);
    }

    [Fact]
    public void ViewModel_AppliesOnDispatcher()
    {
        var h = new Harness();
        Action? queued = null;
        var viewModel = new ReadingBarViewModel(h.Playback, h.Service, action => queued = action);
        var state = State(PlaybackStatus.Playing);

        viewModel.UpdateState(state);

        Assert.NotNull(queued);
        Assert.NotSame(state, viewModel.State);
        queued!();
        Assert.Same(state, viewModel.State);
        Assert.True(h.Service.IsVisible);
    }

    private static PlaybackState State(PlaybackStatus status)
        => new(
            "First sentence. Second sentence.",
            new[] { "First sentence.", "Second sentence." },
            0,
            status,
            1.0,
            "Voice",
            TimeSpan.Zero,
            TimeSpan.FromSeconds(4),
            status == PlaybackStatus.Completed ? 1 : 0);

    private sealed class Harness
    {
        public Harness()
        {
            Service = new ReadingBarService(View, () => Config);
            Playback = new PlaybackService(Speech, () => Config);
            ViewModel = new ReadingBarViewModel(Playback, Service);
        }

        public AppConfig Config { get; } = new();

        public FakeReadingBarView View { get; } = new();

        public ReadingBarService Service { get; }

        public FakeSpeechEngine Speech { get; } = new();

        public PlaybackService Playback { get; }

        public ReadingBarViewModel ViewModel { get; }
    }

    private sealed class FakeSpeechEngine : ISpeechEngine
    {
        private Action? _speakCompleted;
        private Action<int, int>? _speakProgress;

        public event Action? SpeakCompleted
        {
            add => _speakCompleted += value;
            remove => _speakCompleted -= value;
        }

        public event Action<int, int>? SpeakProgress
        {
            add => _speakProgress += value;
            remove => _speakProgress -= value;
        }

        public bool AutoComplete { get; set; } = true;

        public bool IsSpeaking { get; private set; }

        public int StopCalls { get; private set; }

        public IReadOnlyList<VoiceInfo> GetVoices() => Array.Empty<VoiceInfo>();

        public void Speak(string text, VoiceOptions options)
        {
            IsSpeaking = true;
            if (AutoComplete)
            {
                IsSpeaking = false;
                _speakCompleted?.Invoke();
            }
        }

        public void Stop()
        {
            StopCalls++;
            IsSpeaking = false;
        }

        public void RaiseProgress(int position, int count) => _speakProgress?.Invoke(position, count);
    }

    private sealed class FakeReadingBarView : IReadingBarView
    {
        public int ShowCalls { get; private set; }

        public int HideCalls { get; private set; }

        public int UpdateCalls { get; private set; }

        public PlaybackState? LastState { get; private set; }

        public void Show() => ShowCalls++;

        public void Hide() => HideCalls++;

        public void Update(PlaybackState state)
        {
            UpdateCalls++;
            LastState = state;
        }
    }
}
