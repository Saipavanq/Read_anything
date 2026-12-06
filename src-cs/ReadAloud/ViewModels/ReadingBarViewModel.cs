using System;
using ReadAloud.Models;
using ReadAloud.Services;

namespace ReadAloud.ViewModels;

/// <summary>
/// Data shown in the floating bar: a short status, the sentence currently
/// being spoken, and overall read progress.
/// </summary>
public sealed class ReadingBarViewModel : ObservableObject
{
    private readonly ReadingBarService _bar;
    private readonly Action<Action>? _dispatcher;
    private PlaybackState _state;
    private bool _isProcessing;

    public ReadingBarViewModel(
        PlaybackService playback,
        ReadingBarService bar,
        Action<Action>? dispatcher = null)
    {
        if (playback is null)
        {
            throw new ArgumentNullException(nameof(playback));
        }

        _bar = bar ?? throw new ArgumentNullException(nameof(bar));
        _dispatcher = dispatcher;

        _state = playback.State;
        playback.StateChanged += UpdateState;
    }

    public PlaybackState State
    {
        get => _state;
        private set => SetProperty(ref _state, value);
    }

    public bool IsProcessing => _isProcessing;

    public string StatusText => _isProcessing
        ? "PROCESSING…"
        : _state.Status switch
        {
            PlaybackStatus.Playing => "READING ALOUD",
            PlaybackStatus.Paused => "PAUSED",
            PlaybackStatus.Completed => "FINISHED",
            _ => "READ ALOUD"
        };

    /// <summary>The sentence being spoken, or the whole text when unsplit.</summary>
    public string DisplayText =>
        _isProcessing && string.IsNullOrWhiteSpace(_state.Text)
            ? "Getting your text ready…"
            : _state.Sentences.Count > 0 && _state.CurrentSentenceIndex < _state.Sentences.Count
                ? _state.Sentences[_state.CurrentSentenceIndex]
                : _state.Text;

    public int ProgressPercent => (int)Math.Round(_state.Progress * 100);

    /// <summary>Enter the pre-speech phase; the bar glows while this is true.</summary>
    public void BeginProcessing()
    {
        _isProcessing = true;
        RaisePropertyChanged(nameof(IsProcessing));
        RaisePropertyChanged(nameof(StatusText));
        RaisePropertyChanged(nameof(DisplayText));
    }


    /// <summary>Leave the pre-speech phase (for example, when a read fails).</summary>
    public void EndProcessing()
    {
        _isProcessing = false;
        RaisePropertyChanged(nameof(IsProcessing));
        RaisePropertyChanged(nameof(StatusText));
        RaisePropertyChanged(nameof(DisplayText));
    }

    /// <summary>Update the displayed values without touching the show/hide service.</summary>
    public void UpdateDisplay(PlaybackState state)
    {
        _isProcessing = false;
        State = state;
        RaisePropertyChanged(nameof(IsProcessing));
        RaisePropertyChanged(nameof(StatusText));
        RaisePropertyChanged(nameof(DisplayText));
        RaisePropertyChanged(nameof(ProgressPercent));
    }

    public void UpdateState(PlaybackState state)
    {
        void Apply()
        {
            UpdateDisplay(state);
            _bar.UpdateState(state);
        }

        if (_dispatcher is null)
        {
            Apply();
        }
        else
        {
            _dispatcher(Apply);
        }
    }
}
