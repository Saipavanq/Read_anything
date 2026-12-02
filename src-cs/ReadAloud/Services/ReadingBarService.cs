using System;
using ReadAloud.Models;

namespace ReadAloud.Services;

/// <summary>
/// Drives the floating reading bar from playback state:
/// it appears while a read is playing (or paused), follows the current
/// sentence and progress, and disappears when the read ends.
/// </summary>
public sealed class ReadingBarService
{
    private readonly IReadingBarView _view;
    private readonly Func<AppConfig> _configProvider;

    private PlaybackStatus _lastStatus = PlaybackStatus.Stopped;
    private bool _dismissed;
    private bool _visible;

    public ReadingBarService(IReadingBarView view, Func<AppConfig> configProvider)
    {
        _view = view ?? throw new ArgumentNullException(nameof(view));
        _configProvider = configProvider ?? throw new ArgumentNullException(nameof(configProvider));
    }

    public bool IsVisible => _visible;

    public void UpdateState(PlaybackState state)
    {
        if (!_configProvider().ReadingBarEnabled)
        {
            Hide();
            _lastStatus = state.Status;
            return;
        }

        switch (state.Status)
        {
            case PlaybackStatus.Playing:
            case PlaybackStatus.Paused:
                // A dismissed bar stays out of the way for the rest of this read.
                // The next read is a new session and shows it again.
                if (_lastStatus is PlaybackStatus.Stopped or PlaybackStatus.Completed)
                {
                    _dismissed = false;
                }

                _view.Update(state);
                if (!_dismissed && !_visible)
                {
                    _view.Show();
                    _visible = true;
                }

                break;

            case PlaybackStatus.Completed:
            case PlaybackStatus.Stopped:
                Hide();
                break;
        }

        _lastStatus = state.Status;
    }

    /// <summary>Hide the bar until the next read starts.</summary>
    public void Dismiss()
    {
        _dismissed = true;
        Hide();
    }

    public void Hide()
    {
        if (!_visible)
        {
            return;
        }

        _view.Hide();
        _visible = false;
    }
}
