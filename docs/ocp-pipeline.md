# OCP Pipeline

<!-- agent-hint
covers: the OCP pipeline plugin, with its matcher tiers, media classification, provider and skill search, result filters and configuration
source: OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/context_classify.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:pyproject.toml, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/ocp.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-media-classifier:ovos_media_classifier/content_filter.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/media_provider.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovos-media.md
-->

!!! info "Maturity — Stable ⬤⬤⬤⬤◯"
    Established and production-ready, actively maintained. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    When you say "play some jazz" or "next song", the assistant first has to realize you are talking about *media* and not, say, the weather. This is the part that does that: it spots that an utterance is a playback request, figures out what kind of media you want, asks the installed media providers to search for it, and hands the best result off to be played. Think of it as the dispatcher that turns "play X" into actual playback. See the [Intent Pipeline](pipelines-overview.md) overview or the [Glossary](glossary.md) for related terms.

--8<-- "snippets/what-ocp-means.md"

Shipped in the default pipeline.

The sections below are for people deploying or customizing OVOS.

??? info "📐 Formal specification"
    The media player this pipeline drives is specified by **[OVOS-OCP-1 — OVOS Common Playback](https://github.com/OpenVoiceOS/architecture/blob/dev/ocp-1.md)**: the per-session *Virtual Media Player* and its `ovos.common_play.*` control surface. The matching/classification side is a **pipeline plugin** under **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)** (OCP-1 explicitly leaves the NLU to PIPELINE-1). Media stop is one subscriber to the **[OVOS-STOP-1](https://github.com/OpenVoiceOS/architecture/blob/dev/stop-1.md)** cascade. See the [spec index](architecture-specs.md).

The **OCP (OVOS Common Play)** Pipeline Plugin handles media playback commands:
"play some jazz", "pause", "next song". It recognizes that an utterance is about
media and works out what kind of media is wanted. It asks the installed
[MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) to
search for it, filters the results, and hands the best one to the active player.
That player is `ovos-audio`'s legacy OCP backend by default, or the [`ovos-media`](ovos-media.md) daemon if enabled.

Providers are catalogs: they return search results and do not play anything.
OCP does the selection and the playback.

---

## Quick start

!!! warning "Alpha channel only"
    These parts of the page need the prerelease of the plugin:

    - the MediaProvider search
    - the `ovos-media-classifier` package and the classification rules that use it
    - the content filter
    - the player state checks for "pause" and "resume"
    - the medium tier claim on a system that serves exactly one media type
    - the audio backend check in the stream extractor filter

    A stable install searches OCP media skills only. The `--pre` flag installs the prerelease.

    The default pipeline of a stable `ovos-config` does not have `ovos-padatious-pipeline-plugin-medium`.

```bash
pip install --pre "ovos-ocp-pipeline-plugin[providers]"
```

The `providers` extra installs a set of published MediaProvider plugins. Some of them
need credentials or a server. To install only some providers, leave out the extra
and name each one:

```bash
pip install --pre ovos-ocp-pipeline-plugin ovos-media-provider-somafm ovos-media-provider-local
```

The plugin exposes confidence-tiered matchers (`ovos-ocp-pipeline-plugin-high`,
`ovos-ocp-pipeline-plugin-medium`, `ovos-ocp-pipeline-plugin-low`) plus a legacy
matcher (`ovos-ocp-pipeline-plugin-legacy`).

A pipeline list in your `mycroft.conf` replaces the default list, so keep every
stage that you need. This example is the default list with the low OCP tier added:

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-ocp-pipeline-plugin-high",
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-m2v-pipeline-high",
      "ovos-ocp-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-stop-pipeline-plugin-medium",
      "ovos-padatious-pipeline-plugin-medium",
      "ovos-adapt-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-ocp-pipeline-plugin-low",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}
```

The older short names `ocp_high` / `ocp_medium` / `ocp_low` / `ocp_legacy` still work
as **deprecated aliases** (ovos-core rewrites them to the canonical IDs above), but
configs should use the canonical names.

Then ask to play something. With no provider and no registered media skill, the
high tier does not match.

---

## Pipeline matchers

The matcher class is `OCPPipelineMatcher`, registered under the single OPM entry point
`ovos-ocp-pipeline-plugin`. Because it is a `ConfidenceMatcherPipeline`, OVOS derives three
tier matchers from it at runtime via `match_high` / `match_medium` / `match_low`. You reference
them in the pipeline by the IDs below (the short `ocp_*` aliases are deprecated):

| Pipeline ID  | Legacy alias | Tier   | When to use |
|--------------|--------------|--------|-------------|
| `ovos-ocp-pipeline-plugin-high`   | `ocp_high`   | high   | Explicit OCP intents ("play.intent", "pause", "next") — primary media commands. |
| `ovos-ocp-pipeline-plugin-medium` | `ocp_medium` | medium | Utterance classified as a media query by keyword matching. |
| `ovos-ocp-pipeline-plugin-low`    | `ocp_low`    | low    | Broad keyword hits — only on devices used mainly for media playback. |

A separate class, `MycroftCPSLegacyPipeline`, is registered as its own entry point
`ovos-ocp-pipeline-plugin-legacy` (alias `ocp_legacy`). It
bridges to deprecated Mycroft CommonPlaySkill (CPS) skills and is off by default.
It is only useful if you still run legacy CPS skills.

> `ocp_low` keys off skill-registered media keywords, so it can fire on phrases
> that merely contain a known artist or show name even when no playback was
> intended. Place it near the end of the pipeline, before
> `ovos-fallback-pipeline-plugin-low`, and only on media-focused devices.

---

!!! note "Playback vs. control, and why ordering matters"
    OCP-1 §2 splits media commands into two classes the player must distinguish: **playback requests** ("play X", "open X") that acquire new media, and **control requests** ("pause", "resume", "next", "previous", "stop", seek) that act on whatever is *already* playing. This includes media OVOS did not start, when the MPRIS bridge (OCP-1 §6) is enabled. There is exactly **one Virtual Media Player per session** (OCP-1 §2, §5). A request names *the player*, not a backend, and the player routes.

    This is why a high-tier OCP stage belongs early in `session.pipeline`. As a selective pipeline plugin, it claims a control utterance only when the player of that session can act on it. It claims "pause" while media plays and "resume" while media is paused. It claims "next", "previous" or "stop" while media plays or is paused. First-match-wins (PIPELINE-1 §6.2) lets it intercept those bare words before a general intent engine does. This is exactly the conservative, state-aware claiming pattern the spec describes.

    Seek on the wire (`ovos.common_play.seek`) carries a relative `seconds` delta. The player, not the pipeline matcher, converts it to milliseconds and adds it to its own live playback position, so the result never depends on stale matcher-side state (a separate GUI-only `seekValue` field carries an absolute position). The `ovos.common_play.*` bus surface in the spec is the formal counterpart of the `ovos.common_play.query` / `…status` / `…track.state` topics used below.

```mermaid
flowchart TD
    U[Utterance] --> Q{"High tier intent?"}
    Q -- "play something" --> NEW["Search providers and skills"]
    Q -- "open media player" --> HOME["ovos.common_play.home"]
    Q -- "pause" --> P{"Media playing?"}
    Q -- "resume" --> R{"Media paused?"}
    Q -- "next / previous / stop" --> A{"Playing or paused?"}
    Q -- "no match" --> PASS["Next pipeline stage"]
    P -- yes --> ACT["Claim the control request"]
    R -- yes --> ACT
    A -- yes --> ACT
    P -- no --> PASS
    R -- no --> PASS
    A -- no --> PASS
```

*Diagram: in the high tier, a play request starts a search and an open request sends `ovos.common_play.home`. The legacy OCP audio plugin shows its home screen for that message, and the `ovos-media` daemon ignores it. The tier claims a control word only when the player can act on it. Otherwise the utterance goes to the next pipeline stage.*

## How a media intent is recognized

OCP combines several signals:

* **Explicit intents** (high tier): localized `.intent` files for play, open,
  pause, resume, stop, next, previous, save game and load game. There is no
  shuffle or seek intent. While a game plays, next, previous and open are off.
  Save game and load game work only while a game plays. A match needs a
  confidence of 0.7 or more.
* **Keyword matching** (medium and low tiers): `classify_media()` delegates
  to a `ContextAwareClassifier` backed by the `ovos-media-classifier` package
  (a hard dependency), which feeds player status and registered NER entities
  into the classification. The classifier backend is pluggable. The default
  is a keyword/vocab matcher. The `media_classifier_plugin` key selects another
  `opm.media.classifier` plugin. `is_ocp_query()` treats any non-GENERIC media
  type as a playback query.
* **Skill-registered keywords**: skills announce entities (artist names, show
  titles) over `ovos.common_play.register_keyword`. These feed the
  `AhocorasickNER` entity matcher and bias media-type classification.

On some systems, the installed skills and providers serve exactly one media type,
and it is not `GENERIC`. The pipeline then does not classify. It gives that type,
with confidence 1.0, to every utterance. The medium tier then claims every utterance
that reaches it, except blocked requests and some "put" commands for volume or
track. On such a system, remove `ovos-ocp-pipeline-plugin-medium` from the
pipeline, or put it after your other intent stages.

### MediaProvider plugins

!!! warning "Alpha channel only"
    MediaProvider plugins need the prerelease of `ovos-ocp-pipeline-plugin` and of `ovos-plugin-manager`. The stable releases do not load them. `pip install --pre ovos-ocp-pipeline-plugin` installs both.

In-process `MediaProvider` plugins (entry-point group `opm.media.provider`) run
alongside the legacy bus `@ocp_search` window rather than replacing it —
results from both are merged. Each window has its own timeout; the provider window uses `max_timeout` (default 15 s). A provider entry is
dropped when a legacy result already has the same URI. Playlists are never
dropped this way. For a request with a specific media type, a provider
that declares no media types has its confidence capped at 50 (49 when a skill, or a provider that
declares the type, scored 50 or more). A provider that declares types is not asked about other types.
The pipeline keeps at most 50 results from each provider search. With no `MediaProvider` plugins installed, only the legacy bus flow runs. Settings live under
`intents.ovos-ocp-pipeline-plugin.media_providers` in `mycroft.conf`. Set
`media_providers.enabled: false` to turn the mechanism off entirely.

Each provider reads its own block, `media_providers.<provider name>`. Set `"enabled": false` in
that block to turn off one provider. If `intents.ovos-ocp-pipeline-plugin` has no `media_providers`
key, the pipeline reads the top-level `media_providers` block. The global switch
`media_providers.enabled` works only in the pipeline block.

Supported media types include `music`, `podcast`, `movie`, `radio`, `audiobook`,
`news`, and many more from `ovos_utils.ocp.MediaType`.

---

## Search and result filtering

After classifying, OCP searches the MediaProvider plugins. If a media skill is
registered, it also emits `ovos.common_play.query` and gathers the
`ovos.common_play.query.response` replies. It then filters all results in
`filter_results()`:

* **Confidence**: drops results whose `match_confidence` is below `min_score`.
* **Media-type consistency**: when a non-GENERIC type was classified, results of
  other types are removed (config key `filter_media`, default `true`). Playlists
  stay.
* **Stream-extractor availability**: results needing a Stream Extractor plugin
  (SEI) that is not installed are removed (config key `filter_SEI`, default `true`). Available extractors come
  from the `opm.ocp.extractor` plugin group, queried via
  `ovos.common_play.SEI.get`. An audio result also stays when an audio backend of
  the player accepts its URI scheme.
* **Playback mode**: a request that says "audio only" or "video only" keeps only
  those results. The [`playback_mode`](#configuration) key also filters by
  playback type. With an OCP player, playlists stay in both cases. Without an
  OCP player, only audio results remain.

A "play" request in the high tier can name a registered media skill. The pipeline
then asks that skill first, does not search the MediaProvider plugins, and does
not apply these filters. If the named skill gives no result, the pipeline asks
all skills.

OCP tracks player state per `Session` over the bus. It sends
`ovos.common_play.status`, and reads the `ovos.common_play.status.response` reply
and `ovos.common_play.track.state`. Context-dependent commands then behave
correctly. For example, OCP does not claim "next song" while the player is stopped.

### Content filter

The pipeline blocks adult media by default. The medium and low tiers do not claim
a blocked request. The pipeline sends the blocked genres with each MediaProvider
search. The high tier ("play ...") does not check the request, and the filter
does not check the results of media skills.

| Read by | Keys | Place in `mycroft.conf` |
|---------|------|-------------------------|
| Medium and low tiers | `allow_adult_content`, `media_content_filter.enabled`, `.blocked_genres`, `.blocked_media_types` | `intents.ovos-ocp-pipeline-plugin`, or its `media_classifier` block if you have one |
| MediaProvider searches | `allow_adult_content`, `media_content_filter.blocked_genres` | top level |

To allow adult media, set `"allow_adult_content": true` in both places.

### Bus requests

| Topic | Data | Result |
|-------|------|--------|
| `ovos.common_play.search` | `utterance`; optional `query`, `lang`, `number` (a string) | Searches without playback. The response has `results`, `best` and `media_type_conf`. |
| `ovos.common_play.play_search` | `utterance` | Searches and plays the best result. |

---

## Configuration

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "legacy": false,
      "min_score": 40,
      "filter_media": true,
      "filter_SEI": true,
      "playback_mode": 0,
      "search_fallback": true
    }
  }
}
```

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `legacy` | bool | `false` | Use the classic (Mycroft) audio service API instead of OCP. Not recommended. |
| `min_score` | int | `40` | Minimum `match_confidence` to keep a result from a skill or a provider (0–100). The shipped `mycroft.conf` sets `40`. The code uses `50` if the key is absent. |
| `filter_media` | bool | `true` | Drop results whose media type differs from the classified one. |
| `filter_SEI` | bool | `true` | Drop results needing an unavailable Stream Extractor plugin. |
| `playback_mode` | int | `0` | `0` = auto. `10` (`PlaybackMode.AUDIO_ONLY`) keeps only audio results. `20` (`PlaybackMode.VIDEO_ONLY`) keeps only video results. With an OCP player, both values also keep playlists. Without an OCP player, every value keeps only audio results. |
| `search_fallback` | bool | `true` | Ask the skills again with the `GENERIC` type when the typed search gives no result. |
| `max_timeout` | int | `15` | Longest search time in seconds, for the providers and for the skills. A `GENERIC` skill search gets 3 s more. |
| `min_timeout` | int | `5` | After this many seconds, the next skill reply that has results ends the skill search. |
| `allow_extensions` | bool | `true` | Let a skill that still searches increase `min_timeout`. |
| `early_stop_thresh` | int | `85` | A skill result with this confidence or more ends the skill search early. |
| `early_stop_grace_period` | float | `0.5` | Seconds to wait for other skills before the early stop. |
| `media_classifier_plugin` | str | unset | Name of an `opm.media.classifier` plugin to use instead of the keyword classifier. |
| `legacy_cps` | bool | `true` | Read only from `intents.ovos-ocp-pipeline-plugin-legacy`, not from this block. Set `false` there to disable the legacy Mycroft CommonPlay stage. |

To add keywords to the entity matcher, send `ovos.common_play.register_keyword`
with `skill_id`, `label`, `media_type`, and `samples` (a list) or `csv` (a file
path). The CSV file has one header line, then one `label,value` pair on each line.
`ovos.common_play.deregister_keyword` does not remove a keyword
([ovos-ocp-pipeline-plugin#200](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin/issues/200)).

The config block is read from `intents.ovos-ocp-pipeline-plugin`, the plugin's entry-point ID.

!!! warning "Key your config by the plugin ID, not `OCP`"
    The plugin-ID key wins: the plugin resolves its config as
    `intents["ovos-ocp-pipeline-plugin"] or intents["OCP"]`, so anything you set under
    `intents.OCP` is **shadowed** the moment the plugin-ID key exists — and the bundled
    `mycroft.conf` always ships that key (including `min_score: 40`), so in practice
    `intents.OCP` entries change nothing on a stock install. `intents.OCP` survives only
    as a back-compat fallback for configs that define nothing under the plugin ID. Put
    yours under the plugin ID:

    ```json
    {"intents": {"ovos-ocp-pipeline-plugin": {"min_score": 40}}}
    ```

!!! warning "Alpha channel only"
    The `intents.OCP` fallback and the `media_classifier_plugin` key need the prerelease of the plugin. The shipped `intents.ovos-ocp-pipeline-plugin` block needs the prerelease of `ovos-config`. A stable install ships the block as `intents.OCP` and does not read it, so its `min_score` is `50`. The `playback_mode` values `10` and `20` also need the prerelease of the plugin. The stable release applies them in reverse, so keep `0` there.


---

## Gotcha: legacy vs. OCP playback

`ocp_legacy` and `legacy: true` are two different things. `ocp_legacy` is a
pipeline matcher that routes to deprecated Mycroft CPS skills. `legacy: true` forces
OCP to drive playback through the classic audio service API instead of OCP itself.
Use `ocp_legacy` only for Mycroft CPS skills. With `legacy: true`, the result
filter keeps only audio results. The pipeline also uses the classic audio service
when no OCP player answers `ovos.common_play.SEI.get`.

---

*Source code: [OpenVoiceOS/ovos-ocp-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin),
[ovos-media-classifier](https://github.com/OpenVoiceOS/ovos-media-classifier),
[ovos-media](https://github.com/OpenVoiceOS/ovos-media),
[ovos-audio](https://github.com/OpenVoiceOS/ovos-audio),
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client).*

---
**Read next:** [Common Query Pipeline](cq-pipeline.md)
**Related:** [MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) · [OCP to ovos-media](migration-ocp-to-media.md) · [Media Skills (OCP)](ocp-skills.md) · [ovos-media OCP Pipeline Plugin](ovos-media-pipeline.md) · [OCP Audio Plugin](ocp-audio-plugin.md) · [Stop Pipeline](stop-pipeline.md)
