# Skill Cookbook

<!-- agent-hint
covers: an index of the skill recipes and of the official skills and plugins that use each pattern
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/media_provider.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-skill-alerts:util/alert_manager.py, OpenVoiceOS/ovos-skill-camera:__init__.py, OpenVoiceOS/ovos-skill-count:ovos_skill_count/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-structure.md
-->

!!! abstract "In a nutshell"
    The rest of this manual documents individual building blocks (settings, scheduling, playback, a GUI) one at a time. The cookbook shows them **combined**, the way a real skill uses them. Each recipe covers one common job. Start here if you know what `schedule_event` or `get_response` does and want to see it next to the other code that it needs. The plain `OVOSSkill` recipes are easy to follow after [Your First Skill](first-skill.md). The conversational and game recipes use other [skill classes](skill-classes.md). The MQTT recipe also needs an MQTT broker and the `paho-mqtt` package.

Each recipe is a **complete module** (or a clearly-marked excerpt of one), with notes on the moving parts and links to the reference page that documents each API. The skill classes come from [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). The recipes also use [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) and [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils).

!!! note "Scaffolding not shown"
    The skill recipes do not show the packaging files. For `pyproject.toml` and the `opm.skill` entry point, see [Packaging and Distribution](skill-structure.md#packaging-and-distribution). The intent and vocabulary files (`.intent`, `.voc`) that the recipes use are in `locale/<lang>/`.

## Recipe index

| # | Recipe | Base class | Teaches |
|---|--------|-----------|---------|
| 1 | [Reminder with restart persistence](recipe-reminder-persistence.md) | `OVOSSkill` | `schedule_event`, `settings` restart survival |
| 2 | [Configurable + reactive settings](recipe-reactive-settings.md) | `OVOSSkill` | `settings_change_callback`, `settingsmeta.yaml` |
| 3 | [Safe external API call](recipe-safe-api-call.md) | `OVOSSkill` | `runtime_requirements`, `file_system` cache |
| 4 | [Multi-turn conversation](recipe-multi-turn-conversation.md) | `ConversationalSkill` | `get_response`, `converse`, `activate` |
| 5 | [Local media playlist](recipe-local-media-playlist.md) | [`MediaProvider`](ocp-pipeline.md#mediaprovider-plugins) | `search`, `Release`/`Work` |
| 6 | [GUI + voice together](recipe-gui-plus-voice.md) | `OVOSSkill` | `self.gui`, `show_page` |
| 7 | [Fallback to an LLM solver](recipe-llm-fallback.md) | `FallbackSkill` | `register_fallback`, `QuestionSolver` |
| 8 | [Ambient bus-event behavior](recipe-ambient-bus-events.md) | `OVOSSkill` | `add_event`, `ovos.listener.record.*`, `ovos.audio.output.*` |
| 9 | [Converse-driven game loop](recipe-conversational-game.md) | `ConversationalGameSkill` | `on_play_game`, `on_game_command`, `converse` |
| 10 | [Validated slot collection](recipe-validated-get-response.md) | `OVOSSkill` | `get_response(validator=..., on_fail=..., num_retries=...)` |
| 11 | [Control an external device (MQTT)](recipe-mqtt-device-control.md) | `OVOSSkill` | `paho.mqtt.client.Client`, `connect_async`, `publish`, `disconnect` |
| 12 | [A skill with a settings UI](recipe-settings-ui.md) | `OVOSSkill` | `settingsmeta.json`, `ovos-skill-config-tool`, `settings_change_callback` |

!!! warning "Alpha channel only"
    MediaProvider plugins need prerelease packages of [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) and [`ovos-ocp-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin). A stable install has no MediaProvider support.
    Recipe 9 needs prerelease packages of [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) and [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core). With stable packages, the game gets no free-form input.
    The `ovos.*` topics of recipe 8 also need prerelease packages. A stable listener and a stable [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) emit only the `recognizer_loop:*` names. See [Release Channels](release-channels.md).

## Learn from the official skills

Many patterns in this cookbook also run in an installable skill or plugin. Read the source when you need to see the package files, locale files and edge cases that this cookbook leaves out.

| Pattern | Official skill or plugin |
|---|---|
| `ConversationalSkill`, scheduled events and its own persistent alert store | [`ovos-skill-alerts`](https://github.com/OpenVoiceOS/ovos-skill-alerts) |
| Media catalog as a [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins) | [`ovos-media-provider-somafm`](https://github.com/OpenVoiceOS/ovos-media-provider-somafm) |
| `FallbackSkill` + `@common_query` | [`ovos-skill-wolfie`](https://github.com/OpenVoiceOS/ovos-skill-wolfie), [`ovos-skill-ddg`](https://github.com/OpenVoiceOS/ovos-skill-ddg), [`ovos-skill-wordnet`](https://github.com/OpenVoiceOS/ovos-skill-wordnet) |
| `@common_query` on a plain `OVOSSkill` | [`ovos-skill-wikipedia`](https://github.com/OpenVoiceOS/ovos-skill-wikipedia) |
| Minimal `converse` | [`ovos-skill-parrot`](https://github.com/OpenVoiceOS/ovos-skill-parrot) |
| GUI sequencing (`show_text` then `show_image`) | [`ovos-skill-camera`](https://github.com/OpenVoiceOS/ovos-skill-camera) |
| GUI ownership handoff (`gui.release()`) | [`ovos-skill-wallpapers`](https://github.com/OpenVoiceOS/ovos-skill-wallpapers) |
| Validated `get_response` slot collection | [`ovos-skill-mark1-ctrl`](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl) |
| Terminal fallback (priority 100) | [`ovos-skill-fallback-unknown`](https://github.com/OpenVoiceOS/ovos-skill-fallback-unknown) |
| Locale-correct number/date speech | [`ovos-skill-count`](https://github.com/OpenVoiceOS/ovos-skill-count), [`ovos-skill-date-time`](https://github.com/OpenVoiceOS/ovos-skill-date-time) |
| Simplest complete skill | [`ovos-skill-hello-world`](https://github.com/OpenVoiceOS/ovos-skill-hello-world) |

---
**Read next:** [Skill Structure](skill-structure.md) · [Intent Design](intents.md)
**Related:** [Your First Skill](first-skill.md) · [Test Your Skill](testing-your-skill.md) · [Skill Design Best Practices](skill-best-practices.md) · [OCP Skills](ocp-skills.md) · [MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins) · [Common Query Framework](common-query.md)
