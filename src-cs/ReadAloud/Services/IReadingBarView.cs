using ReadAloud.Models;

namespace ReadAloud.Services;

/// <summary>
/// The floating reading bar surface. Kept as an interface so the show/hide
/// rules can be tested without a WPF window.
/// </summary>
public interface IReadingBarView
{
    void Show();

    void Hide();

    void Update(PlaybackState state);
}
