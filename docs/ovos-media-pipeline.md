# ovos-media OCP Pipeline Plugin

<!-- agent-hint
covers: the OCP pipeline plugin that ovos-media uses
source: OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/context_classify.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/legacy.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/media_provider.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/ocp.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/ovos-media-pipeline.md
see: ocp-pipeline.md
-->

!!! abstract "In a nutshell"
    The OCP pipeline plugin is the search/match layer of the media stack: it classifies a media
    request, asks media providers and OCP skills for matches, and hands the winner to whichever
    playback layer is running. It never plays audio itself. See [ovos-media](ovos-media.md) for the
    daemon that does.

## OCP Pipeline Plugin

**Package:** import name `ocp_pipeline` (PyPI distribution `ovos-ocp-pipeline-plugin`)
**Entry point group:** `opm.pipeline`
**Class:** `OCPPipelineMatcher` (entry point `ovos-ocp-pipeline-plugin`). The legacy bridge is `MycroftCPSLegacyPipeline` (`ovos-ocp-pipeline-plugin-legacy`)

**Source:** [OpenVoiceOS/ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin).
The OCP skill base class is in [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).

The OCP pipeline plugin is the NLP brain of the media stack. It integrates with `ovos-core`'s
[intent pipeline](pipelines-overview.md) and classifies media queries. It searches
[MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) and the installed
OCP skills. It does NOT handle playback.

!!! warning "Alpha channel only"
    The stable release of `ovos-ocp-pipeline-plugin` does not load MediaProvider plugins and does
    not use `ovos-media-classifier`. It classifies with its own keyword files and searches OCP
    skills only. It does not send `ovos.common_play.list_backends`.

### What It Does

```mermaid
sequenceDiagram
    participant Core as ovos-core
    participant Pipeline as OCPPipelineMatcher
    participant Sources as MediaProviders and OCP skills
    participant Player as player

    Core->>Pipeline: match the utterance
    Pipeline-->>Core: intent match ocp:play (query, media type)
    Core->>Pipeline: ocp:play
    Pipeline->>Sources: search() / ovos.common_play.query
    Sources-->>Pipeline: results / ovos.common_play.query.response
    Note over Pipeline: Filter the results,<br/>pick the highest score
    Pipeline->>Player: ovos.common_play.play
```

*Diagram: the pipeline matches a play request. Its `ocp:play` handler then searches the media sources and sends the best result to the player.*

1. **Classification**: determines the media type (music, podcast, radio, video, audiobook, news, etc.)
   with [`ovos-media-classifier`](https://github.com/OpenVoiceOS/ovos-media-classifier). The default
   backend matches keywords (`KeywordMediaClassifier`). The `media_classifier` config block of the
   plugin can select another backend. `AhocorasickNER` extracts entities such as artist or show names.

2. **Intent match**: returns an `ocp:play` match that carries the query and the media type. No search
   runs during the match.

3. **Search**: the `ocp:play` handler calls the installed `MediaProvider` plugins. When OCP skills
   are registered, it also emits `ovos.common_play.query`. Skills answer with
   `ovos.common_play.query.response`. A match from the high stage can name an OCP skill. Then the
   handler searches skills only and does not filter the results.

4. **Selection and playback**: the handler filters the results, takes the one with the highest score
   and emits `ovos.common_play.play`. When the session has no OCP player, it sends the audio results
   to the legacy audio service (`mycroft.audio.service.play` and `.queue`).

### Per-[Session](session.md) Player State

The pipeline plugin tracks one `OCPPlayerProxy` per session. This matters for [HiveMind](hivemind-agents.md), where each
satellite has its own player (see the [HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)):

```python
@dataclass
class OCPPlayerProxy:
    session_id: str
    available_extractors: List[str]
    ocp_available: bool
    player_state: PlayerState = PlayerState.STOPPED
    media_state: MediaState = MediaState.UNKNOWN
    media_type: MediaType = MediaType.GENERIC
    skill_id: Optional[str] = None

```

### Pipeline Configuration

The OCP matcher contributes several confidence-ranked pipeline stages: `ovos-ocp-pipeline-plugin-high`, `-medium`, `-low`, plus `ovos-ocp-pipeline-plugin-legacy` for old-style CommonPlay skills. Place them at the appropriate confidence tier in your pipeline:

```json
{
  "intents": {
    "pipeline": [
      "...",
      "ovos-ocp-pipeline-plugin-high",
      "ovos-ocp-pipeline-plugin-medium",
      "ovos-ocp-pipeline-plugin-low",
      "..."
    ]
  }
}

```

### Media Providers

!!! warning "Alpha channel only"
    The `MediaProvider` base class is only in the prereleases of `ovos-plugin-manager`. Install the
    prereleases: `pip install -U --pre ovos-plugin-manager ovos-ocp-pipeline-plugin`.

A media catalog is a **MediaProvider** plugin, not a skill. To write one:

1. Subclass `MediaProvider` from `ovos_plugin_manager.templates.media_provider`.
2. Implement `search(signals, lang="en-us", *, supported_playback_types=None, blocked_genres=None, region=None, session_id=None)`.
3. Register the class in the `opm.media.provider` entry point group.

`search()` returns a list of `mediavocab.Release` objects. It returns an empty list when the provider
cannot serve the query. The pipeline loads each installed, enabled provider and calls it inside the
`ovos-core` process.

See [MediaProvider plugins replace OCP skills](ovos-media.md#mediaprovider-plugins-replace-ocp-skills)
for the published providers. See [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins) for
how the pipeline ranks and merges their results.

Write an [OCP skill](ocp-skills.md) (`OVOSCommonPlaybackSkill`) only for a game.

### Bus Messages

#### Inbound (to pipeline from skills / player)

| Message | Description |
|---|---|
| `ovos.common_play.query.response` | OCP skill returning search results |
| `ovos.common_play.announce` | OCP skill announcing presence |
| `ovos.common_play.status.response` | Player and media state, in `player_state` / `media_state` |
| `ovos.common_play.track.state` | Track state update |
| `ovos.common_play.search` | Search request: `utterance`, optional `query`, `lang`, `number`. The pipeline answers on `ovos.common_play.search.response` with `results`, `best`, `media_type_conf` |
| `ovos.common_play.play_search` | Search for `utterance` and play the best result |
| `ovos.common_play.register_keyword` | A skill adds entity keywords: `skill_id`, `label`, `media_type`, and `samples` or `csv` |
| `ovos.common_play.deregister_keyword` | Received, but the pipeline does not remove keywords |
| `ovos.common_play.skill.search_start` / `.search_end` | An OCP skill starts and ends its search |
| `ovos.common_play.SEI.get.response` | Stream extractors of the player, in `SEI` |
| `ovos.common_play.list_backends.response` | Audio backends of the player |
| `mycroft.audio.playing_track`, `mycroft.audio.queue_end`, `mycroft.audio.service.pause` / `.resume` / `.stop` | State of the legacy audio service, when the session has no OCP player |
| `play:query.response` | A Mycroft CommonPlay skill answers the legacy stage |

#### Outbound (from the pipeline)

| Message | Description |
|---|---|
| `ovos.common_play.query` | Dispatch search to all OCP skills |
| `ovos.common_play.query.<skill_id>` | Dispatch search to one named OCP skill |
| `ovos.common_play.search.start` / `.end` / `.stop` | Search lifecycle |
| `ovos.common_play.status`, `.SEI.get`, `.list_backends` | Ask the player for its state, stream extractors and audio backends |
| `ovos.common_play.reset` | Sent after a search, before playback |
| `ovos.common_play.play` | Play the selected result |
| `ovos.common_play.search.populate` | The full result list |
| `ovos.common_play.pause`, `.resume`, `.stop`, `.next`, `.previous` | Playback control intents |
| `ovos.common_play.home` | The "open" intent |
| `ovos.common_play.<skill_id>.save`, `.load` | Game save and load intents |
| `mycroft.audio.service.*` | Playback and control when the session has no OCP player |
| `play:query`, `play:start` | The legacy stage searches and starts Mycroft CommonPlay skills |

The pipeline emits the playback topics (`ovos.common_play.play`, `.pause`, `.resume`, `.stop`,
`.next`, `.previous`) from its own intent handlers. When the session has no OCP player, it emits the
`mycroft.audio.service.*` topics of the legacy audio service instead.

---
**Read next:** [ovos-media](ovos-media.md)
**Related:** [OCP Pipeline](ocp-pipeline.md) · [OCP Skills](ocp-skills.md) · [ovos-media MPRIS Integration](ovos-media-mpris.md)
