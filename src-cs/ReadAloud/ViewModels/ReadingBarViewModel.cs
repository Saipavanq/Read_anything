using System;
using System.Windows.Input;
using ReadAloud.Models;
using ReadAloud.Services;

namespace ReadAloud.ViewModels;

/// <summary>
/// Data shown in the floating bar: a short status, the sentence currently
/// being spoken, and overall read progress.
/// </summary>
public sealed class ReadingBarViewModel : ObservableObject
{
    private readonly PlaybackService _playback;
    private readonly ReadingBarService _bar;
    private readonly Action<Action>? _dispatcher;
    private PlaybackState _state;

    public ReadingBarViewModel(
        PlaybackService playback,
        ReadingBarService bar,
        Action<Action>? dispatcher = null)
    {
        _playback = playback ?? throw new ArgumentNullException(nameof(playback));
        _bar = bar ?? throw new ArgumentNullException(nameof(bar));
        _dispatcher = dispatcher;

        _state = playback.State;
        playback.StateChanged += UpdateState;

        DismissCommand = new RelayCommand(_ => _bar.Dismiss());
        StopCommand = new RelayCommand(_ => _playback.Stop());
    }

    public PlaybackState State
    {
        get => _state;
        private set => SetProperty(ref _state, value);
    }

    public string StatusText => _state.Status switch
    {
        PlaybackStatus.Playing => "READING ALOUD",
        PlaybackStatus.Paused => "PAUSED",
        PlaybackStatus.Completed => "FINISHED",
        _ => "READ ALOUD"
    };

    /// <summary>The sentence being spoken, or the whole text when unsplit.</summary>
    public string DisplayText =>
        _state.Sentences.Count > 0 && _state.CurrentSentenceIndex < _state.Sentences.Count
            ? _state.Sentences[_state.CurrentSentenceIndex]
            : _state.Text;

    public int ProgressPercent => (int)Math.Round(_state.Progress * 100);

    public string ProgressText => $"{ProgressPercent}%";

    public ICommand DismissCommand { get; }

    public ICommand StopCommand { get; }

    /// <summary>Update the displayed values without touching the show/hide service.</summary>
    public void UpdateDisplay(PlaybackState state)
    {
        State = state;
        RaisePropertyChanged(nameof(StatusText));
        RaisePropertyChanged(nameof(DisplayText));
        RaisePropertyChanged(nameof(ProgressPercent));
        RaisePropertyChanged(nameof(ProgressText));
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
