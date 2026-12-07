using System;
using System.IO;
using ReadAloud.Services;

namespace ReadAloud.Tests;

public sealed class ToastTests
{
    [Fact]
    public void Show_QueuesMessageAndRaisesAnnouncement()
    {
        var h = new Harness();
        string? announced = null;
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

    [Fact]
    public void Show_ShowsViewAndAnnouncesMessage()
    {
        var h = new Harness();

        h.Service.Show("hello");

        Assert.Equal(1, h.View.ShowCalls);
        Assert.Equal("hello", h.View.LastAnnouncement);
    }

    [Fact]
    public void Show_UsesFourSecondDefaultDuration()
    {
        var h = new Harness();

        h.Service.Show("hello");

        Assert.Equal(TimeSpan.FromSeconds(4), h.Scheduled.Delay);
    }

    [Fact]
    public void ScheduledDismiss_RemovesMessageAndHidesEmptyStack()
    {
        var h = new Harness();
        h.Service.Show("hello", TimeSpan.FromMilliseconds(10));

        h.Scheduled.Fire();

        Assert.Empty(h.Service.Visible);
        Assert.Equal(1, h.View.HideCalls);
    }

    [Fact]
    public void DismissAll_ClearsStackAndHidesView()
    {
        var h = new Harness();
        h.Service.Show("one");
        h.Service.Show("two");
        Assert.Equal(2, h.Service.Visible.Count);

        h.Service.DismissAll();

        Assert.Empty(h.Service.Visible);
        Assert.Equal(1, h.View.HideCalls);
    }

    [Fact]
    public void ToastWindow_IsTranslucentAndNeverTakesFocus()
    {
        var xaml = File.ReadAllText(ResolveRepositoryFile("src-cs/ReadAloud/Views/ToastWindow.xaml"));

        Assert.Contains("AllowsTransparency=\"True\"", xaml);
        Assert.Contains("ShowInTaskbar=\"False\"", xaml);
        Assert.Contains("ShowActivated=\"False\"", xaml);
        Assert.Contains("Focusable=\"False\"", xaml);
        Assert.Contains("AutomationProperties.LiveSetting=\"Polite\"", xaml);
    }

    private static string ResolveRepositoryFile(string relativePath)
    {
        var directory = new DirectoryInfo(AppContext.BaseDirectory);
        while (directory is not null)
        {
            var candidate = Path.Combine(directory.FullName, relativePath);
            if (File.Exists(candidate))
            {
                return candidate;
            }

            directory = directory.Parent;
        }

        throw new FileNotFoundException($"Could not locate {relativePath} from {AppContext.BaseDirectory}.");
    }

    private sealed class Harness
    {
        public Harness()
        {
            Service = new ToastService(View, schedule: (delay, action) =>
            {
                Scheduled = new ScheduledAction(delay, action);
                return Scheduled;
            });
        }

        public FakeToastView View { get; } = new();

        public ToastService Service { get; }

        public ScheduledAction Scheduled { get; private set; } = new(TimeSpan.Zero, () => { });
    }

    private sealed class ScheduledAction : IDisposable
    {
        private readonly Action _action;

        public ScheduledAction(TimeSpan delay, Action action)
        {
            Delay = delay;
            _action = action;
        }

        public TimeSpan Delay { get; }

        public void Fire() => _action();

        public void Dispose()
        {
        }
    }

    private sealed class FakeToastView
    {
        public int ShowCalls { get; private set; }

        public int HideCalls { get; private set; }

        public string? LastAnnouncement { get; private set; }

        public void Show() => ShowCalls++;

        public void Hide() => HideCalls++;

        public void Announce(string message) => LastAnnouncement = message;
    }
}
