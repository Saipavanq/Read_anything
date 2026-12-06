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

    private bool _visible;

    public ReadingBarService(IReadingBarView view, Func<AppConfig> configProvider)
    {
        _view = view ?? throw new ArgumentNullException(nameof(view));
        _configProvider = configProvider ?? throw new ArgumentNullException(nameof(configProvider));
    }

    public bool IsVisible => _visible;

    /// <summary>
    /// Show the bar as soon as a read is requested, before capture and speech
    /// synthesis have finished.
    /// </summary>
    public void ShowProcessing()
    {
        if (!_configProvider().ReadingBarEnabled)
        {
            return;
        }

        if (!_visible)
        {
            _view.Show();
            _visible = true;
        }
    }

    public void UpdateState(PlaybackState state)
    {
        if (!_configProvider().ReadingBarEnabled)
        {
            Hide();
            return;
        }

        switch (state.Status)
        {
            case PlaybackStatus.Playing:
            case PlaybackStatus.Paused:
                _view.Update(state);
                if (!_visible)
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
