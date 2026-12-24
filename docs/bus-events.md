# Bus Events Reference
<!-- agent-hint
covers: Bus topics by lifecycle stage, with their handlers and their legacy and spec names.
source: OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-media:ovos_media/bus/api.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py, OpenVoiceOS/ovos-PHAL-plugin-system:ovos_PHAL_plugin_system/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bus-service.md
-->

!!! abstract "In a nutshell"
    Every OVOS component talks to every other one by sending small named messages over the
    shared [messagebus](bus-service.md). It works a bit like a group chat where each service
    watches for the message types it cares about. This reference collects the message types
    documented elsewhere in the manual into one place, grouped by which stage of the
    [utterance lifecycle](life-of-an-utterance.md) they belong to, so you don't have to hunt
    through six different pages to find one event name. Each row links back to the page that
    documents that event in context.

!!! tip "Looking for a message that is not in this list?"
    This list is curated. It covers the events the manual explains in context, not every event
    that exists. For the exhaustive machine-generated catalog, browse the
    [MessageBus Protocol Reference](https://openvoiceos.github.io/ovos-pydantic-models/), built
    from [`ovos-pydantic-models`](core-libraries.md#ovos-pydantic-models). It is searchable and
    grouped by subsystem, and it includes deprecated subsystems that this list leaves out.

    Its models are generated semi-automatically from source, so entries can be incomplete or out
    of date. Check the behavior against the code or the
    [formal specifications](architecture-specs.md) before you depend on it.

!!! note
    Many events have a legacy `mycroft.*`/bare name alongside a spec `ovos.*` name. An emit
    under the spec name also puts a legacy twin frame on the wire by default (`wire_legacy_twins`).
    An emit under the legacy name puts one frame on the wire, and each client's bus library
    re-dispatches it under the spec name, so a handler on either name receives it
    (see [Bus Service: namespace migration](bus-namespace-migration.md#namespace-migration)). Use the
    spec name in the code you write. The legacy bridge is a transition layer. The tables
    below show both names where applicable.

!!! warning "Alpha channel only"
    The `ovos.*` names that replace a legacy name, and the bridge between the two names, need a
    2.x prerelease of [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client).
    `ovos.stop.ping`, `<skill_id>:stop`, `<pipeline_id>:global_stop`, `ovos.converse.active.list`,
    `ovos.intent.matched` and the `ovos.intent.handler.*` trio need an `ovos-core` prerelease. The
    [stable and testing channels](release-channels.md) have none of these. On those channels, use
    the legacy name of each pair in the [migration table](#legacy-spec-migration).

    On those channels, `{skill_id}.activate` is sent for each match that names a skill, unless the
    skill deactivated itself. For a targeted stop, the stop pipeline sends the audio stop only
    after the skill confirms the stop. `@killable_intent` emits the audio stop on each abort when
    `stop_tts=True`, also when the audio service already got a stop. `ovos.utterance.cancelled`
    carries no data.

## Listener / wake word

[`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener) emits these
messages as the audio pipeline runs, and handles the requests. See
[Speech Service](speech-service.md) for the full lifecycle.

| Event | Data | Meaning |
|---|---|---|
| `ovos.listener.record.started` (legacy: `recognizer_loop:record_begin`) | none | Command recording started |
| `ovos.listener.record.ended` (legacy: `recognizer_loop:record_end`) | none | Command recording ended |
| `recognizer_loop:wakeword` | `{"utterance": str, "key_phrase": str, …}` | Wake word detected, capture is opening. Legacy name only: OVOS-AUDIO-IN-1 names this event `ovos.listener.wakeword`, but the listener does not emit that name, see [Speech Service](speech-service.md) |
| `recognizer_loop:speech.recognition.unknown` | none | STT returned nothing (silence / failure) |
| `ovos.listener.sleep` (legacy: `recognizer_loop:sleep`) | none | Request the listener enter sleep mode and suspend capture: device-scoped, see [Speech Service](speech-service.md) |
| `ovos.listener.awoken` (legacy: `mycroft.awoken`) | none | Listener woke from sleep |
| `ovos.mic.listen` (legacy: `mycroft.mic.listen`) | none | Request: the listener starts to record a command without a wake word |
| `recognizer_loop:wake_up` | none | Request: the listener leaves sleep mode |

## STT / utterance entry point

| Event | Data | Meaning |
|---|---|---|
| `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) | `{"utterances": [str], "lang"}` | Transcribed command enters the pipeline: see [Life of an Utterance](life-of-an-utterance.md) and [Intent Service](intent-service.md#bus-events-handled) |
| `ovos.utterance.handled` | none | Universal utterance-lifecycle end-marker. See [Bus Service](bus-service.md#core-intent-pipeline) |
| `ovos.utterance.cancelled` | `{"cancel_reason", "cancel_by"}` (each only when set) | A transformer cancelled the utterance. No intent is matched, and `ovos.utterance.handled` follows |

## Intent matching & context

Handled by the `IntentService` of [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core). See [Intent Service](intent-service.md#bus-events-handled).

| Event | Handler | Meaning |
|---|---|---|
| `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) | `handle_utterance` | Run an utterance through the pipeline |
| `add_context` / `remove_context` / `clear_context` | `handle_add_context` / `handle_remove_context` / `handle_clear_context` | Legacy-compat [intent context](context.md) writes (modern emitters mutate the session directly) |
| `intent.service.intent.get` | `handle_get_intent` | Query the best-matching intent without dispatching it |
| `intent.service.skills.deactivate` | `_handle_deactivate` | Record that a skill deactivated itself, so that the match in progress does not activate it again. The converse service removes it from the list |
| `intent.service.pipelines.reload` | `handle_reload_pipelines` | Reload the configured pipeline plugin stack |
| `ovos.intent.unmatched` (legacy: `complete_intent_failure`) | none | No pipeline stage claimed the utterance, including the [fallback](fallback-pipeline.md) stages, which run *inside* the match loop. This is the terminal "nothing handled it" marker, not a hand-off |

`IntentService` also **emits** these on a successful match, in order (see [Intent Service](intent-service.md#intent-match-emission)):

| Event | Meaning |
|---|---|
| `{skill_id}.activate` | Mark the matched skill active in the session. Not sent for converse, response, targeted stop and common query matches, or when the skill deactivated itself in the same round |
| `ovos.intent.matched` | A pipeline plugin claimed the utterance (notification) |
| `<skill_id>:<intent_name>` | The dispatch message that invokes the winning skill's intent handler |
| `ovos.intent.handler.start` → `ovos.intent.handler.complete` / `ovos.intent.handler.error` | The orchestrator-owned handler-lifecycle trio around the invocation (§8, **not** translator-bridged, see [Legacy ↔ spec migration](#legacy-spec-migration)). The skill framework separately emits the legacy `mycroft.skill.handler.start` / `.complete` / `.error` trio as a private done-signal, mirroring all three spec legs with the same non-bridged status |

### Converse

See [Converse Pipeline](converse-pipeline.md#bus-events-handled) for the full picture.

| Event | Handler | Meaning |
|---|---|---|
| `intent.service.skills.activate` | `handle_activate_skill_request` | Add a skill to the converse-eligible list |
| `intent.service.skills.deactivate` | `handle_deactivate_skill_request` | Remove a skill from the converse-eligible list |
| `intent.service.active_skills.get` | `handle_get_active_skills` | Query the current converse-eligible list |
| `skill.converse.get_response.enable` / `.disable` | `handle_get_response_enable` / `handle_get_response_disable` | Toggle the `get_response` window for a skill |
| `converse:skill` | `handle_converse` | Dispatch an utterance to an active skill's `converse` |
| `ovos.converse.active.list` | `handle_converse_active_list` | Query the converse list of a session. The reply is `ovos.converse.active.list.response` with `converse_handlers` |
| `{skill_id}.converse.get_response` | none | Feed the user's reply back into a pending `get_response` (see [OVOSSkill API](ovos-skill.md#system-bus-events-handled-per-skill)) |

### Common Query

See [Common Query Pipeline](cq-pipeline.md).

| Event | Meaning |
|---|---|
| `question:query` | Common query pipeline request broadcast to all skills |
| `ovos.common_query.ping` | Common query service discovery |
| `ovos.common_query.pong` | Reply to the ping: a skill says that it has a common query handler |
| `question:query.response` | A skill's answer and confidence for `question:query`, or `searching: true` to ask for more time |
| `common_query.question` | Request with `{"utterance"}`: ask the skills without question detection |
| `question:action.{skill_id}` | Callback: this skill's answer was selected |
| `question:action` | Callback: some skill's answer was selected (generic) |

!!! warning "Alpha channel only"
    After a `common_query.question` request, the dispatch to the winning skill needs a prerelease
    of `ovos-common-query-pipeline-plugin`.

### Fallback

See [Fallback Pipeline](fallback-pipeline.md#bus-events-handled).

| Event | Handler | Meaning |
|---|---|---|
| `ovos.skills.fallback.register` (spec: `ovos.fallback.register`) | `handle_register_fallback` | Register a skill as a fallback handler |
| `ovos.skills.fallback.deregister` (spec: `ovos.fallback.deregister`) | `handle_deregister_fallback` | Remove a fallback handler |
| `ovos.skills.fallback.ping` (spec: `ovos.fallback.ping`) | `_handle_fallback_ack` (skill-side) | Fallback service asks every registered skill whether it can handle the utterance |
| `ovos.skills.fallback.pong` (spec: `ovos.fallback.pong`) | `handle_ack` (service-side) | A skill's reply to the ping, `can_handle` true/false |
| `ovos.skills.fallback.{skill_id}.request` | `_handle_fallback_request` (skill-side) | Service asks one specific skill to actually process the utterance |

## Skill lifecycle

Handled by every `OVOSSkill` instance. See [OVOSSkill API](ovos-skill.md#system-bus-events-handled-per-skill).

| Event | Meaning |
|---|---|
| `ovos.stop` (legacy: `mycroft.stop`) | Global stop broadcast: every skill subscribes and ceases activity for the inbound session (see below). The bus library bridges the two names |
| `{skill_id}.stop` | Targeted stop to one skill. The stop pipeline dispatches `<skill_id>:stop`, and the bus library also delivers it as `{skill_id}.stop`, which is the form that the base class subscribes to |
| `{skill_id}.stop.ping` | Asks one skill whether it can stop. This is the pre-spec form of the broadcast `ovos.stop.ping`. `ovos-core` emits both, and a skill answers one time. `ovos-core` marks the per-skill form for removal in its next major release |
| `mycroft.skills.loaded` | Emitted on **every** successful skill load (any loading path), with the skill id — the general-case loaded event |
| `mycroft.skills.loading_failure` | Emitted when a skill fails to load (`{"path", "id"}`); see [Skill Manager](skill-manager.md#what-a-load-failure-looks-like) |
| `mycroft.skill.loaded` | Additional singular event the [Skill Manager](skill-manager.md) emits for plugin-skill loads only, with `{"skill_id": ...}`; no failure counterpart |
| `mycroft.skills.train` / `mycroft.skills.trained` | Pipeline retrain request from the manager and the Padatious pipeline's completion announcement. On the stable and testing channels, the manager waits up to 60 seconds for the announcement |
| `mycroft.skill.enable_intent` / `mycroft.skill.disable_intent` | Enable/disable one of the skill's intents |
| `mycroft.skill.set_cross_context` / `mycroft.skill.remove_cross_context` | Manage cross-skill context |
| `mycroft.skills.settings.changed` | Remote settings update: see [Skill Settings](skill-settings.md#change-callback) for the full change-notification flow |
| `ovos.skills.settings_changed` | Local settings file changed: see `settings_change_callback` in [Skill Settings](skill-settings.md#change-callback) ([Skill Cookbook recipe 2](recipe-reactive-settings.md)) for reacting to it from a skill |
| `homescreen.metadata.get` | Homescreen requesting metadata |
| `{skill_id}.public_api` | Skill API introspection (see [Skill API: Inter-Skill RPC](skill-api.md)) |

!!! warning "Alpha channel only"
    On an `ovos-core` prerelease, the manager sends `mycroft.skills.train` and does not wait for
    `mycroft.skills.trained`.

### Stop pipeline

`ovos.stop` and the per-skill stop handshake above are driven by the dedicated
[Stop Pipeline](stop-pipeline.md#bus-events) plugin, not by a generic intent match.

The bus library bridges `ovos.stop` (legacy `mycroft.stop`), `ovos.stop.pong` (legacy
`skill.stop.pong`) and the targeted dispatch `<skill_id>:stop`, which it also delivers as
`{skill_id}.stop`. The last mapping works in that direction only. `{skill_id}.stop.ping` has no
mapping — subscribe to the exact name, and do not translate it by analogy:

| Event | Direction | Meaning |
|---|---|---|
| `<pipeline_id>:global_stop` (legacy: `stop:global`) | in | Global-stop dispatch: its handler emits the `ovos.stop` broadcast; the orchestrator then emits `ovos.utterance.handled` |
| `<skill_id>:stop` (legacy: `{skill_id}.stop`) | out | Targeted stop dispatch to one skill. `ovos-core` also emits the pre-spec `stop:skill` event for old observers |
| `ovos.stop.ping` | out | Broadcast that asks each stop candidate whether it can stop. Each skill answers on `ovos.stop.pong` |
| `{skill_id}.stop.ping` | out | Asks one skill whether it can stop |
| `ovos.stop.pong` (legacy: `skill.stop.pong`) | in | Handler's `can_handle` reply |
| `ovos.stop` (legacy: `mycroft.stop`) | out | Universal stop broadcast |

## TTS / audio playback

Handled by [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio). See
[Audio Service](audio-service.md).

| Event | Meaning |
|---|---|
| `ovos.utterance.speak` (legacy: `speak`) | Natural-language response to synthesize and play: the exit point of the utterance lifecycle |
| `ovos.audio.queue` (legacy: `mycroft.audio.queue`) | Queue a sound effect / audio file for playback (see [`play_audio`](ovos-skill.md#playing-audio-files)) |
| `ovos.audio.play_sound` (legacy: `mycroft.audio.play_sound`) | Play a sound effect / audio file instantly |
| `ovos.audio.stop` (legacy: `mycroft.audio.speech.stop`) | Interrupt TTS speech that is in progress. The stop pipeline emits it before a targeted stop. [`@killable_intent`](decorators-advanced.md#killable_intent) emits it on abort by default (`stop_tts=True`), unless the audio service already got a stop. `OVOSSkill.send_stop_signal()` emits it too |
| `mycroft.audio.service.play` | Legacy media audioservice: play a track (only relevant when `enable_old_audioservice` is on) |
| `recognizer_loop:utterance_start` | Emitted by the playback thread right before spoken audio starts playing |
| `ovos.audio.output.started` (legacy: `recognizer_loop:audio_output_start`) | Sent one time when the playback queue starts, before the first `utterance_start` |
| `ovos.audio.output.ended` (legacy: `recognizer_loop:audio_output_end`) | Sent when the playback queue is empty |

## GUI forwarding

Handled by [`ovos-gui`](https://github.com/OpenVoiceOS/ovos-gui). See
[GUI Service](gui-service.md).

| Event | Meaning |
|---|---|
| `gui.value.set` | Write session variables into a skill's GUI namespace |
| `gui.page.show` | Request one or more QML/HTML pages be shown |
| `gui.page.delete` / `gui.page.delete.all` | Remove page(s) from the namespace. `ovos-bus-client` emits it; the `ovos-gui` dev branch has no handler |
| `gui.event.send` | Send a custom event into the namespace. `ovos-bus-client` emits it; the `ovos-gui` dev branch has no handler |
| `gui.clear.namespace` | Remove a skill's namespace from the active GUI stack |

## OCP / media playback

Handled by the `MediaService`/`OCPPlayer` of
[`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) and the
[`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin)
[intent pipeline](ocp-pipeline.md). All topics live under the `ovos.common_play.*` namespace,
there is no legacy alias for this surface. For behavior notes on the service-level subset
(ping, status, SEI queries), see
[ovos-media: Service-level bus messages](ovos-media.md#service-level-bus-messages).

!!! warning "Alpha channel only"
    Each `ovos-media` release is a prerelease: `pip install -U --pre ovos-media`. The search of
    MediaProvider plugins needs a prerelease of `ovos-ocp-pipeline-plugin` and
    `ovos-plugin-manager`. On the stable and testing channels, the pipeline plugin searches only
    the loaded OCP skills.

`ovos-media` obeys the playback-control topics only for the `default` session. These topics
are play, pause, resume, stop, next, previous, seek, set position, playlist, shuffle, repeat,
duck, cork and like. It ignores them from any other session, such as the session of a
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite, and logs a
warning. Set `media.validate_source: false` to obey all sessions. See
[multi-session gating](ovos-media.md#hivemind-multi-session-gating).

| Event | Direction | Meaning |
|---|---|---|
| `ovos.common_play.search` | in | An external client (a GUI search box, for example) asks the OCP pipeline plugin to search. The plugin searches the [MediaProvider plugins](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) and the loaded OCP skills, then replies on `ovos.common_play.search.response` |
| `ovos.common_play.play_search` | in | Bus command: the pipeline plugin searches and plays the best match. The matched "play X" intent is `ocp:play` |
| `ovos.common_play.play` | in | Start playback of a track or playlist |
| `ovos.common_play.pause` | in | Pause playback |
| `ovos.common_play.play_pause` | in | Toggle play/pause |
| `ovos.common_play.resume` | in | Resume paused playback |
| `ovos.common_play.stop` | in | Stop playback |
| `ovos.common_play.next` / `.previous` | in | Skip to next/previous track |
| `ovos.common_play.seek` | in | Seek within the current track |
| `ovos.common_play.get_track_length` / `.get_track_position` / `.set_track_position` | in | Query or set playback position |
| `ovos.common_play.track_info` | in | Query metadata for the current track |
| `ovos.common_play.playlist.set` / `.clear` / `.queue` | in | Manage the active playlist |
| `ovos.common_play.shuffle.toggle` / `.set` / `.unset` | in | Manage shuffle mode |
| `ovos.common_play.repeat.toggle` / `.set` / `.unset` | in | Manage repeat mode |
| `ovos.common_play.duck` / `.unduck` / `.cork` / `.uncork` | in | Manage playback ducking around TTS/other audio |
| `ovos.common_play.status` | in | Request a player state sync (also emitted by OCP itself on launch) |
| `ovos.common_play.status.response` | out | Reply to `.status`, carries current player state: `{playback_type, media_type, player_state, loop_state, media_state, shuffle, playlist_position, playlist_size, title, artist, image, next_track, next_track_hint}` |
| `ovos.common_play.track.state` | out | `{"state": TrackState}`: what handles the current track (`DISAMBIGUATION`, a `QUEUED_*` value or a `PLAYING_*` value). Pause and stop are on `.player.state`. Loading and end of media are on `.media.state` |
| `ovos.common_play.player.state` | out | `{"state": PlayerState}`: stopped, playing or paused |
| `ovos.common_play.media.state` | out | Low-level backend media state changed |
| `ovos.common_play.home` | in | The "open" media intent of the pipeline plugin asks for the media browser view. Only the legacy [`ovos-ocp-audio-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-audio-plugin) listens; `ovos-media` does not |
| `ovos.common_play.ping` / `.pong` | in/out | OCP service discovery handshake |
| `ovos.common_play.search.start` / `.search.end` | in | Pipeline plugin brackets a search request. Only the legacy `ovos-ocp-audio-plugin` listens; `ovos-media` does not |
| `ovos.common_play.search.stop` | out | Emitted by the player on stop, and by the pipeline plugin, to cancel a search still in flight |
| `ovos.common_play.announce` | in | An OCP skill (kept for games) registers itself as a search source. New media sources are MediaProvider plugins |
| `ovos.common_play.register_keyword` / `.deregister_keyword` | in | A skill registers/removes its media-type keywords for the pipeline plugin |
| `ovos.common_play.skills.detach` | in | Remove a skill from the OCP provider list |
| `ovos.common_play.SEI.get` / `.SEI.get.response` | out/in | Query a client's available stream extractor plugins |
| `ovos.common_play.like` / `.unlike` | in | Mark/unmark the current track as liked |
| `ovos.common_play.liked_tracks.play` | in | Emitted by the pipeline's favorites intent; no shipped consumer listens to it. Liked-songs playback actually happens through the player's internal liked-songs search provider |

## PHAL (hardware abstraction)

Handled by the PHAL service ([`ovos-PHAL`](https://github.com/OpenVoiceOS/ovos-PHAL)) and
its plugins. See [PHAL](phal.md).

| Event | Direction | Meaning |
|---|---|---|
| `system.reboot` | in | Request a device reboot, handled by [`ovos-PHAL-plugin-system`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-system) |
| `system.reboot.start` | out | Reboot is starting |
| `system.shutdown` | in | Request a device shutdown |
| `system.shutdown.start` | out | Shutdown is starting |
| `system.factory.reset` | in | Request a factory reset |
| `system.factory.reset.register` | in | A plugin registers itself as a factory-reset participant |
| `system.factory.reset.ping` | out | Discovery: plugins with a reset step answer with `system.factory.reset.register`. The step itself runs on `system.factory.reset.phal` |
| `system.configure.language` | in | Request a device-wide language change |
| `system.configure.language.complete` | out | Language change finished |
| `system.mycroft.service.restart` | in | Request a restart of the systemd unit in the plugin setting `core_service` (default `ovos.service`) |
| `system.mycroft.service.restart.start` | out | The restart of that unit is starting |
| `system.ssh.enable` / `.disable` | in | Enable/disable the SSH server |
| `system.ssh.enabled` / `.disabled` | out | SSH server state changed |
| `system.ssh.status` | in | Query SSH server state |
| `system.clock.synced` | in | System clock finished syncing over NTP |

Every `PHALPlugin` subclass also listens on the same core listener/audio topics documented
above (`recognizer_loop:record_begin`, `recognizer_loop:audio_output_start`,
`mycroft.awoken`, `speak`, and the `enclosure.*` display/eyes/mouth topics), so a PHAL
plugin can react to the utterance lifecycle without going through a skill.

## Volume / mute

Handled by [`ovos-PHAL-plugin-alsa`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa)
and [`ovos-PHAL-plugin-pulseaudio`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio)
(whichever is loaded for the platform's audio stack). Only the pulseaudio plugin handles
`mycroft.volume.set.gui` and `mycroft.volume.get.sliding.panel`. `percent` is a fraction from
0 to 1.

`ovos-audio` emits `mycroft.volume.*` only for a `play_sound` message that has
`force_unmute: true`, such as the listen sound. It reads the volume, and makes a muted or zero
output audible for the sound. Then it restores the previous state.

| Event | Direction | Meaning |
|---|---|---|
| `mycroft.volume.get` | in | Query current volume; the reply is `mycroft.volume.get.response` with `{"percent"}` |
| `mycroft.volume.set` | in | Set volume to `{"percent"}` |
| `mycroft.volume.set.gui` | in | Set volume from a GUI slider |
| `mycroft.volume.increase` | in | Raise volume by a step |
| `mycroft.volume.decrease` | in | Lower volume by a step |
| `mycroft.volume.mute` | in | Mute audio output |
| `mycroft.volume.unmute` | in | Unmute audio output |
| `mycroft.volume.mute.toggle` | in | Toggle mute state |
| `mycroft.volume.get.sliding.panel` | in | Query volume for the GUI sliding panel |

## Session & skill management

See [Bus Service: common message types](bus-service.md#key-message-categories).

| Event | From | To |
|---|---|---|
| `mycroft.skills.initialized` | `ovos-core` | GUI clients, tools |
| `skillmanager.list` | any client | `ovos-core` |
| `ovos.skills.install` | any client | `ovos-core` |
| `ovos.session.sync` | any client, on demand (pre-spec). On the stable and testing channels, a client also sends it when it connects | `ovos-core` |
| `ovos.session.update_default` | `ovos-core` | all clients (legacy default-session echo, deprecated) |
| `mycroft.network.connected` / `mycroft.internet.connected` | [`ovos-PHAL-plugin-connectivity-events`](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-connectivity-events) (in the `extras` install of `ovos-PHAL`) and `ovos-core` | `ovos-core`, skills |

## Other subsystems

| Topics | Page |
|---|---|
| `ovos.skills.install` / `.uninstall`, `ovos.pip.install` / `.uninstall` | [Skill Installer](skill-installer.md) |
| `skillmanager.activate` / `.deactivate` / `.keep` | [Skill Manager](skill-manager.md) |
| `ovos.persona.query` / `ovos.persona.answer` | [Persona Pipeline](persona-pipeline.md) |
| `mycroft.ready`, `mycroft.ready.check` | [Production Operations](production-operations.md) |
| `ovos.scheduler.schedule` / `.cancel` / `.get` / `.list` (requests), `ovos.scheduler.ready` / `.missed` (broadcasts) | [Scheduled Events](scheduler-service.md) |

!!! warning "Alpha channel only"
    `ovos.persona.query` and `ovos.persona.answer` need an `ovos-persona` prerelease. The
    `ovos.scheduler.*` topics need an `ovos-bus-client` prerelease.

## Legacy ↔ spec migration

OVOS is renaming its bus topics onto the `ovos.*` spec namespace. During the migration,
`ovos-bus-client`'s receive-side bridge makes legacy and spec names interchangeable, both
directions on by default (see
[Bus Service: namespace migration](bus-namespace-migration.md#namespace-migration)). The bridge
is a transition layer. Use the table below to move each legacy name in your code to its spec
name.

The pairs below are from the rename map (`MIGRATION_MAP` in
[`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools)), except the targeted stop
pair, which the translator maps by pattern. Unless marked **shape-changing**, the payload is
identical on both topics. Shape-changing pairs are reshaped best-effort by the translator and
may lose fields, so prefer adopting the spec payload directly.

| Legacy topic | Spec topic | Notes |
|---|---|---|
| `recognizer_loop:utterance` | `ovos.utterance.handle` | transcribed utterance (PIPELINE-1 §9.1) |
| `ovos.skills.fallback.register` / `.deregister` | `ovos.fallback.register` / `.deregister` | fallback registry (FALLBACK-1 §3) |
| `ovos.skills.fallback.ping` / `.pong` | `ovos.fallback.ping` / `.pong` | fallback poll (FALLBACK-1 §6.1) |
| `speak` | `ovos.utterance.speak` | TTS request (PIPELINE-1 §9.6) |
| `speak:b64_audio` | `ovos.utterance.speak.b64` | inline-audio speak request, handled by `ovos-audio`'s `handle_b64_audio` |
| `speak:b64_audio.response` | `ovos.audio.speech` | synthesized-audio reply |
| `recognizer_loop:audio_output_start` | `ovos.audio.output.started` | playback began (AUDIO-1 §5.1) |
| `recognizer_loop:audio_output_end` | `ovos.audio.output.ended` | playback ended (AUDIO-1 §5.2) |
| `mycroft.audio.queue` | `ovos.audio.queue` | enqueue a sound `{uri}` |
| `mycroft.audio.play_sound` | `ovos.audio.play_sound` | play a sound effect `{uri}` |
| `mycroft.audio.speak.status` | `ovos.audio.is_speaking` | query: is audio-out active |
| `mycroft.audio.speech.stop` | `ovos.audio.stop` | stop audio output |
| `mycroft.mic.listen` | `ovos.mic.listen` | force the listener to start listening (AUDIO-1 §4.4) |
| `recognizer_loop:record_begin` | `ovos.listener.record.started` | command recording started (AUDIO-IN-1 §6.1) |
| `recognizer_loop:record_end` | `ovos.listener.record.ended` | command recording ended (AUDIO-IN-1 §6.2) |
| `recognizer_loop:sleep` | `ovos.listener.sleep` | put listener to sleep (AUDIO-IN-1 §6.3) |
| `mycroft.awoken` | `ovos.listener.awoken` | listener woke from sleep (AUDIO-IN-1 §6.4) |
| `mycroft.stop` | `ovos.stop` | universal stop broadcast (STOP-1 §5.3) |
| `<skill_id>.stop` | `<skill_id>:stop` | targeted stop (STOP-1 §2). Mapped from the spec name to the legacy name only |
| `skill.stop.pong` | `ovos.stop.pong` | stoppability reply (STOP-1 §4.2) |
| `complete_intent_failure` | `ovos.intent.unmatched` | no intent claimed the utterance (PIPELINE-1 §9.3) |
| `detach_skill` | `ovos.skill.deregister` | remove a skill's intents `{skill_id}` |
| `detach_intent` | `ovos.intent.deregister` | **shape-changing**: remove one intent (INTENT-4 §8.2) |
| `mycroft.skill.enable_intent` | `ovos.intent.enable` | **shape-changing**: enable an intent (INTENT-4 §8.5) |
| `mycroft.skill.disable_intent` | `ovos.intent.disable` | **shape-changing**: disable an intent (INTENT-4 §8.5) |

On `ovos.intent.register.keyword` / `.template`, `ovos.intent.deregister`, `ovos.skill.deregister`, and `ovos.intent.enable` / `.disable`, the payload `skill_id` names the **target**: the skill whose registration is created, removed, suppressed or re-armed (INTENT-4 §3.2). The context `skill_id` names the **source** and is provenance only. A consumer logs the two at DEBUG when they differ, never rejects on a difference, and never treats an absent context `skill_id` as malformed. A deregistration with no payload `skill_id` removes nothing. For `ovos.intent.enable` / `.disable` with no payload `skill_id`, which is what the bridge makes from the legacy topics, `ovos-core` acts on the context `skill_id` and logs a warning. A skill built on [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) never emits these directly, since the base class already fills both fields.

!!! warning "Alpha channel only"
    Only `ovos-core` prereleases ship the orchestrator manifest that answers these topics.
    The stable and testing channels do not have the manifest, these topics, or the
    identity rule above.

Write `ovos.skill.deregister` for a skill removing its own registrations. Sending it with a payload `skill_id` naming a different skill is not a supported operation, and the deregistration messages a skill emits for itself are unaffected by that.

Enable and disable are also scoped to the session doing the toggling (INTENT-4 §11.3), the same session key every registration carries: they change the enabled state of entries matching `(session_id, skill_id, intent_name, lang)`, so disabling an intent from a satellite's session leaves the same intent enabled under the default session and under every other session that registered it. A pipeline engine that suppresses an intent for every session regardless of which one asked is not honoring this scope.

### Not bridged: adopt the spec directly

A few areas are deliberately **not** in the translator, so subscribing on the spec name alone will
*not* transparently receive the legacy traffic, or the other way around. These need real adoption
in the producer and consumer, not a topic swap:

- **Handler-lifecycle trio.** `mycroft.skill.handler.start` / `.complete` / `.error` are
  orchestrator-vs-skill private signals. The orchestrator emits the spec
  `ovos.intent.handler.start` / `.complete` / `.error` directly. The two namespaces are kept
  separate by design (PIPELINE-1 §8/§11). The trio is shape-changing, and bridging would
  double-emit.
- **Intent/entity registration.** `register_vocab` + `register_intent` (Adapt's N legacy messages)
  do not map 1:1 onto the single `ovos.intent.register.keyword` / `.register.template` /
  `ovos.entity.register` message (INTENT-4 §5), which inlines the vocab descriptors. This requires
  producers and consumers to adopt INTENT-4, not a rename.
- **Per-skill stop ping.** `{skill_id}.stop.ping` has no translator mapping. STOP-1 replaces
  it with the broadcast `ovos.stop.ping`, and `ovos-core` emits both. Write new code on
  `ovos.stop.ping`.

    The skill base class subscribes to `ovos.stop`, `ovos.stop.ping`, `{skill_id}.stop` and
    `{skill_id}.stop.ping`. The bus library also delivers a legacy `mycroft.stop` to the
    `ovos.stop` subscription. When a core emits both pings in one round, the skill answers with
    one pong.

---
**Read next:** [Command-line Tools](cli-tools.md)
**Related:** [Bus Service](bus-service.md) · [Life of an Utterance](life-of-an-utterance.md) · [Intent Service](intent-service.md) · [OVOSSkill API](ovos-skill.md)
