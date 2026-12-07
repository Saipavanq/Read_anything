using System;
using System.Collections.Generic;

namespace ReadAloud.Services;

public static class UserFacingMessages
{
    private const string Generic = "Something went wrong. Please try again.";

    private static readonly IReadOnlyDictionary<string, string> Messages =
        new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["no_selection"] = "Select some text first, then press Ctrl+Alt+R.",
            ["empty_text"] = "There's no text to read yet. Select some text first.",
            ["capture_failed"] = "We couldn't capture the selected text. Please try again.",
            ["engine_unavailable"] = "That voice isn't available right now. Please try another one.",
            ["network_voice_failed"] = "The online voice couldn't be reached. Please try again or use an offline voice.",
            ["llm_unavailable"] = "That reading mode isn't available right now. Please try again.",
            ["mic_unavailable"] = "The microphone isn't available. Please check it and try again.",
            ["read_failed"] = "That read did not start. Please try again.",
        };

    public static string Get(string key)
        => key is not null && Messages.TryGetValue(key, out var message) ? message : Generic;
}
