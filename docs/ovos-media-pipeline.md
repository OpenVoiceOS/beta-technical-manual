# ovos-media OCP Pipeline Plugin

<!-- agent-hint
covers: the OCP pipeline plugin that ovos-media uses
source: OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/legacy.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/common_play.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/ovos-media-pipeline.md
see: ocp-pipeline.md
-->

!!! abstract "In a nutshell"
    The OCP pipeline plugin is the search/match layer of the media stack: it classifies a media
    request, asks OCP skills for matches, and hands the winner to whichever playback layer is
    running. It never plays audio itself. See [ovos-media](ovos-media.md) for the daemon that does.

## OCP Pipeline Plugin

**Package:** import name `ocp_pipeline` (PyPI distribution `ovos-ocp-pipeline-plugin`)
**Entry point group:** `opm.pipeline`
**Class:** `OCPPipelineMatcher` (entry point `ovos-ocp-pipeline-plugin`). The legacy bridge is `MycroftCPSLegacyPipeline` (`ovos-ocp-pipeline-plugin-legacy`)

The OCP pipeline plugin is the NLP brain of the media stack. It integrates with `ovos-core`'s
intent pipeline, handles all media query classification, and dispatches search to OCP skills.
It does NOT handle playback.

### What It Does

```mermaid
sequenceDiagram
    participant Pipeline as OCPPipelineMatcher
    participant Skills as OCP skills
    participant Player as active player

    Note over Pipeline: Classify media type<br/>(keyword classifier)
    Pipeline->>Skills: ovos.common_play.query
    Skills-->>Pipeline: ovos.common_play.query.response
    Note over Pipeline: Sort by score,<br/>pick best result
    Pipeline->>Player: ovos.common_play.play (via the skill handler)
```

*Diagram: the pipeline classifies the media type, queries OCP skills, picks the best-scoring result, and hands it to the active player.*

1. **Classification**: determines the media type (music, podcast, radio, video, audiobook, news, etc.)
   using the `ovos-media-classifier` keyword backend (`ContextAwareClassifier`). `AhocorasickNER` extracts entities such as artist or show names.

2. **Search dispatch**: calls each installed in-process `MediaProvider` plugin, and emits
   `ovos.common_play.query` on the bus. All registered OCP skills respond with
   `ovos.common_play.query.response`, providing `MediaEntry`/`Playlist` objects scored 0–100.

3. **Result selection**: collects responses up to a timeout, sorts by score, picks the best result.


4. **Playback routing**: returns the selected result as the intent match. The OCP skill
   handler then emits `ovos.common_play.play` to the active player.

### Per-[Session](session.md) Player State

The pipeline plugin tracks one `OCPPlayerProxy` per session. This matters for [HiveMind](hivemind-agents.md), where each
satellite has its own player:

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

### OCP Skills

OCP skills inherit `OVOSCommonPlaybackSkill` and register by emitting `ovos.common_play.announce`:

```python
from ovos_workshop.skills.common_play import (OVOSCommonPlaybackSkill, MediaType,
                                               ocp_search, ocp_featured_media,
                                               MediaEntry, Playlist)

class MyMusicSkill(OVOSCommonPlaybackSkill):
    @ocp_search()
    def search_my_service(self, phrase, media_type):
        # Return MediaEntry or Playlist objects scored 0-100
        if media_type == MediaType.MUSIC:
            yield MediaEntry(
                title="My Song",
                uri="https://example.com/song.mp3",
                match_confidence=85,
                media_type=MediaType.MUSIC,
            )

    @ocp_featured_media()
    def featured_media(self):
        # Optional: return a playlist for the OCP browse UI
        return Playlist(title="My Playlist", media=[...])

```

Skills must NOT handle playback. They must NOT have intents for play/pause/stop/next.

### Bus Messages

#### Inbound (to pipeline from skills / player)

| Message | Description |
|---|---|
| `ovos.common_play.query.response` | OCP skill returning search results |
| `ovos.common_play.announce` | OCP skill announcing presence |
| `ovos.common_play.status.response` | Player and media state, in `player_state` / `media_state` |
| `ovos.common_play.track.state` | Track state update |

#### Outbound (from the pipeline)

| Message | Description |
|---|---|
| `ovos.common_play.query` | Dispatch search to all OCP skills |
| `ovos.common_play.query.<skill_id>` | Dispatch search to one named OCP skill |
| `ovos.common_play.search.start` / `.end` / `.stop` | Search lifecycle |

The playback topics (`ovos.common_play.play`, `.pause`, `.resume`, `.stop`, `.next`,
`.previous`) come from the OCP skill handlers in `ovos-workshop`, not from the pipeline.

---
**Read next:** [ovos-media](ovos-media.md)
**Related:** [OCP Pipeline](ocp-pipeline.md) · [OCP Skills](ocp-skills.md) · [ovos-media MPRIS Integration](ovos-media-mpris.md)
