# OVOSSkill

<!-- agent-hint
covers: the OVOSSkill base class: properties, speaking, intent registration, context, scheduling, runtime requirements and the bus events that each skill handles
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/events.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/scheduler.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/util/scheduled_events/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-classes.md
-->

!!! abstract "In a nutshell"
    A "skill" is an add-on that teaches your voice assistant to do one new thing, like telling the weather or setting a timer. Every skill is built on top of a shared starter kit called `OVOSSkill`, which quietly handles the housekeeping: starting up, listening for commands, speaking replies, remembering settings, and shutting down. The reference below covers that starter kit and its methods. New to all this? Start with [Skill Classes](skill-classes.md) or the [Glossary](glossary.md).

**Module:** `ovos_workshop.skills.ovos.OVOSSkill`

`OVOSSkill` is the base class in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) that all OVOS skills inherit from. It handles startup, intent registration, resource loading, settings, event management, GUI, and shutdown.

!!! note "Constructor, lifecycle, and startup/shutdown sequence"
    The constructor signature, the lifecycle methods to override (`initialize()`, `stop()`,
    `shutdown()`, etc.), and the full startup/shutdown sequence are documented once, on
    [Skill Classes](skill-classes.md#ovosskill). The sections below cover `OVOSSkill`'s remaining
    surface: properties, speaking, user input, scheduling, `SkillApi`, and the bus events it
    handles.

## Key Properties

### Language, location and unit preferences

`core_lang`, `secondary_langs` and `native_langs` come from the configuration. `lang` follows the message that the skill handles. The other properties come from the current Session.

| Property | Type | Description |
|---|---|---|
| `lang` | `str` | BCP-47 language of the current request |
| `core_lang` | `str` | Default configured language |
| `secondary_langs` | `list` | Configured secondary languages, standardized, each once, without `core_lang` |
| `native_langs` | `list` | `core_lang` + `secondary_langs`, in no fixed order |
| `location` | `dict` | Location preferences |
| `location_pretty` | `str` | City name |
| `location_timezone` | `str` | Timezone code |
| `system_unit` | `str` | `"metric"` or `"imperial"` |
| `date_format` | `str` | `"DMY"`, `"MDY"`, or `"YMD"` |
| `time_format` | `str` | `"half"` or `"full"` |

### Infrastructure

| Property | Type | Description |
|---|---|---|
| `settings` | `JsonStorage` | Persistent skill settings |
| `bus` | `MessageBusClient` | [messagebus](bus-service.md) connection |
| `gui` | `SkillGUI` | [GUI interface](skill-gui.md) |
| `enclosure` | `EnclosureAPI` | [Mark 1 faceplate](mark1.md) interface |
| `file_system` | `FileSystemAccess` | [Managed local file access](skill-filesystem.md) |
| `resources` | `SkillResources` | [Resource files](resource-files.md) for `self.lang` |
| `dialog_renderer` | `MustacheDialogRenderer` | Render dialog templates |
| `event_scheduler` | `EventSchedulerInterface` | Schedule future bus events |
| `intent_service` | `IntentServiceInterface` | Register/manage intents |
| `intent_layers` | `IntentLayers` | Manage intent layer sets |
| `audio_service` | `OCPInterface` | Control audio/[OCP](ocp-pipeline.md) playback |
| `translator` | `LanguageTranslator` | Language translation plugin (lazy init) |
| `lang_detector` | `LanguageDetector` | Language detection plugin (lazy init) |
| `is_fully_initialized` | `bool` | True after `_startup` completes |
| `reload_skill` | `bool` | Set to `False` to prevent hot-reload |

## Speaking

```python
self.speak("Hello world")
self.speak_dialog("greeting")                          # uses locale/<lang>/dialog/greeting.dialog
self.speak_dialog("greeting", data={"name": "Alice"})  # fills {name} in the dialog line

self.speak("Anything else?", expect_response=True)  # speak, then listen for a reply
```

Both `speak()` and `speak_dialog()` accept `expect_response=False`. Set it to `True` and OVOS
re-opens the microphone as soon as the prompt finishes speaking, so the user's next utterance is
captured without a wake word. This is the basis of a follow-up question. (To capture and *return* that
reply inside your handler, use `get_response` instead. See [Getting User Input](#getting-user-input)
below and the [Skill Cookbook](skill-cookbook.md).)

Both methods also accept `wait`. `wait=True` blocks until the speech output ends or 15 seconds pass. `wait=<seconds>` sets a different limit.

### Playing audio files

```python
self.play_audio(self.find_resource("chime.mp3", "snd"))
```

`play_audio(filename, instant=False, wait=False)` queues (or, with `instant=True`,
immediately plays) an audio file through `ovos-audio`. `filename` must be a path to a real
file on disk or a URI. `play_audio` does **not** search skill resource directories for you,
so resolve the path yourself first, typically with `self.find_resource(name, "snd")` (looking
up `<skill>/snd/<name>` or a locale-specific variant).

Pass `wait=True` to block until queued playback finishes or 30 seconds pass. `wait=<seconds>` sets
a different limit. Do not use `wait` with `instant=True`. An instant sound sends no end-of-output
event, so the call does not return when the sound ends.

## Getting User Input

`get_response`, `ask_yesno`, and `ask_selection` ask the user a question and capture the
reply. See [Asking the User for Responses](prompts.md) for the full reference, including
the `validator`, `on_fail`, and `num_retries` options.

## Intent Registration

A skill can register [Padatious](intents-padatious.md) intent files and [Adapt](intents-adapt.md) keyword intents. [Intent Design](intents.md) helps you choose between them.

```python

# Padatious (intent file)
self.register_intent_file("my.intent", self.handler)

# Adapt (vocab-based)
from ovos_workshop.intents import IntentBuilder
intent = IntentBuilder("MyIntent").require("Keyword").build()
self.register_intent(intent, self.handler)

# Vocabulary keywords
self.register_vocabulary("hello", "HelloKeyword")
self.register_entity_file("food.entity")

```

## Context Management

See [Context](context.md) for intent context, the gates that use it and how it decays.

```python
self.set_context("MyContext", "value")
self.remove_context("MyContext")

```

## Scheduling Events

Skills can ask the [`event_scheduler`](#infrastructure) to call a handler at a future time,
once or repeatedly:

```python
import datetime
from ovos_utils.time import now_local

# once, 60 seconds from now
self.schedule_event(self.handle_timeout, 60, name="my-timeout")

# once, at a specific point in time (timezone-aware)
self.schedule_event(self.handle_timeout, now_local() + datetime.timedelta(hours=1),
                    name="my-timeout")

# repeating every 30 minutes, starting 30 minutes from now
self.schedule_repeating_event(self.handle_tick, None, 60 * 30, name="my-tick")

# cancel a scheduled event by name
self.cancel_scheduled_event("my-tick")

```

!!! warning "Alpha channel only"
    The SCHEDULER-1 scheduler needs a prerelease of `ovos-bus-client`, and `ovos-workshop` uses it only in
    its prereleases, which also add `repeating_schedules_outlive_the_skill`. Install them with
    `pip install -U --pre -U ovos-core ovos-workshop ovos-bus-client`. A stable install has the older
    scheduler. There, `update_scheduled_event` has no effect.

- **`schedule_event(handler, when, data=None, name=None, context=None)`**: single-shot.
  `when` is either a `datetime` or a number of seconds from now. A naive `datetime` (no
  `tzinfo`) is stamped with the assistant's configured timezone (`location.timezone.code`),
  not the OS/process timezone. A device on the stock config is in Lawrence, Kansas until
  its location is set.
- **`schedule_repeating_event(handler, when, frequency, data=None, name=None, context=None)`**:
  repeating. `frequency` is the interval **in seconds** between calls. `when=None` fires the
  first call `frequency` seconds from now. Pass a `datetime`/number to control the first firing
  explicitly.
- Both accept an optional `name` used to reference/cancel the event later with
  `cancel_scheduled_event(name)`. With a SCHEDULER-1 scheduler, re-scheduling `schedule_event`
  under a `name` that already has a pending one-shot replaces it, so a skill that re-creates
  its schedules on every load does not accumulate duplicates. The older scheduler adds a second
  event instead. `update_scheduled_event` changes an
  existing event's payload without touching its fire time; `get_scheduled_event_status`
  returns `None` when a SCHEDULER-1 scheduler has nothing scheduled under that name. In the stable
  `ovos-workshop` it raises an exception instead.
- `schedule_repeating_event` ignores a name that the running skill already scheduled. Cancel it
  first to change it.
- With a SCHEDULER-1 scheduler, a repeating schedule stays stored after the skill shuts down, but
  its handler does not stay bound. Call `schedule_repeating_event` again in `initialize()`. That
  call replaces the stored schedule and sets a new start time. To bind the handler of a pending
  one-shot event, call `schedule_event` again with the same name and time. To cancel repeating
  events at shutdown, set the class attribute `repeating_schedules_outlive_the_skill` to `False`.
- With the older scheduler, a skill cancels its repeating events when it shuts down.
- A SCHEDULER-1 scheduler writes a schedule from these methods to disk when it accepts it, so the
  schedule survives an `ovos-core` restart. The older scheduler writes only the pending one-shot
  events, and only when it shuts down. The handler binding lives in the skill process. See
  [Scheduled Events](scheduler-service.md) for the misfire policy and replay guarantees.

## Public Skill API

Decorate a method with `@skill_api_method` to expose it over the bus. Other skills or tools can call it via `SkillApi`. The full RPC mechanism — discovery, call protocol, the `SkillApi` proxy class, and a worked client/server example — is documented on [Skill API: Inter-Skill RPC](skill-api.md).

## RuntimeRequirements

!!! note
    See [Runtime Requirements](skill-runtime-requirements.md) for what each field does.

Override the class property to declare connectivity needs:

```python
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements

@classproperty
def runtime_requirements(self):
    return RuntimeRequirements(
        network_before_load=False,
        internet_before_load=False,
        gui_before_load=False,
        requires_internet=False,
        requires_network=False,
        requires_gui=False,
        no_internet_fallback=False,
        no_network_fallback=False,
        no_gui_fallback=True,
    )

```

Five fields default `True`: `network_before_load`, `internet_before_load`, `requires_internet`,
`requires_network` and `no_gui_fallback`. Four fields default `False`: `gui_before_load`,
`requires_gui`, `no_internet_fallback` and `no_network_fallback`.

When `skills.use_deferred_loading` is `true`, `SkillManager` delays the load of a skill until the
connectivity that `network_before_load` and `internet_before_load` ask for is available. The
default is `false`, and then these values do not delay a load.

!!! warning "Alpha channel only"
    The `skills.use_deferred_loading` option needs a prerelease of `ovos-core`
    (`pip install -U --pre ovos-core`). The stable `ovos-core` has no such option. It always waits for
    the connectivity that `network_before_load` and `internet_before_load` ask for.

## System Bus Events Handled (per skill)

!!! warning "Alpha channel only"
    The `ovos.stop`, `ovos.stop.ping` and `ovos.converse.ping` subscriptions need a prerelease of
    `ovos-workshop` (`pip install -U --pre ovos-workshop`). In the stable release a skill subscribes to
    `mycroft.stop` in place of `ovos.stop` and answers `{skill_id}.stop.ping` with `skill.stop.pong`.
    There, only a `ConversationalSkill` answers a converse poll, on `{skill_id}.converse.ping`.

| Event | Description |
|---|---|
| `ovos.stop` | Global stop broadcast, cease all activity for the inbound session |
| `{skill_id}.stop` | Skill-directed stop, cease the stoppable activity for the inbound session |
| `ovos.stop.ping` | Stop cascade poll (OVOS-STOP-1 §4.2). The base class answers with `ovos.stop.pong`, data `{"skill_id": ..., "can_handle": <can_stop()>}` |
| `{skill_id}.stop.ping` | Per-skill twin of `ovos.stop.ping`, for cores that emit only this topic. Same answer. One poll round gets one pong |
| `ovos.converse.ping`, `{skill_id}.converse.ping` | [Converse](converse.md) poll. A skill with no `can_converse` method declines at once. A `ConversationalSkill` answers with its `can_converse` decision. A skill answers the broadcast `ovos.converse.ping` only when `session.converse_handlers` lists it |
| `{skill_id}.converse.get_response` | Feed user response to `get_response` |
| `mycroft.skills.abort_question` | End a waiting `get_response()` in that session, which then returns `None`. `data.skill_id`, when present, must be this skill |
| `mycroft.skill.enable_intent` | Enable a disabled intent (the bus-facing counterpart to calling `self.enable_intent(intent_name)` from Python) |
| `mycroft.skill.disable_intent` | Disable an active intent (the bus-facing counterpart to calling `self.disable_intent(intent_name)` from Python) |
| `mycroft.skill.set_cross_context` | Set cross-skill context |
| `mycroft.skill.remove_cross_context` | Remove cross-skill context |
| `mycroft.skills.settings.changed` | Remote settings update |
| `ovos.skills.settings_changed` | Local settings file changed |
| `question:query` | Common query pipeline request |
| `ovos.common_query.ping` | Common query service discovery |
| `question:action.{skill_id}` | Common query callback (this skill's answer was selected) |
| `question:action` | Compatibility form of the common query callback. The skill acts only when `data.skill_id` is its own id and it has a callback. It then sends the message again on `question:action.{skill_id}` |
| `homescreen.metadata.get` | Homescreen requesting metadata |
| `{skill_id}.public_api` | Skill API introspection |

A skill subscribes to **both** stop topics (OVOS-STOP-1 §9): `{skill_id}.stop`, the
targeted dispatch that ceases only its own stoppable activity for the inbound session, and
`ovos.stop`, the universal broadcast that ceases everything for that session. The base class
does not filter a duplicate stop. Each arrival on either topic calls `stop_session()`, and then
`stop()` if `stop_session()` returns `False`. Make both methods safe to call twice. See the
[Stop Pipeline](stop-pipeline.md).

---
**Read next:** [Skill API: Inter-Skill RPC](skill-api.md)
**Related:** [ovos-workshop Documentation](workshop-overview.md) · [Decorators](decorators.md) · [Skill Settings](skill-settings.md) · [Session Aware Skills](session.md)
