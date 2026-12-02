using System;
using System.Windows;
using System.Windows.Media.Animation;
using ReadAloud.Models;
using ReadAloud.Services;
using ReadAloud.ViewModels;

namespace ReadAloud.Views;

/// <summary>
/// A borderless, always-on-top pill that slides in at the top centre of the
/// primary screen while text is being read aloud.
/// </summary>
public partial class ReadingBarWindow : Window, IReadingBarView
{
    private const double HiddenOffset = -24;

    private Storyboard? _active;
    private int _animationToken;

    public ReadingBarWindow()
    {
        InitializeComponent();
    }

    void IReadingBarView.Show()
    {
        Position();

        if (!IsVisible)
        {
            Root.Opacity = 0;
            SlideTransform.Y = HiddenOffset;
            base.Show();
        }

        var token = ++_animationToken;
        _active?.Stop(this);

        var storyboard = CreateAnimation(showing: true);
        storyboard.Completed += (_, _) =>
        {
            if (token == _animationToken)
            {
                _active = null;
            }
        };
        storyboard.Begin(this, true);
        _active = storyboard;
    }

    void IReadingBarView.Hide()
    {
        if (!IsVisible)
        {
            return;
        }

        var token = ++_animationToken;
        _active?.Stop(this);

        var storyboard = CreateAnimation(showing: false);
        storyboard.Completed += (_, _) =>
        {
            if (token != _animationToken)
            {
                return;
            }

            base.Hide();
            Root.Opacity = 0;
            SlideTransform.Y = HiddenOffset;
            _active = null;
        };
        storyboard.Begin(this, true);
        _active = storyboard;
    }

    void IReadingBarView.Update(PlaybackState state)
    {
        if (DataContext is ReadingBarViewModel viewModel)
        {
            // Display-only update: calling UpdateState here would recurse back
            // into the show/hide service.
            viewModel.UpdateDisplay(state);
        }
    }

    private Storyboard CreateAnimation(bool showing)
    {
        var storyboard = new Storyboard { FillBehavior = FillBehavior.HoldEnd };
        var duration = TimeSpan.FromMilliseconds(showing ? 260 : 180);
        var easing = new QuadraticEase
        {
            EasingMode = showing ? EasingMode.EaseOut : EasingMode.EaseIn
        };

        var slide = new DoubleAnimation(
            showing ? HiddenOffset : 0,
            showing ? 0 : HiddenOffset,
            duration) { EasingFunction = easing };
        Storyboard.SetTarget(slide, Root);
        Storyboard.SetTargetProperty(slide, new PropertyPath("(UIElement.RenderTransform).(TranslateTransform.Y)"));
        storyboard.Children.Add(slide);

        var fade = new DoubleAnimation(
            showing ? 0 : 1,
            showing ? 1 : 0,
            duration) { EasingFunction = easing };
        Storyboard.SetTarget(fade, Root);
        Storyboard.SetTargetProperty(fade, new PropertyPath(nameof(UIElement.Opacity)));
        storyboard.Children.Add(fade);

        return storyboard;
    }

    private void Position()
    {
        var workArea = SystemParameters.WorkArea;
        Left = workArea.Left + (workArea.Width - Width) / 2;
        Top = workArea.Top + 12;
    }
}
