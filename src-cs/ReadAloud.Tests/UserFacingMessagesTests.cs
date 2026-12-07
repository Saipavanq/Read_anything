using ReadAloud.Services;

namespace ReadAloud.Tests;

public sealed class UserFacingMessagesTests
{
    [Theory]
    [InlineData("no_selection", "Select some text first, then press Ctrl+Alt+R.")]
    [InlineData("read_failed", "That read did not start. Please try again.")]
    public void Get_KnownKey_ReturnsFriendlyText(string key, string expected) =>
        Assert.Equal(expected, UserFacingMessages.Get(key));

    [Fact]
    public void Get_UnknownKey_ReturnsGenericFriendlyText() =>
        Assert.Equal("Something went wrong. Please try again.", UserFacingMessages.Get("nope"));
}
