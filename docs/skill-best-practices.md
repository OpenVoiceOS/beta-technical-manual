# Skill Design Best Practices

<!-- agent-hint
covers: code practices for skills (intents, dialogs, stop, follow-up questions, converse, startup cost, errors, logging, GUI)
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-utils:ovos_utils/dialog.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-design-guidelines.md
-->

!!! abstract "In a nutshell"
    A "skill" is an add-on that teaches OVOS to do something, like answering a question or setting a timer. This guide collects hard-won advice on making a skill that feels natural and reliable to talk to. It is written for skill makers. See [Skill Examples](skill-examples.md) and the [Glossary](glossary.md).

!!! note "Scope: code-level practices"
    A high-quality OVOS skill needs more than working code. It needs a user experience that is
    intuitive and respects the user's intent. This guide outlines the best practices for
    developing skills that feel "native" to the OVOS ecosystem.

    The subject is **how to write the code** of a skill: which API to call, which method to implement, how to structure error handling. For guidance on **how to design the voice interaction itself** (when to ask for confirmation, how to phrase prompts, how much to say), see [Skill Design Guidelines](skill-design-guidelines.md).

---

## 1. Intent Design

### Favor [Padatious](padatious-pipeline.md) for Natural Language
While [Adapt](adapt-pipeline.md) is great for simple keyword commands, Padatious should be your primary tool for most intents. It allows for more natural, varied utterances and handles variations in user speech much better than strict keyword matching.

### Use Entities for Variation
Instead of writing dozens of similar `.intent` lines, use entities to capture specific variables:

-   **Bad:** "What's the weather in London?", "What's the weather in New York?"


-   **Good:** "What's the weather in {location}" in `weather.intent`, with a `location.entity` file. Call `self.register_entity_file("location.entity")` in the skill setup code to register the file (see [Padatious Intents](intents-padatious.md)).

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

class WeatherSkill(OVOSSkill):
    @intent_handler("weather.intent")
    def handle_weather_intent(self, message):
        location = message.data.get("location")
        self.speak_dialog("weather", {"temperature": 21, "location": location})
```

---

## 2. Conversation Flow

### Use `self.speak_dialog()`
Never hardcode strings in your Python code. Always use [`.dialog` files](resource-files.md). This ensures your skill is easily translatable and provides variety in responses.

```python
# locale/en-us/weather.dialog contains one line per variant, e.g.:
#   It's {temperature} degrees in {location}.
self.speak_dialog("weather", {"temperature": 21, "location": "Lisbon"})
```

### Respect the `stop()` Method
A well-behaved skill must implement the `stop()` method to terminate any active processes (like music playback or timers) when the user says "Stop".

A skill that implements `stop()` or `stop_session()` must also implement `can_stop()`. OVOS calls `can_stop()` to ask if the skill has something to stop. The base method raises `NotImplementedError` for a skill that implements `stop()` or `stop_session()`.

```python
def can_stop(self, message):
    return bool(self.timer_thread and self.timer_thread.is_alive())

def stop(self):
    if self.timer_thread and self.timer_thread.is_alive():
        self.timer_active = False
        return True
    return False
```

### Handle Context Correctly
To ask a question and use the answer in the same handler, call `self.get_response()`, `self.ask_yesno()` or `self.ask_selection()` (see [Statements and Prompts](prompts.md)). These methods work in a plain `OVOSSkill`.

!!! warning "`converse()` requires `ConversationalSkill`"
    OVOS never calls `converse()` on a plain `OVOSSkill` subclass. To take later utterances in
    `converse()`, subclass `ConversationalSkill` and implement `can_converse()`. Return `True`
    only for an utterance that the skill takes (see
    [Skill Classes Reference](skill-classes-reference.md#conversationalskill) and [Converse](converse.md)).

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.waiting_for_name = set()

    @intent_handler("ask_name.intent")
    def handle_ask_name_intent(self, message):
        self.waiting_for_name.add(SessionManager.get(message).session_id)
        self.speak_dialog("ask_name", expect_response=True)

    def can_converse(self, message):
        # claim an utterance only while our question waits for an answer
        return SessionManager.get(message).session_id in self.waiting_for_name

    def converse(self, message):
        self.waiting_for_name.discard(SessionManager.get(message).session_id)
        self.speak_dialog("hello", {"name": message.data["utterances"][0]})
        return True
```

---

## 3. Performance and Efficiency

### Keep skill startup lightweight
Avoid heavy processing (like downloading large datasets) while the skill loads. By default, OVOS loads one skill at a time, so this work delays your skill and the skills after it. Use background threads or lazy-loading where possible.

Put setup code in `__init__`, after the `super().__init__()` call. `initialize()` still works, but [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) marks it as legacy.

```python
from threading import Thread

def __init__(self, *args, **kwargs):
    super().__init__(*args, **kwargs)
    Thread(target=self._load_large_dataset, daemon=True).start()
```

### Handle missing resources at runtime, not load time
Do not rely only on [`RuntimeRequirements`](skill-runtime-requirements.md) to gate loading.
Declare it, but also check for the network, the GUI, or other resources inside your
handlers and fail gracefully with a spoken error. Stable `ovos-core` waits to load a skill
until the network or internet that the skill asks for is available. A connection can drop
after the skill loads.

!!! warning "Alpha channel only"
    The prerelease `ovos-core` loads all skills at startup by default. The declaration gates
    loading only when `skills.use_deferred_loading` is `true`.

---

## 4. Error Handling

### Be Graceful with Failures
If an API call fails or a resource is unavailable, provide a clear, helpful response to the user instead of simply failing silently.

-   **Bad:** (Silence)


-   **Good:** "I'm sorry, I couldn't reach the weather service right now. Please try again later."

```python
def handle_weather_intent(self, message):
    try:
        data = self.get_weather()
    except ConnectionError:
        self.speak_dialog("weather.error")
        return
    self.speak_dialog("weather", data)
```

### Log Informatively
Use `self.log` to provide useful information for debugging, but avoid logging sensitive user data or being overly "spammy".

```python
self.log.debug(f"fetching weather for {location}")
self.log.error("weather API request failed", exc_info=True)
```

---

## 5. GUI and Visuals

!!! warning "The skill GUI API is legacy"
    Voice is the primary interface. Treat a screen as a bonus. See
    [Screens on OVOS](gui-status.md).

### Use the standard templates
Show results with the `show_*` methods of `self.gui`, for example `show_text()` or `show_image()` (see [GUI Skills](skill-gui.md)). Do not write new QML pages. The custom `.qml` path is legacy, and the OVOS-GUI-1 specification does not support it.

### Sync Visuals with Speech
Show the information that the spoken response gives. Don't overwhelm the user with too much text on the screen while the assistant is speaking.

```python
def handle_weather_intent(self, message):
    self.gui.show_text("21°C in Lisbon", title="Weather", override_idle=60)
    self.speak_dialog("weather", {"temperature": 21, "location": "Lisbon"})
```

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Structure](skill-structure.md)
**Related:** [Voice User Interface Design Guidelines](skill-design-guidelines.md) · [Test Your Skill](testing-your-skill.md) · [Permissions & Activation Control](permissions.md) · [Writing Version-Compatible Skills and Plugins](version-compat-guide.md)
