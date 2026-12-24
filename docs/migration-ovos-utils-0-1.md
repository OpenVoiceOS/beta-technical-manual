# Migrating Off ovos-utils 0.1.0

<!-- agent-hint
covers: replacements for names that ovos-utils 0.1.0 removed
source: OpenVoiceOS/ovos-utils:ovos_utils/fakebus.py, OpenVoiceOS/ovos-utils:ovos_utils/events.py, OpenVoiceOS/ovos-utils:ovos_utils/messagebus.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/__init__.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-gui-api-client:ovos_gui_api_client/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/skills.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/migration-ovos-utils-0-1.md
see: updating-skills.md
-->

!!! abstract "In a nutshell"
    Code that imports Mycroft-era helpers from `ovos_utils`, as the `0.0.x`
    releases provide them, is affected.
    [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) `0.1.0` removed
    most of these helpers. Move each import to its new home with the table
    below.

### What ovos-utils 0.1.0 removed

`ovos-utils` `0.1.0` removed most of the Mycroft-era helpers from the package.
These include messagebus, configuration, intent, skill and sound helpers. The
`0.1.0` alphas from `0.1.0a3` on do not have them. `ovos-utils` `0.0.38` logs a
deprecation warning for most of these names. If your code imports from
`ovos_utils` and targets a `0.0.x` release, compare it with this table.

| Old symbol (`ovos_utils.*`) | New home |
|---|---|
| `messagebus.get_message_lang`, `.get_websocket`, `.get_mycroft_bus`, `.send_message`, `.wait_for_reply`, `.decode_binary_message` | `ovos_bus_client.util.*` |
| `messagebus.listen_for_message`, `.listen_once_for_message`, `.send_binary_data_message`, `.send_binary_file_message` | `ovos_bus_client.util.*` |
| `messagebus.dig_for_message`, `.FakeMessage`, `.FakeBus` | `ovos_utils.fakebus` |
| `messagebus.Message` | `ovos_bus_client.message.Message` (`ovos_utils.fakebus.Message` is a deprecated alias) |
| `messagebus.EventContainer`, `.create_wrapper`, `.get_handler_name` | `ovos_utils.events` |
| `messagebus.merge_dict` | `ovos_utils.json_helper.merge_dict` |
| `messagebus.BusService`, `.BusFeedProvider`, `.BusQuery`, `.BusFeedConsumer` | removed, no replacement |
| `enclosure.api.EnclosureAPI` | `ovos_gui_api_client.EnclosureAPI`, from [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client). In a skill, use `self.enclosure` |
| `enclosure.mark1.*` (Mark1 eyes, faceplate, animations) | `ovos_mark1.eyes` and `ovos_mark1.faceplate`, from [ovos-mark1-utils](https://github.com/OpenVoiceOS/ovos-mark1-utils) (see [Mark 1](mark1.md)). On the device, [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) handles the `enclosure.*` messages |
| `configuration.*` (`get_default_lang`, `find_user_config`, `read_mycroft_config`, ...) | `ovos_config.Configuration()` (replaces `read_mycroft_config`), `ovos_config.config` (`update_mycroft_config`), `ovos_config.locations`, `ovos_config.locale`, `ovos_config.meta` (`get_ovos_config`, `get_xdg_base`, `set_xdg_base`, `get_config_filename`, `set_config_filename`, `set_default_config`), `ovos_config.models` (`LocalConf`) (see [Configuration](config.md)) |
| `fingerprinting.*` (`detect_platform`, `is_mycroft_core`, ...) | removed, no direct successor |
| `intents.IntentServiceInterface`, `.Intent`, `.IntentBuilder` | `ovos_workshop.intents` |
| `intents.IntentQueryApi` | removed, no replacement |
| `intents.converse.ConverseTracker` | removed, no replacement |
| `intents.layers.IntentLayers` | `ovos_workshop.decorators.layers.IntentLayers` |
| `ovos_service_api.OVOSApiService` | removed, no replacement. OpenVoiceOS has no backend service (see [Deprecated repositories](deprecated-repos.md)) |
| `skills.blacklist_skill`, `.whitelist_skill` | `ovos_workshop.permissions.*` |
| `skills.get_skills_folder` | `ovos_plugin_manager.skills.get_default_skills_directory` |
| `skills.get_installed_skills` | `ovos_plugin_manager.skills.get_installed_skill_ids` |
| `skills.api.SkillApi` | `ovos_workshop.skills.api.SkillApi` |
| `skills.audioservice.AudioServiceInterface` | `ovos_bus_client.apis.ocp.OCPInterface`. In a skill, use `self.audio_service` |
| `skills.locations.*` | `ovos_plugin_manager.skills` |
| `skills.settings.settings2meta`, `.PrivateSettings` | `ovos_workshop.settings` |
| `skills.settings.*`, other names (backend upload, folder-local settings) | removed, no replacement |
| `sound.play_acknowledge_sound`, `.play_listening_sound`, `.play_end_listening_sound`, `.play_error_sound`, `.play_wav`, `.play_mp3`, `.play_ogg` | emit the bus message `mycroft.audio.play_sound` with `{"uri": path}`. The function `ovos_utils.sound.play_audio` stays |
| `sound.is_speaking`, `.wait_while_speaking` | `SessionManager.is_speaking` and `.wait_while_speaking`, in `ovos_bus_client.session` |
| `sound.record` | [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener) in [recording mode](speech-service.md). Emit `recognizer_loop:state.set` with `{"state": "recording", "recording_name": name}`. Emit `recognizer_loop:record_stop` to stop |
| `sound.alsa.AlsaControl` | `ovos_PHAL_plugin_alsa.AlsaControl`, from [ovos-PHAL-plugin-alsa](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-alsa). To change the volume from a skill or a service, send the `mycroft.volume.*` bus messages |
| `sound.pulse.PulseAudio` | `ovos_PHAL_plugin_pulseaudio.PulseAudio`, from [ovos-PHAL-plugin-pulseaudio](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-pulseaudio) |
| `gui.GUIInterface` | `ovos_bus_client.apis.gui.GUIInterface`, which has `show_page`, `show_pages` and `ui_directories`. `ovos_gui_api_client.GUIInterface` shows page templates only: it has no `show_page` method and no `ui_directories` argument. In a skill, use `self.gui` |
| `gui.GUIWidgets`, `.extend_about_data` | `ovos_bus_client.apis.gui` |
| `gui.GUITracker`, `.GUIPlaybackStatus` | removed, no replacement |
| `resolve_resource_file`, `resolve_ovos_resource_file` (from the `ovos_utils` root) | `ovos_utils.file_utils` |
| `get_ip`, `get_external_ip`, `is_connected`, `is_connected_dns`, `is_connected_http` (from the `ovos_utils` root) | `ovos_utils.network_utils` |

Repositories for the import paths in the table:
[ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client) ·
[ovos-config](https://github.com/OpenVoiceOS/ovos-config) ·
[ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) ·
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)

!!! warning "Alpha channel only"
    The specification name of the play-sound topic is `ovos.audio.play_sound`.
    A prerelease `ovos-bus-client` bridges this name and
    `mycroft.audio.play_sound` (see
    [Bus namespace migration](bus-namespace-migration.md)). On a stable
    install, use `mycroft.audio.play_sound`.

Migration action:

Old code, for a `0.0.x` release. These imports fail on `0.1.0` and later. The
`ovos_utils.messagebus` module exists, but it does not export these two
functions:

<!-- docs-check: skip-next -->
```python
from ovos_utils.messagebus import get_mycroft_bus, wait_for_reply
from ovos_utils.configuration import read_mycroft_config
from ovos_utils.skills import blacklist_skill
```

New, `0.1.0` and later:

```python
from ovos_bus_client.util import get_mycroft_bus, wait_for_reply
from ovos_config import Configuration  # config = Configuration(), replaces read_mycroft_config()
from ovos_workshop.permissions import blacklist_skill
```

Lifecycle:

| Phase | Version | Notes |
|---|---|---|
| Deprecated, the old names work | `0.0.38` | Most old names log a deprecation warning that names the replacement |
| Removed | `0.1.0a3` and later (first stable release: `0.1.0`) | The package does not have the old names, except the `messagebus` re-exports below |

`ovos_utils.messagebus` is a deprecated module. It re-exports
`dig_for_message`, `Message`, `FakeMessage` and `FakeBus` from
`ovos_utils.fakebus`. From `0.5.2` on, it warns on import. `ovos-utils` `0.5.1`
does not have this module. The module does not export `get_mycroft_bus` or
`wait_for_reply`. Import those from `ovos_bus_client.util`.

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [For Skill Maintainers](updating-skills.md) · [For Plugin Maintainers](updating-plugins.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md) · [Migrating OCP Config to ovos-media](migration-ocp-to-media.md)
