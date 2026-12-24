# Music & Radio
<!-- agent-hint
covers: The MediaProvider plugins for internet radio, SomaFM, news feeds and local media files.
source: OpenVoiceOS/ovos-media-provider-pyradios:ovos_media_provider_pyradios/__init__.py, OpenVoiceOS/ovos-media-provider-somafm:ovos_media_provider_somafm/__init__.py, OpenVoiceOS/ovos-media-provider-news:ovos_media_provider_news/__init__.py, OpenVoiceOS/ovos-media-provider-local:ovos_media_provider_local/indexer.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/media_provider.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ocp-pipeline.md
-->

!!! abstract "In a nutshell"
    OVOS plays internet radio, streamed news, and local audio/video files through
    **MediaProvider plugins**, not skills. The [OCP pipeline](ocp-pipeline.md) loads each installed
    provider when it starts, and asks it about "play ..." requests. See
    [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins) for how the mechanism works.

!!! warning "Alpha channel only"
    MediaProvider plugins need `ovos-ocp-pipeline-plugin` 1.3.0a1 or later. This version and the
    providers on this page are prereleases. Upgrade the pipeline, install your providers, then
    restart `ovos-core`:

    ```bash
    pip install -U --pre "ovos-ocp-pipeline-plugin>=1.3.0a1"
    ```

    The `stable` constraints of `ovos-releases` keep the pipeline below 1.2.0, so a stable install
    cannot load a provider. It plays these sources with OCP skills. See
    [Release Channels](release-channels.md).

!!! warning "OCP media skills are deprecated"
    `ovos-skill-pyradios`, `ovos-skill-somafm`, and `ovos-skill-news` are deprecated, and
    `ovos-skill-local-media` is archived. Their replacements are the MediaProvider plugins below.
    The `skills-media` extra of `ovos-core` and the raspOVOS images install these skills.

## PyRadios

A client for the Radio Browser API, a large, community-maintained directory of internet radio
stations.

**Usage examples:**

- play tsf jazz on pyradios
- play tsf jazz radio

```bash
pip install -U --pre ovos-media-provider-pyradios
```

[:material-github: OpenVoiceOS/ovos-media-provider-pyradios](https://github.com/OpenVoiceOS/ovos-media-provider-pyradios)

## SomaFM

Listen to a variety of commercial-free internet radio stations from SomaFM.

**Usage examples:**

- play soma fm radio
- play metal detector
- play secret agent

```bash
pip install -U --pre ovos-media-provider-somafm
```

[:material-github: OpenVoiceOS/ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm)

## News

News streams from around the globe.

**Usage examples:**

- play npr news
- play news in spanish
- play the news
- play portuguese news

```bash
pip install -U --pre ovos-media-provider-news
```

Some feeds, such as EuroNews and France24, are YouTube live streams. To play them, the audio player
needs [`ovos-ocp-youtube-plugin`](ocp-plugins.md#ovos-ocp-youtube-plugin). The `extras` of
`ovos-audio` install it. Without it, the pipeline drops these results. The only French, Romanian,
and Russian feeds are of this type.

[:material-github: OpenVoiceOS/ovos-media-provider-news](https://github.com/OpenVoiceOS/ovos-media-provider-news)

## Local Media

Browse and play audio/video files from local folders. Uses `tinytag` for metadata
rather than the GPL-licensed `mutagen`.

```bash
pip install -U --pre ovos-media-provider-local
```

The provider searches `~/Music` and `~/Videos`. The `XDG_MUSIC_DIR` and `XDG_VIDEOS_DIR`
environment variables replace these folders when they are set. It does not detect USB drives. To
search a USB drive or another folder, list its path in `mycroft.conf`. Your list replaces the
default folders:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "local": {"paths": ["~/Music", "/media/usb"]}
      }
    }
  }
}
```

[:material-github: OpenVoiceOS/ovos-media-provider-local](https://github.com/OpenVoiceOS/ovos-media-provider-local)

## Provider settings

Set these keys in `mycroft.conf`, under
`intents.ovos-ocp-pipeline-plugin.media_providers.<name>`:

| Provider name | Key | Default | Meaning |
|---|---|---|---|
| `news` | `default_feed` | a built-in feed for some languages, such as `NPR` for `en-US` | The feed to prefer, by its name in [`News.json`](https://github.com/OpenVoiceOS/ovos-media-provider-news/blob/dev/ovos_media_provider_news/News.json) |
| `pyradios` | `max_results` | `10` | Maximum stations for each search |
| `somafm` | `max_results` | `10` | Maximum channels for each search |
| `local` | `max_results` | `10` | Maximum files for each search |
| `local` | `min_confidence` | `0.3` | Minimum match score of a file, from 0 to 1 |

To turn a provider off, set `"enabled": false` in its block.

!!! note "Playing your own music or a streaming service"
    A default install does not include a MediaProvider plugin. Install each provider that you want,
    as shown above. Other sources, such as Spotify, YouTube Music, and TuneIn, have
    [their own providers](ovos-media.md#mediaprovider-plugins-replace-ocp-skills). Spotify also needs
    credentials and its playback plugin from [Media Plugins](media-plugins.md). See
    [Cool Things You Can Do](showcase.md) for what else you can add.

---

**Read next:** [Skill Examples](skill-examples.md)
**Related:** [OCP Pipeline](ocp-pipeline.md) · [Media Plugins](media-plugins.md) · [Cool Things You Can Do](showcase.md)
