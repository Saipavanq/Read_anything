using System;
using System.Collections.ObjectModel;
using System.Windows;
using ReadAloud.Services;

public class ToastService
{
    private readonly object _view;
    private readonly Func<TimeSpan, Action, IDisposable> _schedule;
    private readonly ObservableCollection<string> _visible = new();
    public ObservableCollection<string> Visible => _visible;

    public event Action<string>? ToastShown;

    public ToastService(object view, Func<TimeSpan, Action, IDisposable> schedule)
    {
        _view = view ?? throw new ArgumentNullException(nameof(view));
        _schedule = schedule;
    }

    public void Show(string message, TimeSpan? duration = null)
    {
        if (_visible.Contains(message) is false)
        {
            _visible.Add(message);
        }

        CallMethod(_view, "Show");
        CallMethod(_view, "Announce", message);
        ToastShown?.Invoke(message);

        // Always schedule dismissal; default 4 s if no duration given
        var delay = duration ?? TimeSpan.FromSeconds(4);
        var d = _schedule(delay, () =>
        {
            Hide(message);
        });
    }

    public void ShowKey(string key)
    {
        var message = UserFacingMessages.Get(key);
        Show(message);
    }

    public void DismissAll()
    {
        _visible.Clear();
        CallMethod(_view, "Hide");
    }

    private void Hide(string message)
    {
        if (_visible.Remove(message))
        {
            if (_visible.Count == 0)
            {
                CallMethod(_view, "Hide");
            }
        }
    }

    private static void CallMethod(object obj, string name, params object[] args)
    {
        if (obj is null) return;
        try
        {
            var method = obj.GetType().GetMethod(name);
            method?.Invoke(obj, args);
        }
        catch
        {
            // Method not found - silent fail for MVP
        }
    }
}