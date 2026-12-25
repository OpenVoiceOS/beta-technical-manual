# Updating a Device or Fleet From Older OVOS (Config Changes)

<!-- agent-hint
covers: config changes for an operator who upgrades a device or fleet
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-config:ovos_config/locations.py, OpenVoiceOS/ovos-config:ovos_config/models.py, OpenVoiceOS/ovos-config:ovos_config/meta.py, OpenVoiceOS/ovos-config:ovos_config/locale.py, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-audio:ovos_audio/utils.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-media:ovos_media/bus/api.py, OpenVoiceOS/ovos-media:ovos_media/utils.py, OpenVoiceOS/ovos-skill-boot-finished:__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-from-older-ovos.md
-->

## In a nutshell

Operators of an OVOS device or fleet use these entries to
track config-only changes: renamed keys, changed defaults, and removed
blocks in `mycroft.conf` and `ovos.conf`. The
[ovos-config](https://github.com/OpenVoiceOS/ovos-config) package loads `mycroft.conf`.
Entries are in date order: start at the version you run and read forward to your
target version. For the Big-ticket migrations (the changes with the widest blast
radius, including the [ovos-config 2.0.0 pipeline renames](migration-config-2-0.md)), see
[Updating from Older OVOS](updating-from-older-ovos.md#big-ticket-migrations).

## If you operate a device or fleet (config changes)

### `mimic3` removed as the default TTS fallback

The default `tts.fallback_module` value `"ovos-tts-plugin-mimic3-server"`
and its settings block were removed from the shipped `mycroft.conf`.

- Migration: set `tts.fallback_module` and the settings block explicitly
  in your own config if a fallback [TTS](tts-plugins.md) is still wanted (mimic3 itself is
  deprecated upstream).

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `bc9be86` | |
| Deprecated but functional | none | |
| Dropped | `bc9be86` (2023-11-05) | (ovos-config `bc9be86`, #81) |

[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio)'s matching default change
(`tts.fallback_module` `"mimic"` → `""`) landed separately in `c47e596` (2024-01-26).

### `mycroft.conf` does not probe a mycroft-core install

`ovos_config/locations.py::find_default_config()` does not search for a
mycroft-core installation. The DEFAULT layer is the bundled
`ovos_config/mycroft.conf`, unless the `OVOS_DEFAULT_CONFIG` environment
variable names another file.

- Migration: put overrides in SYSTEM/USER [config](config.md) layers
  (`/etc/mycroft/mycroft.conf`, `~/.config/mycroft/mycroft.conf`) instead
  of relying on a legacy mycroft-core file being picked up.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `0b16d46` | |
| Deprecated but functional | none | |
| Dropped | `0.0.12` (2023-12-28) | (ovos-config `0b16d46`, #90) |

### MPRIS and lang-detect defaults changed

Three unrelated default-value changes landed in one `mycroft.conf` update:
`duck_while_listening` removed entirely (documented an unimplemented
feature), the default language-detection plugin switched to a
public-server-based one, and `mpris` under `Audio.backends.OCP` was
disabled by default.

- Migration: if you want MPRIS, set `"disable_mpris": false` under `Audio.backends.OCP`.
- Migration: for language detection without a public server, set
  `language.detection_module` to one of the offline detect plugins in
  [translation plugins](translation-plugins.md). The previous default was
  `"ovos-lang-detect-ngram-lm"`, from the `ovos-classifiers` package, which has only
  prereleases on PyPI.

!!! warning "Alpha channel only"
    The `ovos-media` service uses the key `media.enable_mpris` instead (default `true`):
    see [OCP → ovos-media config split](migration-ocp-to-media.md).

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `bff2d72` | |
| Deprecated but functional | none | |
| Dropped | `bff2d72` (2024-02-26), dropped/changed | (ovos-config `bff2d72`, #112) |

### Listener defaults changed (instant_listen, remove_silence, mic backend)

`listener.instant_listen` and `listener.remove_silence` flipped to enabled
by default (`54a0844`, #133, 2024-06-11). The default microphone module
was reverted from an interim `sounddevice`-family default back to `alsa`
once OPM plugin-fallback support made the missing-ALSA case safe
(`0bbec90`, #155, 2024-09-15).

- Migration: set `listener.instant_listen: false` and
  `listener.remove_silence: false` to restore old timing/silence behavior.
- Migration: if ALSA is unavailable on your host, you can set another plugin in
  `listener.microphone.module`. When the ALSA plugin fails to load, the plugin
  manager (OPM) uses its `fallback_module`, `ovos-microphone-plugin-sounddevice`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | default-value changes, not deprecate-then-drop | |
| Deprecated but functional | n/a | |
| Dropped | `54a0844` (2024-06-11), `0bbec90` (2024-09-15) | |

### Distribution config layer added, precedence order changed

`get_config_locations()` has a `distribution=True` parameter for one layer,
`/usr/share/<base_folder>/<config_filename>`, between DEFAULT and SYSTEM.

- Migration: distribution packagers install overwrite-safe defaults in the
  DISTRIBUTION path, `/usr/share/mycroft/mycroft.conf`.
- In a stable install, [config](config.md) precedence, from lowest to highest, is:
  bundled DEFAULT < web cache (`~/.config/mycroft/web_cache.json`) < DISTRIBUTION <
  SYSTEM (`/etc/mycroft/mycroft.conf`) < USER (`~/.config/mycroft/mycroft.conf`) <
  XDG system (`/etc/xdg/mycroft/mycroft.conf`) < runtime patches.
- OVOS does not load `~/.mycroft/mycroft.conf`.

!!! warning "Alpha channel only"
    From ovos-config `3.0.0a1`, precedence, from lowest to highest, is: bundled
    DEFAULT < DISTRIBUTION < SYSTEM < assistant (`~/.config/mycroft/runtime.conf`) <
    XDG system (`/etc/xdg/mycroft/mycroft.conf`) < USER < runtime patches. OVOS loads
    no web cache layer.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | additive, not a removal | |
| Deprecated but functional | n/a | |
| Added | `3781f01` (2024-06-22) | (ovos-config `3781f01`, #128) |

### `ovos.conf` deprecated in favor of environment variables

The separate `ovos.conf` file set `base_folder`, `config_filename` and
`default_config_path`. It was a JSON file with comments, read from
`/usr/share/OpenVoiceOS/`, `/etc/OpenVoiceOS/`, `/etc/mycroft/` and the XDG
`OpenVoiceOS` config directories. `ovos_config` does not read these values from the
file. Set them with environment variables.

- Migration: replace the `ovos.conf` keys `base_folder`, `config_filename` and
  `default_config_path` with `OVOS_CONFIG_BASE_FOLDER`, `OVOS_CONFIG_FILENAME` and
  `OVOS_DEFAULT_CONFIG`. `ovos_config/meta.py` reads all three: the first two since
  `e93533c` (#47), the third since `6ba27bc` (#54).
- The `module_overrides` and `submodule_mappings` keys have no replacement. Set the
  variables in the environment of each process.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `76d9310` | |
| Deprecated but functional | none | |
| Dropped | `0.0.13a27` (2024-08-16) | (ovos-config `76d9310`, #138) |

### `ready` settings block removed

The `ready_settings` key (default `["skills"]`) was removed from the shipped
`mycroft.conf`.

- Migration: set `ready_settings` in the skill settings of
  [ovos-skill-boot-finished](https://github.com/OpenVoiceOS/ovos-skill-boot-finished),
  which emits `mycroft.ready`. The skill does not read this key from `mycroft.conf`.
  Without the setting, it waits for `ovos-core` and each installed skill. See
  [`ready_settings`](skill-runtime-requirements.md#ready_settings).

!!! warning "Alpha channel only"
    The default list of `ovos-skill-boot-finished` 0.9.5a1 and later does not have the skills in
    `skills.blacklisted_skills`.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `94f2348` | |
| Deprecated but functional | none | |
| Dropped | `94f2348` (2024-10-15) | (ovos-config `94f2348`, #166) |

On the [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) side, the matching
`SkillManager.is_device_ready()`/`check_services_ready()`/`handle_check_device_readiness()`
methods (deprecated in `ee97d74aba`, #554, first in `0.2.2a1`) were removed outright
in `62024dbf98` (#690, 2025-06-10, first stable `2.1.0`).

### Backend/microservices config block removed

Removed entirely from `mycroft.conf` and `ovos_config/models.py`:

- `opt_in` top-level telemetry key.
- `skills.upload_skill_manifest`, `skills.sync2way`, `skills.autogen_meta`.
- The entire `server` section (`backend_type`, `url`, `version`, `update`,
  `metrics`, `sync_skill_settings`).
- The entire `microservices` section (`wolfram_provider`,
  `weather_provider`, `geolocation_provider`, `wolfram_key`, `owm_key`,
  `email.*`).
- `protected_keys.remote` shrunk to drop the corresponding keys.

- Migration: configure each provider where it is used.
  [ovos-skill-weather](https://github.com/OpenVoiceOS/ovos-skill-weather) uses
  Open-Meteo and needs no key.
- For geolocation, use
  [ovos-PHAL-plugin-ipgeo](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-ipgeo) or set
  `location` in your user config. `opt_in` telemetry has no replacement key.

!!! warning "Alpha channel only"
    Wolfram Alpha needs an `appid`. Set it in the settings of
    [ovos-skill-wolfie](https://github.com/OpenVoiceOS/ovos-skill-wolfie) or in the
    config of [ovos-wolfram-alpha-plugin](https://github.com/OpenVoiceOS/ovos-wolfram-alpha-plugin).
    The stable ovos-skill-wolfie uses `ovos-wolfram-alpha-solver` and not this plugin.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `0a7a060` | |
| Deprecated but functional | none for the config keys | the `ovos_config/models.py` helpers `is_remote_list`, `translate_remote` and `translate_list` logged a deprecation warning from `a984c11` (#35) |
| Dropped | `0a7a060` (2024-11-19) | (ovos-config `0a7a060`, #183) |

This mirrors `ovos-core`'s own `mycroft.api`/`DeviceApi` deprecation
toward `ovos-backend-client` (`ee9a14cb23`, 2022-10-04) and the full
removal of the `mycroft` compat package including Selene API support
(`2a10fa9c1c`, #439, 2025-03-04, first stable release `1.1.0`).

### `padatious_medium` dropped from default pipeline, later reinstated

The shipped default pipeline of a stable install does not have this stage.

- Migration: on a stable install, if you want the stage, add
  `ovos-padatious-pipeline-plugin-medium` to `intents.pipeline` in your user config
  (see [Pipelines Overview](pipelines-overview.md) and the
  [Padatious pipeline](padatious-pipeline.md) page).

!!! warning "Alpha channel only"
    From ovos-config `2.3.9a1` (`4d52513`, #289), the shipped default pipeline has
    `ovos-padatious-pipeline-plugin-medium`, so out-of-list entity-slot matches fire
    again by default. No action is necessary.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `b08b7b8` | |
| Dropped | `b08b7b8` (2025-02-28, tag `1.0.2`) | (ovos-config `b08b7b8`, #200; maintainers' note at the time: "it is always wrong in benchmarks") |
| Reinstated | `4d52513` (first tag `2.3.9a1`, alpha channel) | (ovos-config `4d52513`, #289) |

### `native_sources` config key replaced by session-based routing

`ovos-audio`'s `native_sources` allowlist (gating playback-control bus
messages by `message.context["destination"]`) was replaced by
`@require_default_session()`, gating on
`message.context["session"]["session_id"] == "default"` instead.

- Migration: remove the `native_sources` argument from code that creates the
  `ovos-audio` `AudioService`. `ovos-audio` does not read `Audio.native_sources`.
- If you changed `Audio.native_sources`, keep the key in your config.
  [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) reads it.
  It ignores a listen request (`mycroft.mic.listen`) whose `context.destination` is
  not in the list.
- For playback-control messages, omit `context.session` (it defaults to `"default"`)
  or set `session_id: "default"`. See [Session](session.md) for how `session_id`
  scoping works.

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Active | before `01499ee` | |
| Deprecated but functional | n/a | the `require_default_session` decorator arrived in `01499ee`, the same commit that dropped this feature |
| Dropped | `01499ee` (2025-03-06) | (ovos-audio `01499ee`, #121) |

!!! warning "Alpha channel only"
    [`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) applies the same session
    gate. Its config key is `media.validate_source` (bool, default `true`, from
    `4601792`, #58, 2026-06-26).

    Keep the default `true` on a server where `ovos-media` runs beside `ovos-core`. With
    `false` there, a satellite request starts playback on the server. An `ovos-media`
    daemon that `hivemind-core` exposes to its clients must act on client sessions.
    [hivemind-media-player](https://github.com/JarbasHiveMind/hivemind-media-player)
    is such a daemon: it is an agent plugin of `hivemind-core`, and it starts its embedded
    `ovos-media` with `validate_source=False` in code, so the config key has no effect
    there. `hivemind-core` gives each non-admin client the session id
    `<namespace>:<session_id>`, so such a daemon never receives the `default` session
    from a non-admin client. See the
    [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/).

    A `gated` flag in the registration table of `ovos_media/bus/api.py` marks the topics
    that only the `default` session can trigger while `media.validate_source` is `true`.
    `ovos-media` checks the session of those topics with `is_default_session()`
    (`ovos_media/utils.py`) before dispatch (`72f6088`, #160, `2.0.0a3`). `mycroft.stop`
    is not gated: a stop from any session stops playback. See
    [ovos-media: HiveMind multi-session gating](ovos-media.md#hivemind-multi-session-gating).

### VAD gate before the wake word enabled by default

A stable install does not set `listener.vad_pre_wake_enabled`, so the gate is off.

!!! warning "Alpha channel only"
    The shipped config sets `listener.vad_pre_wake_enabled` to `true`. The listener
    checks for the wake word only when voice activity detection (VAD) detects speech.

    - Migration: if the device misses a quiet wake word, set
      `listener.vad_pre_wake_enabled` to `false`.

    Lifecycle:

    | Phase | Version | Notes |
    |---|---|---|
    | Added | `2.1.4a2` (2025-11-05) | (ovos-config `8cfb043`, #251) |

### phoonnx becomes the default offline TTS in autoconfigure

A stable install recommends a plugin for each language, for example
`ovos-tts-plugin-piper` for the male voices of `en-US` and `pt-PT`.

!!! warning "Alpha channel only"
    Every `offline_male`/`offline_female` TTS recommendation in the
    autoconfigure "recommends" registry resolves to `ovos-tts-plugin-phoonnx`
    ([phoonnx](https://github.com/TigreGotico/phoonnx)).

    `ovos-config autoconfigure` uses these files when you pass `--male` or `--female`,
    except with `--online` alone. An upgrade does not change an existing user config.

    - Migration: to use a different plugin, set it under `tts.module` in
      `mycroft.conf` (see [TTS plugins](tts-plugins.md) and
      [Config Reference](config-reference.md)). Phoonnx requires its own model/voice
      availability per language.

    Lifecycle:

    | Phase | Version | Notes |
    |---|---|---|
    | Active | n/a | registry default change, not a removal |
    | Deprecated but functional | n/a | |
    | Dropped | landed `2a5bc3f` (2026-06-23) | (ovos-config `2a5bc3f`, #272) |

### `ovos_config.locale` helpers marked for removal

A stable install does not emit these warnings.

!!! warning "Alpha channel only"
    These functions in `ovos_config/locale.py` emit `DeprecationWarning`:
    `get_full_lang_code`, `get_primary_lang_code`, `get_default_lang`,
    `set_default_lang`, `get_default_tz`, `set_default_tz`, `load_languages`,
    `load_language`, `setup_locale` and `set_default_lf_lang`. Their signatures are the
    same as in a stable install.

    `get_primary_lang_code` and `get_default_lang` read the configuration on each call.
    `set_default_tz`, `load_languages`, `load_language` and `set_default_lf_lang`
    change nothing.

    - Migration: read the language with `ovos_config.Configuration().get("lang")`.
      Read the time zone with `ovos_config.locale.get_config_tz()`.
    - Migration: remove calls to `load_languages`, `load_language` and
      `set_default_lf_lang`.

    Lifecycle:

    | Phase | Version | Notes |
    |---|---|---|
    | Active | before `087a112` | |
    | Deprecated but functional | from `087a112` (2026-07-24) | |
    | Dropped | not set | the decorators name version `1.0.0`, which is older than the releases that carry the warning (ovos-config `087a112`, #253) |

### User config wins over `/etc/xdg`

In a stable install, `/etc/xdg/mycroft/mycroft.conf` overrides
`~/.config/mycroft/mycroft.conf`.

!!! warning "Alpha channel only"
    `~/.config/mycroft/mycroft.conf` overrides `/etc/xdg/mycroft/mycroft.conf`.

    - Migration: if you used `/etc/xdg/mycroft/mycroft.conf` to force a setting, put
      the value in `/etc/mycroft/mycroft.conf`. In the same file, list the key in
      `system.protected_keys.user` and in `system.protected_keys.assistant`. The second
      list stops `runtime.conf` from overriding the value. See
      [Protected Keys](config.md#protected-keys-and-system-restrictions).

    Lifecycle:

    | Phase | Version | Notes |
    |---|---|---|
    | Changed | `2.3.8a2` (2026-08-02) | (ovos-config `9cf2138`, #284) |

### Remote configuration removed, `runtime.conf` added

A stable install loads a remote config layer from `~/.config/mycroft/web_cache.json`.

!!! warning "Alpha channel only"
    OVOS loads no remote configuration. Skills and plugins write their runtime changes
    to `~/.config/mycroft/runtime.conf`, below the user config.

    - Migration: remove `system.disable_remote_config` and
      `system.protected_keys.remote`. They have no effect.
    - Migration: to stop `runtime.conf` from overriding a setting, list the key in
      `system.protected_keys.assistant` in the system config.
    - OVOS merges an existing `web_cache.json` into `runtime.conf` once. Then it renames
      the file to `web_cache.json.migrated`. See
      [Protected Keys](config.md#protected-keys-and-system-restrictions).

    Lifecycle:

    | Phase | Version | Notes |
    |---|---|---|
    | Active | before `3.0.0a1` | |
    | Deprecated but functional | none | |
    | Dropped | `3.0.0a1`, completed in `3.0.1a1` (2026-08-31) | (ovos-config `5a7d1a3`, #194; `ba8103e`, #303) |

---

**Read next:** [Version-Compatible Skills & Plugins](version-compat-guide.md)
**Related:** [Updating from Older OVOS](updating-from-older-ovos.md) · [Production Operations](production-operations.md) · [OCP → ovos-media config split](migration-ocp-to-media.md) · [Audio-transformer chain-order flip](migration-audio-transformer-order.md)
