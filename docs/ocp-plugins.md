# OCP Plugins Reference

<!-- agent-hint
covers: the OCP stream extractor plugins and the media classifier
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/ocp.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/ocp.py, OpenVoiceOS/ovos-ocp-files-plugin:ovos_ocp_files_plugin/plugin.py, OpenVoiceOS/ovos-ocp-news-plugin:ovos_ocp_news_plugin/extractors.py, OpenVoiceOS/ovos-ocp-bandcamp-plugin:ovos_ocp_bandcamp_plugin/__init__.py, OpenVoiceOS/ovos-ocp-rss-plugin:ovos_ocp_rss_plugin/__init__.py, OpenVoiceOS/ovos-ocp-youtube-plugin:ovos_ocp_youtube_plugin/__init__.py, OpenVoiceOS/ovos-ocp-m3u-plugin:ovos_ocp_m3u_plugin/__init__.py, OpenVoiceOS/ovos-media-classifier:README.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ocp-plugin-development.md
-->

!!! abstract "In a nutshell"
    OCP (the OpenVoiceOS Common Play system) is the part of OVOS that plays media: music, podcasts, news, radio and the like. Each stream extractor below teaches it to handle one kind of source, such as YouTube links, Bandcamp pages, RSS feeds, or local files. When OCP plays a link, the right extractor finds the actual stream behind it. See the [Glossary](glossary.md) for unfamiliar terms.

Except [ovos-media-classifier](#ovos-media-classifier), the plugins here are stream extractors: plugins
that turn a URI into a playable stream.
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) loads them. A stream
extractor does not search for a title.
[MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) do that.

Two playback systems run the extractors: the legacy [OCP Audio Plugin](ocp-audio-plugin.md), which is
the default, and [ovos-media](ovos-media.md). `ovos-audio` also runs the extractors
on the tracks of an audio-service play request. See [Media Playback Plugins](media-plugins.md) for the
playback backends.

!!! warning "Alpha channel only"
    [ovos-media](ovos-media.md) is the planned replacement for the legacy audio service. It is a
    proof of concept.

    `ovos-media`, `ovos-media-classifier` and the MediaProvider search of the OCP pipeline exist only
    as prereleases. A stable install plays media with the OCP Audio Plugin and searches with OCP
    skills.

--8<-- "snippets/what-ocp-means.md"

`ovos-audio[extras]` and `ovos-media[extras]` each install the YouTube, RSS, m3u, news and files
extractors. Install the Bandcamp extractor separately:

```bash
pip install -U --pre "ovos-audio[extras]"    # or "ovos-media[extras]"
pip install -U --pre ovos-ocp-bandcamp-plugin
```

The stable releases of the Bandcamp and m3u extractors require `ovos-plugin-manager<1.0.0`. The
playback services need a later version.

Writing a plugin instead of choosing one? See [Writing an OCP Stream Extractor Plugin](ocp-plugin-development.md), which covers the `OCPStreamExtractor` base class, its abstract methods, entry point registration, and testing.

---

| Plugin | Description | License | Maturity |
|--------|-------------|---------|----------|
| [ovos-ocp-files-plugin](#ovos-ocp-files-plugin) | Lets OCP play local files (`file://` URIs) and reads their audio tags/metadata so the player can show a title and artist | MIT | not rated |
| [ovos-ocp-news-plugin](#ovos-ocp-news-plugin) | Extracts the real stream for a known set of spoken-news provider URLs at playback time | Apache-2.0 | not rated |
| [ovos-ocp-bandcamp-plugin](#ovos-ocp-bandcamp-plugin) | Scrapes Bandcamp pages via [`py-bandcamp`](https://github.com/LeMetadatarr/py_bandcamp) to extract the real audio stream | Apache-2.0 | not rated |
| [ovos-ocp-rss-plugin](#ovos-ocp-rss-plugin) | Parses an RSS/podcast feed and returns the audio enclosure of its first (normally newest) entry | Apache-2.0 | not rated |
| [ovos-ocp-youtube-plugin](#ovos-ocp-youtube-plugin) | Resolves YouTube/YouTube Music URLs with `yt-dlp`. A URI prefix selects the Invidious or pytube backend | Apache-2.0 | not rated |
| [ovos-ocp-m3u-plugin](#ovos-ocp-m3u-plugin) | Downloads a `.m3u` playlist and returns the first stream URL in it | Apache-2.0 | not rated |
| [ovos-media-classifier](#ovos-media-classifier) | Pluggable media-intent classifier that routes a request to the right `MediaProvider`s. The prereleases of [ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) depend on it | Apache-2.0 | not rated |

--8<-- "snippets/maturity-disclaimer.md"

!!! note "Maturity not rated for this family"
    The manual does not rate these plugins individually (see the OCP comparison
    table in [Choosing Plugins](choosing-plugins.md#ocp-stream-extractors)). "not rated" means
    unrated, not immature.

## ovos-ocp-files-plugin

- **GitHub**: [ovos-ocp-files-plugin](https://github.com/OpenVoiceOS/ovos-ocp-files-plugin)


- **Description**: A stream extractor, registering the SEI `file`, that lets OCP play local files
  (`file//<path>` results, `file://` URIs, or plain paths on disk). A stream extractor id (SEI) is
  the prefix before `//` that routes a URI to one extractor. The plugin reads the embedded audio
  tags (title, artist, album) so the player can display them. It bundles a fork of the
  `audio-metadata` tag-reading library.

---

## ovos-ocp-news-plugin

- **GitHub**: [ovos-ocp-news-plugin](https://github.com/OpenVoiceOS/ovos-ocp-news-plugin)


- **Description**: A stream extractor for spoken-news providers. It registers the SEI `news`,
  so any result URI of the form `news//<url>` is routed to it. It also recognizes a hardcoded
  table of known news-provider URLs directly
  ([`URL_MAPPINGS`](https://github.com/OpenVoiceOS/ovos-ocp-news-plugin/blob/dev/ovos_ocp_news_plugin/extractors.py)),
  so a result can hold a raw provider URL without the `news//` prefix. At playback time it looks
  the URL up in that table and calls the matching extractor function to resolve the real,
  playable stream.

!!! warning "Alpha channel only"
    From version 0.1.4a1, `ovos-ocp-news-plugin` reads the TSF (Portugal) bulletin from TSF's
    listing page, because TSF hosts bulletins on a CDN with unpredictable filenames. It also resolves
    Rai's relinker URL for the GR1 (Italy) source with a browser-like User-Agent, because the
    relinker rejects requests without one. The stable release builds a predictable TSF URL from the
    date and hour, and returns the relinker URL unresolved.

---

## ovos-ocp-bandcamp-plugin

- **GitHub**: [ovos-ocp-bandcamp-plugin](https://github.com/OpenVoiceOS/ovos-ocp-bandcamp-plugin)


- **Description**: A stream extractor for [Bandcamp](https://bandcamp.com) pages, registering
  the SEI `bandcamp`. It recognizes both `bandcamp//<url>` results and any bare URL containing
  `bandcamp.`, then delegates the actual page scraping to the
  [`py-bandcamp`](https://github.com/LeMetadatarr/py_bandcamp) library (`get_stream_data`) to pull
  out the real audio stream URL and track metadata.

!!! warning "Alpha channel only"
    From version 0.0.5a1, `ovos-ocp-bandcamp-plugin` strips the `bandcamp//` prefix before it gives
    the URL to `py-bandcamp`. The stable release does not strip it.

---

## ovos-ocp-rss-plugin

- **GitHub**: [ovos-ocp-rss-plugin](https://github.com/OpenVoiceOS/ovos-ocp-rss-plugin)


- **Description**: A stream extractor for RSS/podcast feeds, registering the SEI `rss`. Give the
  feed as `rss//<feed-url>`: the plugin does not claim a bare feed URL. It parses the feed with
  `feedparser` and takes the first entry (in most podcast feeds, the newest). It returns the first
  link of that entry whose MIME type contains `audio`, along with the entry's title and publish
  timestamp. The `duration` field of the result holds the `length` attribute of the enclosure (the
  file size in bytes), not a playing time. The plugin does not read later entries: if the first
  entry has no audio link, the URI stays unresolved.

---

## ovos-ocp-youtube-plugin

- **GitHub**: [ovos-ocp-youtube-plugin](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin)


- **Description**: A stream extractor for YouTube and YouTube Music links. It routes each URI to
  one of several backends. The prefix of the URI selects the backend:

    - `youtube//<url>` or a plain YouTube URL: `yt-dlp` (the default).
    - `ydl//<url>`: `yt-dlp`, for any URL.
    - `invidious//<url>`: an Invidious instance.
    - `pytube//<url>`: pytube.
    - `youtube.channel.live//<channel-url>`: the live stream of a channel.

The `youtube_backend`, `youtube_live_backend`, `ydl_backend` and `invidious_host` settings have no
effect from `mycroft.conf`, because `ovos-plugin-manager` creates each extractor with no settings
([ovos-ocp-youtube-plugin#40](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/40)).
The webview backend therefore cannot be selected.

A `youtube.channel.live//` URI resolves only when the channel URL ends with `/live`. Any other
channel URL fails with a `TypeError`
([ovos-ocp-youtube-plugin#41](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/41)).

`yt-dlp` needs `yt-dlp-ejs` and a JavaScript runtime to list a stream with sound and picture for
most YouTube videos, and the plugin does not install them
([ovos-ocp-youtube-plugin#39](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/39)).
Without them, the stable release of the plugin cannot resolve these videos, for an audio request or
a video request. Live streams are not affected.

!!! warning "Alpha channel only"
    From version 0.0.11a1, `ovos-ocp-youtube-plugin` plays the sound of these videos. A video request
    then plays sound only.

An audio request fails with an `IndexError` when the site lists no sound-only stream
([ovos-ocp-youtube-plugin#42](https://github.com/OpenVoiceOS/ovos-ocp-youtube-plugin/issues/42)).

The package requires `tutubo>=2.0.2,<3.0.0`, because the `pytube//` backend uses `tutubo.pytube`.

---

## ovos-ocp-m3u-plugin

- **GitHub**: [ovos-ocp-m3u-plugin](https://github.com/OpenVoiceOS/ovos-ocp-m3u-plugin)


- **Description**: A stream extractor for `.m3u` playlist URLs, registering the SEIs `m3u` and
  `pls`. It claims any plain URL that contains `.m3u` or `pls`, so it claims an `.m3u8` URL too.
  It downloads the file and returns the first line that starts with `http`. If no line starts with
  `http`, it returns the URL unchanged.

A standard `.pls` file writes each stream as `File1=http://...`, so the plugin does not resolve a
`.pls` playlist. The plugin also does not remove the `m3u//` or `pls//` prefix before the download,
so a URI with one of these prefixes does not resolve. Give the plain playlist URL.

---

## ovos-media-classifier

- **GitHub**: [ovos-media-classifier](https://github.com/OpenVoiceOS/ovos-media-classifier)


- **Description**: ⚠️ **Experimental.** The [`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) alpha installs it as a dependency.
  A self-describing, pluggable media-intent classifier: given a spoken request, it decides
  whether it is a media request at all and, if so, classifies it along several axes at once
  (media type, playback modality, structure, explicitness, tags, qualifiers) so OCP can route
  it to the right `MediaProvider`s and apply content policy. It is a router, not a
  resolver. It does not turn a title into a playable stream.
  [MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) search for the
  title, and the stream extractors above turn a URI into a playable stream.

---
**Read next:** [Media Playback Plugins](media-plugins.md)
**Related:** [OCP Audio Plugin](ocp-audio-plugin.md) · [OCP Pipeline](ocp-pipeline.md) · [Media Skills (OCP)](ocp-skills.md)

