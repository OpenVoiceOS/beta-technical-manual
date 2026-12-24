# A small local media playlist: a MediaProvider plugin

<!-- agent-hint
covers: a fixed local media playlist that a MediaProvider plugin gives to the OCP pipeline
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/media_provider.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/media_provider.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/bridge.py, OpenVoiceOS/ovos-media-provider-local:ovos_media_provider_local/__init__.py, TigreGotico/mediavocab:mediavocab/models/work.py, TigreGotico/mediavocab:mediavocab/models/signals.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ocp-pipeline.md
-->

!!! abstract "In a nutshell"
    You build a MediaProvider plugin that serves a short, fixed local playlist. The [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins) loads the plugin and calls its `search()` method.

**When you'd want this:** "play the office playlist" should hand back a short, fixed list of
local audio files. It should need no external search or streaming service.

**Prerequisite:** the
[OCP pipeline plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin), with its stages
in your `intents.pipeline`. The default configuration lists them. The `MediaProvider` base class
is in [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager). The result
types are in [`mediavocab`](https://github.com/TigreGotico/mediavocab).

!!! warning "Alpha channel only"
    MediaProvider plugins need `ovos-plugin-manager` 2.8.0a1 or later and
    `ovos-ocp-pipeline-plugin` 1.3.0a1 or later. A stable install loads no MediaProvider plugin.
    To get a pipeline that loads them, run:

    ```bash
    pip install -U --pre "ovos-ocp-pipeline-plugin>=1.3.0a1"
    ```

!!! tip "No code: play files from a folder"
    To play files from a folder by title or artist, you do not need your own plugin. Install
    [`ovos-media-provider-local`](https://github.com/OpenVoiceOS/ovos-media-provider-local):

    ```bash
    pip install -U --pre ovos-media-provider-local
    ```

    Then list the folder in `intents.ovos-ocp-pipeline-plugin.media_providers.local.paths`.
    See [Local Media](skill-examples-media.md#local-media).

`ovos_media_provider_office/__init__.py`:

```python
from mediavocab import MediaType, Release, Signals, Work
from ovos_plugin_manager.templates.media_provider import MediaProvider

PLAYLIST = [
    # title, uri, length in seconds
    ("Morning Briefing", "file:///opt/office-media/morning-briefing.mp3", 180),
    ("Lobby Loop", "file:///opt/office-media/lobby-loop.mp3", 600),
]


class OfficePlaylistProvider(MediaProvider):
    name = "office_playlist"
    SERVED_MEDIA = {MediaType.MUSIC}

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types=None, blocked_genres=None,
               region=None, session_id=None) -> list:
        query = (signals.title or "").lower()
        # a request for the whole list, or for one track by its title
        whole_list = "office playlist" in query or "lobby music" in query
        results = []
        for title, uri, seconds in PLAYLIST:
            if whole_list or title.lower() in query:
                work = Work(title=title, media_type=MediaType.MUSIC,
                            runtime=seconds)
                results.append(Release(work=work, uri=uri,
                                       match_confidence=0.9))  # 0.0 to 1.0
        return results
```

Put this `pyproject.toml` beside the `ovos_media_provider_office` folder. It registers the class:

```toml
[project]
name = "ovos-media-provider-office"
version = "0.1.0"
dependencies = ["ovos-plugin-manager>=2.8.0a1", "mediavocab>=1.3.0a3"]

[project.entry-points."opm.media.provider"]
office_playlist = "ovos_media_provider_office:OfficePlaylistProvider"
```

Install the package from its folder, then restart OVOS:

```bash
pip install -U --pre .
```

### Moving parts

- `search()` is the only method that a provider must implement. It returns a list of `mediavocab.Release` objects, or an empty list.
- `signals.title` holds the search phrase. It is `None` when the request names only a media type, such as "play some music".
- `lang` is the language of the request. This example matches English phrases only.
- `match_confidence` is a number from 0.0 to 1.0, and `Work.runtime` is in seconds. The pipeline converts both to the OCP result format.
- `SERVED_MEDIA` names the media types that the provider serves. The pipeline does not ask the provider about a different specific type. A `GENERIC` request has no specific type.
- The entry-point name, `office_playlist`, is the key of the provider in the configuration. The provider gets the settings under that key as `self.config`.
- To turn the provider off, set `intents.ovos-ocp-pipeline-plugin.media_providers.office_playlist.enabled` to `false`.

!!! tip "Published providers to read"
    [`ovos-media-provider-somafm`](https://github.com/OpenVoiceOS/ovos-media-provider-somafm) and
    [`ovos-media-provider-news`](https://github.com/OpenVoiceOS/ovos-media-provider-news) are
    complete providers. For the other providers, and the skills that they replace, see
    [MediaProvider plugins replace OCP skills](ovos-media.md#mediaprovider-plugins-replace-ocp-skills).

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [OCP Skills](ocp-skills.md) · [Converse-driven game loop](recipe-conversational-game.md) · [Common Query Framework](common-query.md)
