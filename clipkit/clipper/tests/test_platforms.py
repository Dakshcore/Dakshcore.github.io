import pytest

from clipper import platforms


@pytest.mark.parametrize("url,platform,ident", [
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "youtube", "dQw4w9WgXcQ"),
    ("https://youtu.be/dQw4w9WgXcQ", "youtube", "dQw4w9WgXcQ"),
    ("https://www.youtube.com/channel/UCabcdefghijklmnopqrstuv", "youtube", "UCabcdefghijklmnopqrstuv"),
    ("https://www.youtube.com/@somebody", "youtube", "somebody"),
    ("https://www.youtube.com/live/dQw4w9WgXcQ", "youtube", "dQw4w9WgXcQ"),
    ("https://www.twitch.tv/somechannel", "twitch", "somechannel"),
    ("https://kick.com/somechannel", "kick", "somechannel"),
])
def test_parses(url, platform, ident):
    source = platforms.parse(url)
    assert (source.platform, source.ident) == (platform, ident)


def test_www_prefix_stripped_not_mangled():
    assert platforms._host("https://www.twitch.tv/x") == "twitch.tv"
    assert platforms._host("https://wow.example.com/x") == "wow.example.com"


def test_rejects_unknown_host():
    with pytest.raises(ValueError):
        platforms.parse("https://vimeo.com/12345")


def test_channel_url_from_config_round_trips():
    source = platforms.source_from_config("youtube", "UCabcdefghijklmnopqrstuv")
    assert platforms.parse(source.url).ident == "UCabcdefghijklmnopqrstuv"


@pytest.mark.parametrize("platform", ["twitch", "kick"])
def test_config_source_url_parses_back(platform):
    source = platforms.source_from_config(platform, "somechannel")
    parsed = platforms.parse(source.url)
    assert (parsed.platform, parsed.ident) == (platform, "somechannel")
