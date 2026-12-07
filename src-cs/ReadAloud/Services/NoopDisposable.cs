using System;

namespace ReadAloud.Services;

internal sealed class NoopDisposable : IDisposable
{
    public void Dispose() { }
}