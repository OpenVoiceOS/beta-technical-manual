# Configuration Reference
<!-- agent-hint
covers: The main mycroft.conf keys, their defaults and the behaviour of the code that reads them.
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/vad.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-utils:ovos_utils/log.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-gui:ovos_gui/service.py, OpenVoiceOS/ovos-legacy-mycroft-gui-plugin:ovos_legacy_mycroft_gui/websocket.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/service.py, OpenVoiceOS/ovos-PHAL:ovos_PHAL/admin.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: config.md
-->

!!! abstract "In a nutshell"
    This is the settings catalog for OVOS: a lookup table of the main options you can adjust (your language, units, microphone, wake word, and which speech and voice engines to use), with each option's default value and a short note on what it does. You don't need to set most of them. Use it to find the name of a particular setting and what it controls. For how to apply these settings, see [Configuration Management](config.md). For unfamiliar terms, see the [Glossary](glossary.md).

OVOS uses a layered configuration system, typically stored in `mycroft.conf`.

---

## 1. Core Settings

| Key | Default | Description |
|---|---|---|
| `lang` | `"en-US"` | Primary BCP-47 language code for STT and TTS. |
| `secondary_langs` | `[]` | Extra languages whose resource files are loaded. Intents are only matched when the utterance is tagged with that lang at STT. |
| `system_unit` | `"metric"` | Measurement units (`metric` or `imperial`). |
| `temperature_unit`| `"celsius"`| Temperature units (`celsius` or `fahrenheit`). |
| `date_format` | `"MDY"` | Date format for display and parsing. |
| `time_format` | `"half"` | Clock format for display (`half` = 12-hour, `full` = 24-hour). |
| `confirm_listening`| `true` | Play a beep when the system starts listening. |
| `location` | Lawrence, Kansas, `America/Chicago` | City, coordinates (`location.coordinate.latitude`, `location.coordinate.longitude`) and time zone (`location.timezone.code`) of the device. Skills read it. |

---

## 2. Intent Pipeline

The `intents.pipeline` defines the order in which matchers are evaluated.

!!! note "This orders matchers. It does not control which pipeline plugins load"
    Every installed pipeline plugin is loaded and initialized, also when
    `intents.pipeline` does not name it. `intents.pipeline` only decides the order in which
    candidates are tried. It also filters which of the loaded plugins get a turn. To stop a
    plugin from running at all, uninstall its package. This also stops the work that the
    plugin does on load, such as a model download. See
    [Pipelines Overview](pipelines-overview.md).

!!! warning "Alpha channel only"
    [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) 2.6.0a1 and later also read
    `intents.blacklisted_pipelines`. A plugin in this list does not load, so its package can
    stay installed. Write the plugin ID without `-high`, `-medium` or `-low`.

```jsonc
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
    "ovos-fallback-pipeline-plugin-low"
  ]
}

```

!!! warning "Alpha channel only"
    This list is the default of a prerelease `ovos-config`. The default list of the stable
    `ovos-config` 2.1.1 does not have `ovos-padatious-pipeline-plugin-medium`. To use that stage
    on a stable install, add it to `intents.pipeline`.

### Adapt Settings

These keys live under `intents.ovos-adapt-pipeline-plugin`. See [Adapt Pipeline](adapt-pipeline.md).

- `conf_high`: 0.65


- `conf_med`: 0.45


- `conf_low`: 0.25

### Padatious Settings

These keys live under `intents.ovos-padatious-pipeline-plugin`. See [Padatious Pipeline](padatious-pipeline.md).

- `conf_high`: 0.95


- `conf_med`: 0.8


- `conf_low`: 0.5


- `stem`: `false` (Use snowball stemmer)


- `cast_to_ascii`: `false` (Normalize to ASCII)

---

## 3. Listener & Microphone

All of these live under the top-level `listener` key:

| Key | Default | Description |
|---|---|---|
| `listener.sample_rate` | `16000` | Audio sampling rate in Hz. |
| `listener.fake_barge_in` | `true` | Lower playback volume while a recording is in progress (restored afterwards). It does not mute and does not cancel speech. |
| `listener.barge_in_volume` | `30` | Volume percentage `fake_barge_in` lowers to. |
| `listener.recording_timeout`| `10.0` | Max seconds for a single recording. |
| `listener.remove_silence` | `true` | Strip leading and trailing silence before the audio goes to STT. This applies only to non-streaming STT plugins. |
| `listener.wake_word` | `"hey_mycroft"` | Default wake word (matches an entry under `hotwords`). |

To change the wake word, see [Change the wake word without training](change-wake-word-without-training.md) and [Wake Word Plugins](wake-word-plugins.md).

### Microphone Plugin

The microphone plugin is nested under `listener.microphone`:

```jsonc
"listener": {
  "microphone": {
    "module": "ovos-microphone-plugin-alsa"
  }
}

```

See [Microphone Plugins](mic-plugins.md).

!!! warning
    If you use a microphone plugin other than ALSA, restart the listener after you change the
    `listener` section. A live reload builds the microphone from a top-level `microphone` key.
    When that key is absent, the reload uses `ovos-microphone-plugin-alsa`.

---

## 4. Speech Activity (VAD)

The timing thresholds that [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener)
reads to decide when a command starts and ends are top-level `listener` keys, not nested under `VAD`:

| Key | Default | Description |
|---|---|---|
| `listener.speech_begin` | `0.3` | Seconds of detected speech before a command is considered started. |
| `listener.silence_end` | `0.7` | Seconds of silence before a command is considered ended. |
| `listener.recording_timeout_with_silence` | `3.0` | Seconds the listener waits for speech to start before it ends the recording. |

The shipped config also carries a `listener.VAD` block. Its `module` key selects the
[VAD plugin](vad-plugins.md). The sub-block named after the plugin ID configures that plugin.

The `fallback_module` keys of these sub-blocks make the chain `ovos-vad-plugin-silero` →
`ovos-vad-plugin-precise` → `ovos-vad-plugin-webrtcvad` → `ovos-vad-plugin-noise`.
`ovos-dinkum-listener` does not read the other keys of the block, such as `silence_method`,
`speech_seconds` and `silence_seconds`.

!!! tip "Which one do I edit?"
    To change when a command starts or ends, set the `listener.*` keys above. To change which
    [VAD plugin](vad-plugins.md) does the detection, set `listener.VAD.module`. To change the
    thresholds of a plugin, set the keys under `listener.VAD.<plugin-id>`. See the
    [`listener` rows of All Configuration Keys](config-all-keys.md#listener).

---

## 5. Plugin Selection

See [STT Plugins](stt-plugins.md) and [TTS Plugins](tts-plugins.md).

### STT (Speech-to-Text)

```jsonc
"stt": {
  "module": "ovos-stt-plugin-server",
  "fallback_module": ""
}

```

### TTS (Text-to-Speech)

```jsonc
"tts": {
  "module": "ovos-tts-plugin-server",
  "ovos-tts-plugin-mimic": {
    "voice": "ap"
  }
}

```

---

## 6. messagebus (Websocket)

All of these live under the top-level `websocket` key. See [Bus Service](bus-service.md).

| Key | Default | Description |
|---|---|---|
| `websocket.host` | `"127.0.0.1"` | Host for the core messagebus. |
| `websocket.port` | `8181` | Port for the core messagebus. |
| `websocket.shared_connection`| `true` | If true, all skills share one websocket. |

---

## 7. Logging

```jsonc
"logging": {
  "log_level": "DEBUG",
  "logs": {
    "path": "/opt/ovos/logs/",
    "max_bytes": 50000000,
    "backup_count": 6
  },
  "audio": {
    "log_level": "INFO",
    "logs": { "path": "/var/log/ovos/" }
  }
}
```

| Key | Default | Description |
|---|---|---|
| `logging.log_level` | `"INFO"` | Global log level. |
| `logging.logs.path` | `~/.local/state/mycroft/` | Log directory (the XDG state path when unset). Set to `"stdout"` to log to console only. |
| `logging.logs.max_bytes` | `50000000` | Max log file size, in bytes, before rotation. |
| `logging.logs.backup_count` | `3` | Number of rotated log files to keep. |
| `logging.<service_name>` | (none) | A section for one service, for example `logging.audio`, `logging.skills` or `logging.voice`. See the rules below. |

A service section does not inherit the global `log_level`. Without its own `log_level`, the
service logs at `INFO`.

The `logs` block of a service section replaces the global `logs` block.
Each key that you omit from that block takes the code default. A service section without a
`logs` block uses the global block.

Source: [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) reads this namespace
(`ovos_utils/log.py`). `mycroft.conf` does not list it. The shipped default file carries only a
commented-out top-level `log_level`, and the defaults above come from the code.

---

## 8. GUI

The `gui` key controls the on-screen interface. The `gui_websocket` key controls the separate socket that GUI clients connect to.

| Key | Default | Description |
|---|---|---|
| `gui.idle_display_skill` | `"ovos-skill-homescreen.openvoiceos"` | Skill ID of the homescreen shown when no skill is active. |
| `gui.extension` | `"generic"` | GUI platform extension. Enclosures can set a different one for their own screen. |
| `gui.generic.homescreen_supported` | `true` | Read when the `generic` extension loads. `false` does not hide the homescreen: `ovos-gui` still shows the skill in `gui.idle_display_skill`. |
| `gui.disable_gui` | `false` | On a headless device, set to `true` to stop the page, value and event messages of skills. The notification methods and `gui.release()` still send their messages. |
| `gui.default_qt_version` | `5` | Qt version assumed for a client that connects to the GUI websocket and states neither a framework nor a Qt version. The shipped `mycroft.conf` does not set this key. |
| `gui_websocket.host` | `"0.0.0.0"` | Host the GUI websocket binds to. The stable `ovos-config` 2.1.1 release ships this value: set `"127.0.0.1"` unless a display client runs on another machine. See [Bus Service](bus-service.md) for network-exposure guidance. |
| `gui_websocket.base_port` | `18181` | Port of the GUI websocket. All GUI clients connect to this one port. |
| `gui_websocket.route` | `"/gui"` | URL route for the GUI websocket. |
| `gui_websocket.ssl` | `false` | No GUI websocket server reads this key. The socket does not use TLS. |

!!! warning "Alpha channel only"
    `ovos-gui` 1.6 starts no GUI websocket. It does not read `gui.idle_display_skill`,
    `gui.extension`, `gui.generic.homescreen_supported`, `gui.default_qt_version` or the
    `gui_websocket` keys. The stable `ovos-gui` 1.3.x release and the 1.5.x alphas read all of
    these keys except `gui_websocket.ssl`.

!!! warning "Alpha channel only"
    `ovos-config` 2.3.8a2 and later ship `"127.0.0.1"` as the default of `gui_websocket.host`.
    This default is loopback only, as for the core bus. Set `"0.0.0.0"` only when a display
    client runs on another machine.

!!! warning "Widening `gui_websocket.host` exposes an unauthenticated socket"
    The GUI websocket is unauthenticated. Setting `gui_websocket.host` to `"0.0.0.0"`
    (needed for a remote display) makes it reachable by any device on the network unless
    you firewall the port. Set `"127.0.0.1"` in your configuration to keep the socket on the
    device.

Source: the `gui_websocket` and `gui` sections of `mycroft.conf` in [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).

---

## 9. PHAL (Hardware Abstraction Layer)

PHAL plugins read their settings from the top-level `PHAL` key, and PHAL admin plugins from `PHAL.admin`. Neither key has a default block in the shipped `mycroft.conf`. With no `PHAL` key, each user PHAL plugin gets an empty config and uses its own defaults. It loads unless its validator refuses, for example when the hardware is absent. An admin plugin loads only when its entry under `PHAL.admin` has `"enabled": true`. See [PHAL](phal.md).

```jsonc
"PHAL": {
  "some-phal-plugin-id": {
    "enabled": true
  },
  "admin": {
    "some-admin-plugin-id": {
      "enabled": true
    }
  }
}
```

A PHAL plugin is disabled by setting `"enabled": false` under its plugin ID. Admin plugins run with elevated privileges and are read from a nested `admin` block, not the top level.

Source: `Configuration().get("PHAL")` in `ovos_PHAL/service.py` line 60 and the `AdminPHAL` docstring in `ovos_PHAL/admin.py`, [OpenVoiceOS/ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL). No `PHAL` block appears in the shipped `mycroft.conf`.

---

## 10. OCP / Media

The [OCP intent pipeline plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) reads
its config from `intents.ovos-ocp-pipeline-plugin` (the plugin ID). The stable `ovos-config`
2.1.1 release ships the block under `intents.OCP`, which the stable plugin 1.1.18 does not read:
`min_score` is then `50` until you set it under `intents.ovos-ocp-pipeline-plugin` (see
[OCP Pipeline](ocp-pipeline.md#configuration)).

!!! warning "Alpha channel only"
    `intents.OCP` survives only as a back-compat fallback that is shadowed whenever the plugin-ID
    key exists. The `mycroft.conf` of `ovos-config` 2.3.8a2 and later ships that key, so keys
    placed under `intents.OCP` change nothing there.

`Audio` selects the backend of the legacy audio service, which OCP uses for playback.

The top-level key `enable_old_audioservice` (default `true`) turns that service on in
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio). With `false`, `ovos-audio` does not
start the service and does not use the `Audio` backends. See [Audio Service](audio-service.md).

!!! warning "Alpha channel only"
    [ovos-media](ovos-media.md) is the planned replacement for the legacy audio service. It is a
    proof of concept and has only prereleases.

| Key | Default | Description |
|---|---|---|
| `intents.ovos-ocp-pipeline-plugin.legacy` | `false` | Force the legacy audio-service bus API instead of OCP. |
| `intents.ovos-ocp-pipeline-plugin.min_score` | `40` | Minimum match confidence, 0-100, that a search result needs. Results below it are dropped. When the utterance names an installed OCP skill, the plugin does not filter the results: `min_score`, `filter_media`, `filter_SEI` and `playback_mode` have no effect. |
| `intents.ovos-ocp-pipeline-plugin.filter_media` | `true` | Drop results whose media type differs from the requested media type. Playlists are kept. A request with the generic media type is not filtered by media type. |
| `intents.ovos-ocp-pipeline-plugin.filter_SEI` | `true` | Drop results that need a stream extractor plugin which the player does not have. |
| `intents.ovos-ocp-pipeline-plugin.playback_mode` | `0` | Filter on search results: `0` sets no preference, `10` means audio only, `20` means video only. See the warning below. |
| `intents.ovos-ocp-pipeline-plugin.search_fallback` | `true` | When no OCP skill returns a result for the requested media type, search the OCP skills again with the generic media type. |

!!! warning "`playback_mode` values `10` and `20` act in reverse up to 1.6.7a2"
    With an OCP player, the stable `ovos-ocp-pipeline-plugin` 1.1.18 release and the alphas up to
    1.6.7a2 keep video results for `10` and audio results for `20`.

!!! warning "Alpha channel only"
    With an OCP player, `ovos-ocp-pipeline-plugin` 1.6.8a1 and later keep audio results for `10`
    and video results for `20`. A request for audio only keeps audio results, also with `20`.
    Without an OCP player, the plugin keeps only audio results for each value.

```jsonc
"Audio": {
  "native_sources": ["debug_cli", "audio", "mycroft-gui"],
  "default-backend": "mpv",
  "backends": {
    "OCP": {
      "type": "ovos_common_play",
      "preferred_audio_services": ["mpv", "vlc", "simple"],
      "active": true
    }
  }
}
```

| Key | Default | Description |
|---|---|---|
| `Audio.default-backend` | `"mpv"` | Audio backend used for playback. Do not set it to `"OCP"`: that name is valid only as a key under `backends`. |
| `Audio.backends.OCP.type` | `"ovos_common_play"` | Backend type of the OCP entry. Keep the shipped value. |
| `Audio.backends.OCP.preferred_audio_services` | `["mpv", "vlc", "simple"]` | Order in which OCP tries local media players. |
| `Audio.backends.OCP.active` | `true` | `ovos-audio` does not read it for the OCP entry. To disable classic OCP, set the top-level key `disable_ocp` to `true`. |

Source: the `intents.ovos-ocp-pipeline-plugin` and `Audio` sections of `mycroft.conf` in [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).

---

## 11. Skills

All of these live under the top-level `skills` key.

| Key | Default | Description |
|---|---|---|
| `skills.blacklisted_skills` | `["skill-ovos-stop.openvoiceos"]` | Skill IDs that never load, even if installed. The stop skill is blacklisted because stop handling is built into core. |
| `skills.fallbacks.fallback_mode` | `"accept_all"` | Which skills may act as a fallback handler: `accept_all`, `whitelist`, or `blacklist`. |
| `skills.fallbacks.fallback_whitelist` | `[]` | Skill IDs allowed as fallback handlers when `fallback_mode` is `whitelist`. |
| `skills.fallbacks.fallback_blacklist` | `[]` | Skill IDs excluded from fallback handling when `fallback_mode` is `blacklist`. |
| `skills.fallbacks.fallback_priorities` | `{}` | Per-skill-ID override of a skill's own default fallback priority. |
| `skills.converse.timeout` | `300` | Seconds a skill stays active for converse before it is deactivated, if the user does not interact with it. |
| `skills.get_response_timeout` | `20` | Seconds `get_response` waits for an answer in one listening window. Listener recording events restart the wait. The shipped `mycroft.conf` does not set this key. |
| `skills.converse.converse_mode` | `"accept_all"` | Which skills may take part in converse: `accept_all`, `whitelist`, or `blacklist`. |
| `skills.converse.converse_whitelist` | `[]` | Skill IDs allowed to converse when `converse_mode` is `whitelist`. |
| `skills.converse.converse_blacklist` | `[]` | Skill IDs excluded from converse when `converse_mode` is `blacklist`. |
| `skills.converse.converse_activation` | `"accept_all"` | How a skill may activate itself: `accept_all`, `priority`, `whitelist`, or `blacklist`. |
| `skills.converse.max_activations` | `-1` | Limit on activation requests for one skill in a row. `-1` means no limit. `0` refuses every request. A value `N` above 0 allows `N + 1` requests. There is no time window: the count returns to 0 only when a deactivation request deactivates the skill. |
| `skills.converse.converse_priorities` | `{}` | Priority per skill ID for the `priority` mode. A skill without an entry has 50. A skill cannot activate itself while a skill with a higher priority is active. |
| `skills.converse.skill_timeouts` | `{}` | Per-skill-ID override of `timeout`. |
| `skills.converse.skill_activations` | `{}` | Per-skill-ID override of `max_activations`. The stable `ovos-core` 2.1.1 release ignores an entry of `0` and uses `max_activations`. |
| `skills.converse.cross_activation` | `true` | If `true`, any skill may activate any other skill, not only itself. |
| `skills.converse.cross_deactivation` | `true` | **Unused**: nothing in `ovos-core` reads this key (the shipped `mycroft.conf` comment says skill deactivation is not implemented); in practice cross-skill *deactivation* permission is gated by the same `cross_activation` flag above. |

!!! warning "Alpha channel only"
    `ovos-bus-client` 2.11.33a1 and later read `skills.converse.response_timeout` (default `300`).
    It is the number of seconds the response window of a skill stays open
    (`Session.response_mode`). After this time, the next utterance is matched normally. The
    shipped `mycroft.conf` does not set this key. A top-level `converse.response_timeout` key has
    no effect. The stable `ovos-bus-client` 1.5.0 release does not read the key.

See [Converse Pipeline](converse-pipeline.md).

Source: the `skills` section of `mycroft.conf` in [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).

---

## 12. Session

| Key | Default | Description |
|---|---|---|
| `session.ttl` | `-1` | Idle time, in seconds, after which `ovos-core` resets the default session (the local device). The reset happens when the next utterance arrives. `-1` disables the reset. `ovos-core` does not expire remote sessions. See [Session](session.md). |

!!! warning "Alpha channel only"
    `session.ttl` has no effect in `ovos-core` 3.8.1a1: the default session does not expire.

Source: the `session` section of `mycroft.conf` in [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config).

---

## 13. Personas / Agents

The shipped `mycroft.conf` has no `persona` key and no default persona values. `PersonaService`, from [ovos-persona](https://github.com/OpenVoiceOS/ovos-persona), reads its settings (`personas_path`, `persona_blacklist`) from `intents.ovos-persona-pipeline-plugin` in `mycroft.conf`. When that section is absent or empty, it reads `intents.persona`. See [Personas](personas.md) for that service's settings and file location.

---

## All Keys

The curated sections above cover the settings you're most likely to touch. `mycroft.conf`
has many more keys than that, most of them defaults you never need to change.

**See [All Configuration Keys](config-all-keys.md) for the full, auto-generated table of
every key in the shipped `mycroft.conf`, with defaults and descriptions where available.**

---
**Read next:** [All Configuration Keys](config-all-keys.md) · [Locations](locations-ref.md) · [Configuration Overview](config.md)
**Related:** [Bus Events Reference](bus-events.md) · [Intent Service](intent-service.md) · [Audio Service](audio-service.md)
