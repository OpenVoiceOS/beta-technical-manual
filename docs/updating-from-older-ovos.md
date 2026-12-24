# Updating From Older OVOS

<!-- agent-hint
covers: how OVOS versions break and the main migrations
source: OpenVoiceOS/ovos-core:CHANGELOG.md, OpenVoiceOS/ovos-workshop:CHANGELOG.md, OpenVoiceOS/ovos-config:CHANGELOG.md, OpenVoiceOS/ovos-plugin-manager:CHANGELOG.md, OpenVoiceOS/ovos-media:CHANGELOG.md, OpenVoiceOS/ovos-audio:CHANGELOG.md, OpenVoiceOS/ovos-bus-client:CHANGELOG.md, OpenVoiceOS/ovos-utils:CHANGELOG.md, OpenVoiceOS/ovos-dinkum-listener:CHANGELOG.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-skills.md
-->

## In a nutshell

Use this guide when you already run OVOS and must move to a later version. It is not for people new to OVOS
(see [Coming From Mycroft](coming-from-mycroft.md)) and it is not for
porting Mycroft skill code (see [Migrating From Mycroft](migrating-from-mycroft.md)).
It is for a deployer or developer who has an OVOS stack from some past date
and wants to know exactly what changed since that date.

Use it like this:

1. Find your role in the table below: skill maintainer, plugin maintainer,
   device or fleet operator, or remote bus client
   ([HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) and similar),
   and open that audience page.
2. On that page, read every entry that is dated after your version. The
   entries are not all in date order, so check the date in each heading or
   lifecycle table. Not sure what you run? See
   [Checking what you have installed](release-channels.md#checking-what-you-have-installed).
3. For the largest breaks, open the linked migration page in the
   [Big-ticket migrations](#big-ticket-migrations) table below. Each migration
   page is a standalone deep dive with symbol, config or bus-message tables.
   Most also give code or config before-and-after and the full compat
   lifecycle.
4. Most entries name the symbol, config key or bus message that changed,
   the fix, and the commit that made the change. Use the commit sha to
   confirm the change against the source repository.
5. Most entries also give the compat lifecycle: when the old behavior was
   active, when it was deprecated but still worked, and when it was
   dropped. If a lifecycle table says "unverified" for a phase, the commit
   history does not show that phase. Confirm it in the source repository
   before you rely on it.

| Audience page | Covers | Start here for |
|---|---|---|
| [Updating Skills](updating-skills.md) | `OVOSSkill`/`ovos-workshop` API breaks, settings storage, locale resources | The [ovos-workshop 7.0.0 train](migration-workshop-7.md) |
| [Updating Plugins](updating-plugins.md) | STT/TTS/wake word/audio-backend/media/GUI-adapter/PHAL/solver plugin contract breaks | The [wake-word signature split](migration-opm-2.md) |
| [Updating Deployers](updating-deployers.md) | `mycroft.conf`/`ovos.conf` key renames, removed blocks, changed defaults | The [ovos-config 2.0.0](migration-config-2-0.md) and [OCP→media](migration-ocp-to-media.md) breaks |
| [Updating Remote Clients](updating-remote-clients.md) | Bus package/wire changes for HiveMind satellites and other remote bus consumers | The [bus-client dual-emit bridge](migration-bus-dual-emit.md) |

!!! tip "Published changes only"
    This guide covers published changes only. Open pull requests are not released, so do not build against them.
    A version that ends in `aN` is a prerelease. A stable-channel install gets that change only when a stable
    release contains it. See [Choosing a Release Channel](release-channels.md#choosing-a-release-channel).

!!! tip "Supporting several versions from one codebase"
    This guide tells you what changed. If you maintain a skill or plugin that must run on
    both sides of a break, see [Version-Compatible Skills & Plugins](version-compat-guide.md)
    for the sanctioned shim patterns.

## How OVOS versions break

OVOS is not one project with one version number. It is about a dozen
independently released repositories
([`ovos-core`](https://github.com/OpenVoiceOS/ovos-core),
[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop),
[`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils),
[`ovos-config`](https://github.com/OpenVoiceOS/ovos-config),
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client),
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager),
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio),
[`ovos-media`](https://github.com/OpenVoiceOS/ovos-media),
[`ovos-messagebus`](https://github.com/OpenVoiceOS/ovos-messagebus),
the listener services such as
[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener),
and more), each on its own semantic-version line. A device upgrade usually
bumps several of these packages together, so a single "OVOS version" does
not exist. When something breaks after an upgrade, check the changelog of
the specific repository that owns the symbol or config key, not just
`ovos-core`.

The project follows a deprecate-then-drop pattern almost everywhere:

1. **Active**: the old behavior is the only behavior.
2. **Deprecated but functional**: a new replacement exists, the old path
   still works, and calling it logs a deprecation warning (`log_deprecation`
   or `@deprecated(...)`) or is gated behind a compatibility flag (for
   example `modernize`, `emit_legacy`, `wire_legacy_twins`).
3. **Dropped**: the old path is deleted. Calling it raises `ImportError`,
   `AttributeError`, `TypeError`, or the bus message is simply never sent
   or received again.

Each repository publishes its own changelog and tag history on GitHub
(`OpenVoiceOS/<repo>/releases` and `CHANGELOG.md` where present).

---

## Upgrade in place, or start fresh?

Before working through anything below, decide which path you are on. As a rule of thumb:

- **Upgrade in place** when your install is within roughly the stable release window — none
  or one of the big-ticket migrations below happened after your install date. Read your
  audience page forward from your version and you are done.
- **Back up and reinstall** when two or more big-ticket migrations have landed since your
  install (in practice: anything older than about a year, e.g. a `0.0.x`-era install —
  `ovos-core` `0.0.9`, the last `0.0.x` release of `ovos-core`, dates to September 2024). Working through years of
  stacked per-repo breaks in place is slower and more error-prone than a clean
  [ovos-installer](ovos-installer.md) run. Back up first ([Backup & Restore](backup-restore.md)),
  reinstall, then restore your `mycroft.conf` **selectively** — re-add your customizations to
  the fresh file rather than copying the old file wholesale, since the latest release silently
  ignores several old keys (see [Updating Deployers](updating-deployers.md)) — and reinstall your
  skills from PyPI rather than restoring old checkouts.

## Big-ticket migrations

These changes affect the largest number of installs. Each row links a page
with the details. A migration page is a standalone deep dive with symbol,
config or bus-message tables. Most also give code or config before-and-after
and the full compat lifecycle.

```mermaid
flowchart LR
    A["2024-03<br/>OCP -> ovos-media<br/>config split"] --> B["2024-09<br/>ovos-utils 0.1.0<br/>gutting"]
    B --> C["2025-06-07/08<br/>ovos-workshop<br/>4.0.0 -> 7.0.0"]
    C --> E["2025-06-08<br/>wake-word<br/>signature split"]
    E --> D["2025-06-16<br/>ovos-config 2.0.0<br/>pipeline renames"]
    D --> F["2026-04-08<br/>CommonQuerySkill<br/>removed"]
    F --> G["2026-06/07<br/>bus-client dual-emit<br/>bridge +<br/>transformer flip"]
```

*Diagram: the OCP-to-ovos-media split, the ovos-utils gutting, the ovos-workshop
release train, the wake-word signature change, the ovos-config pipeline renames,
the CommonQuerySkill removal, and the bus-client dual-emit bridge, in that order.*

| When | What broke | Repo & versions | Who is affected | Details |
|---|---|---|---|---|
| 2024-03-29 | `OCP` config key renamed to `media`, MPRIS toggle polarity flipped | `ovos-media` `89a50c0` | Deployers with an `OCP` config block | [OCP → ovos-media config split](migration-ocp-to-media.md) |
| 2024-09-10 | Many `ovos_utils.*` helpers deleted or moved (messagebus, configuration, enclosure, intent, skill and sound helpers) | `ovos-utils` `0.1.0` | Anyone importing `ovos_utils` before late 2024 | [Migrating off ovos-utils 0.1.0](migration-ovos-utils-0-1.md) |
| 2025-06-07/08 | Four `OVOSSkill` API breaks landed within eight hours | `ovos-workshop` `4.0.0` → `7.0.0` | Skill maintainers | [The ovos-workshop 7.0.0 release train](migration-workshop-7.md) |
| 2025-06-08 | `found_wake_word()` takes no argument, and a wake-word plugin gets audio through `update(chunk)` | `ovos-plugin-manager` `1.0.0`; `ovos-dinkum-listener` `b2322ee`, first stable `0.4.1` | Wake-word plugin maintainers | [Wake-word signature split](migration-opm-2.md) |
| 2025-06-16 | `intents.pipeline` stage IDs renamed, `lang` default casing changed | `ovos-config` `2.0.0` | Deployers with a customized `intents.pipeline` | [ovos-config 2.0.0](migration-config-2-0.md) |
| 2026-04-08 | `CommonQuerySkill` deleted, replaced by the `@common_query` decorator on plain `OVOSSkill` | `ovos-workshop` `6382d0a`, first on PyPI in `8.0.4a4` | Skill maintainers using common-query matching | [The ovos-workshop 7.0.0 release train](migration-workshop-7.md) |
| 2026-06-25/07-03 | Legacy `mycroft.*`/`recognizer_loop:*` topics bridged to `ovos.*`, dual-emit bugs fixed | `ovos-bus-client` `2.2.0a1` (on by default from `2.3.0a1`) | Remote/HiveMind operators, any bus producer/consumer | [The bus-client dual-emit bridge](migration-bus-dual-emit.md) |
| 2026-06-28/07-17 | Transformer chains flipped from descending to ascending `priority` order (lowest number first) | `ovos-dinkum-listener` `0.8.1a1` (`1fd909f`, audio chain); `ovos-core` `2.5.5a2` (utterance, metadata and intent chains); `ovos-audio` `2.1.1a2` (dialog and TTS chains) | Deployers with more than one transformer plugin in one chain | [Audio-transformer chain-order flip](migration-audio-transformer-order.md) |
| 2026-08-15 | `ovos-audio` dropped its direct subscriptions to six legacy topics (`mycroft.stop`, `mycroft.audio.speech.stop`, `mycroft.audio.speak.status`, `mycroft.audio.queue`, `mycroft.audio.play_sound`, `speak:b64_audio`), relying on the bus-client bridge instead (floor raised to `ovos-bus-client>=2.8.3a1`) | `ovos-audio` `d83123e`, first in `2.2.0a2` | Deployers pinning an older bus-client | [Bus namespace migration](bus-namespace-migration.md) |
| 2026-10-01/11-27 | `MediaBackend` v2: a media plugin reports each `PlaybackEvent`, and the daemon sends all playback state messages. The `ocp_*` methods, `seek_forward()` and `seek_backward()` are removed, and a plugin implements `_stop()` | `ovos-plugin-manager` `3.0.0a1`; `ovos-media` `3.0.0a1` | Maintainers of audio, video and web media plugins | [Media plugin development](media-plugin-development.md) |

!!! warning "Alpha channel only"
    Only prereleases carry the changes in these rows:

    - the `OCP` to `media` rename (`ovos-media` has no stable release)
    - the `CommonQuerySkill` removal
    - the bus-client bridge
    - the transformer chain order
    - the `ovos-audio` subscription change
    - `MediaBackend` v2

---


## Other released changes

!!! warning "Alpha channel only"
    Every change in this section is in a prerelease. A stable install does not have these changes.

OVOS-PIPELINE-1 / STOP-1 conformance is released. The orchestrator owns
`ovos.intent.handler.{start,complete,error}` around every skill dispatch and
`ovos.intent.matched` before it (ovos-core `2178788d`, #788, first tag `2.3.0a1`).
STOP-1 is first on PyPI in `3.0.1a1` (#802). These emits are unconditional. The
[bus-client bridge](migration-bus-dual-emit.md) does not translate them to legacy topics. See
[Not bridged](bus-events.md#not-bridged-adopt-the-spec-directly).

`EventSchedulerInterface.update_scheduled_event()` emitted `mycroft.schedule.update_event`, missing the
"r" in "scheduler" — the server-side `EventScheduler` listens on `mycroft.scheduler.update_event`,
so calls never reached the scheduler. Fixed (`ovos-bus-client` `fac29c3`, #222, first on PyPI
in `2.8.6a1`). Releases `2.8.6a1` to `2.11.10a1` emit only the correct topic. From `2.11.11a1`,
the client emits the misspelled topic as well, marked deprecated, for one
stable cycle. From `ovos-bus-client` `2.11.0a1`, `update_scheduled_event()` is deprecated and
emits a `DeprecationWarning`. Use `schedule()` instead. See
[Scheduled Events](scheduler-service.md).

`ovos-bus-client` gained `AsyncMessageBusClient`, an asyncio-native counterpart to the existing
threaded `MessageBusClient`, with coroutine equivalents of the sync client's emit/wait/collect
helpers (`ovos-bus-client` `185ce7b1`, #200, first on PyPI in `2.8.7a1`).

`ovos-plugin-manager` dropped the last `pkg_resources` fallback for plugin entry-point discovery
in favor of `importlib.metadata` (`ovos-plugin-manager` `81c5e9bf`, #295, first tag `2.11.4a1`).
No public symbol was removed.

`ovos-config` gained `AssistantConfig`, a `~/.config/mycroft/runtime.conf` layer for OVOS's own
runtime writes (skills, plugins, e.g. automatic location detection), so those writes never
corrupt the user's own config file. This shipped as a **breaking change**, not a
deprecate-then-remove cycle: the old Mycroft Home / `home.mycroft.ai` remote-config layer was
removed outright. `Configuration.remote` raises `AttributeError`; `RemoteConf` stays
importable only as a deprecated, warn-on-construction class (`ovos-config` `5a7d1a3`, #194,
first tag `3.0.0a1`). `3.0.0a1` itself was an incomplete release; `3.0.1a1` finished the work:
`AssistantConfig` gained its own `protected_keys.assistant` protection list and stopped being
classified as a "user" layer, so `disable_user_config` does not drop it (see
[Configuration Management](config.md#protected-keys-and-system-restrictions)). `3.0.1a1` also
does a one-time migration of the old `web_cache.json` (plugin-written location data, etc.) into
`runtime.conf`, renaming the old file to `web_cache.json.migrated` afterward.

`ovos-core`'s opt-in intent-metrics upload (`open_data.intent_urls`, empty/disabled by default)
includes `pipeline` (the whole `session.pipeline` list, joined with `|`) and
`core_version` in its payload (`ovos-core` #689, first tag `3.0.12a1`).

## Unreleased work {#coming-next}

Unmerged work is not released, and you must not build against it.

---

## Further history notes

`ovos-core` is a fork of `mycroft-core` and carries that project's full
history, back to the initial commit.

| Subject | Facts |
|---|---|
| ovos-media production-readiness policy | `ovos-media` is a proof of concept and not officially released. `ovos-audio` remains the production audio service, and stock installs keep `enable_old_audioservice: true` (the default). See [Media Service (ovos-media)](ovos-media.md) for its maturity status. |
| mycroft.\* → ovos_\* rename | `ovos-core` `5f36bc31b5` ("refactor/ovos-core!! (#313)", 2023-05-02) is where core logic began moving out of `mycroft/` into the `ovos_core` package. The `mycroft/` compatibility package itself was fully deleted in `2a10fa9c1c` ("remove mycroft (#439)", 2025-03-04). |
| ovos-utils GUITracker/GUIPlaybackStatus | Removed without replacement. `ovos-utils` `3a77617` ("0.1.0 alpha 3 (#204)", 2023-12-29) deletes both `GUITracker` and `GUIPlaybackStatus` from `ovos_utils/gui.py`. No successor symbol exists anywhere in `ovos-core` or `ovos-gui` history. |
| ovos-config `ede6243` lang key | The `autoconfigure` command writes the standardized language tag to the top-level `lang` config key (`config["lang"] = stdlang`), not nested under `stt`. |
| ovos-media `d249e89` symbol diff | `OCPMediaPlayer` stopped subclassing `OVOSAbstractApplication` and became a plain class; `bind()` was removed; `_update_gui`, `_merged_queue`, `_queue_index`, `_resolve_preferred_service`, `handle_record_end`, `handle_utterance_handled`, and `handle_mycroft_stop` were added; `handle_player_state_update` was removed, because `set_player_state()` sets the player state directly and the player does not subscribe to its own `ovos.common_play.player.state` message. The commit also adds a large adversarial unit-test suite (queue navigation, duck/uncork, player-state transitions). |
| ovos-audio extraction point | `ovos-audio` `047a0a1` ("Feat/audio from core (#1)", 2023-03-03) is the extraction commit. `ovos-core` `7f0c0ab22a` ("refactor/ovos_audio (#304)", 2023-04-28) is the corresponding commit on the `ovos-core` side: it guts `mycroft/audio/*` down to thin re-exports of the `ovos_audio` package. |

---
**Read next:** [For Skill Maintainers](updating-skills.md) · [For Device & Fleet Operators](updating-deployers.md)
**Related:** [Version-Compatible Skills & Plugins](version-compat-guide.md) · [Production Operations](production-operations.md) · [Staged Upgrades and Rollback](staged-upgrades.md) · [Rolling Back an OVOS Upgrade](release-rollback.md) · [Project Timeline & History](timeline.md)
