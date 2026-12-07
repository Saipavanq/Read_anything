using System;
using ReadAloud.Models;

namespace ReadAloud.Services;

public sealed class OnboardingService
{
    private readonly AppConfig _config;
    private bool _completed;

    public OnboardingService(AppConfig config)
    {
        _config = config;
        _completed = config.OnboardingCompleted;
    }

    public bool ShouldShow => !_completed;

    public void Complete()
    {
        _completed = true;
        _config.OnboardingCompleted = true;
    }

    public void Dismiss()
    {
        // Flag unchanged; just hide the card.
    }
}