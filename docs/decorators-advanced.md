# Advanced Decorators

<!-- agent-hint
covers: The killable and abortable decorators, the intent layer decorators and the OCP decorators of ovos-workshop.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/killable.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/layers.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/ocp.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/common_play.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/game_skill.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: decorators.md
-->

!!! abstract "In a nutshell"
    Beyond the everyday intent and context decorators, three advanced families cover interruption handling, modal intent groups, and media playback. They are the killable/abortable decorators, the intent layer decorators, and the OCP decorators. Looking for the everyday ones? See [Decorators](decorators.md).

---

## Killable / Abortable Decorators

!!! warning "Alpha channel only"
    This section describes the prerelease of `ovos-workshop`: `pip install -U --pre ovos-workshop`.
    In `ovos-workshop` 8.0.0, the decorators do not react to `ovos.stop`.
    On each abort, 8.0.0 emits `mycroft.audio.speech.stop` if `stop_tts=True`, and calls `skill.stop()` if `call_stop=True`.

### Exception Classes

`AbortEvent`: `ovos_workshop/decorators/killable.py`
`AbortIntent`: `ovos_workshop/decorators/killable.py`
`AbortQuestion`: `ovos_workshop/decorators/killable.py`

```python
class AbortEvent(StopIteration):
    """Base class — abort any bus event handler."""

class AbortIntent(AbortEvent):
    """Abort intent parsing; raised by @killable_intent."""

class AbortQuestion(AbortEvent):
    """Gracefully abort get_response queries."""
```

When the kill message arrives, `@killable_intent` raises `AbortIntent` **inside the handler thread**. `@killable_event` raises its `exc` argument, which is `AbortEvent` by default. The exception propagates through the call stack.

`get_response()` does not raise `AbortQuestion` to its caller. When a stop or `mycroft.skills.abort_question` ends the wait, `get_response()` returns `None`.

To clean up after an abort, put the long-running loop in a `try` block:

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.decorators.killable import killable_intent, AbortIntent

@intent_handler("long_task.intent")
@killable_intent()
def handle_long_task(self, message):
    try:
        for step in range(1000):
            self.speak(f"Step {step}")
    except AbortIntent:
        self.speak("Task was cancelled.")
```

The decorator raises the exception again each second while the thread is alive. Keep the cleanup shorter than one second.

---

### `@killable_intent`

`killable_intent`: `ovos_workshop/decorators/killable.py`

Mark an intent handler that can be interrupted while it runs. The decorated call starts the handler in a daemon thread and returns that thread at once. When the abort message arrives from the same session, the decorator does these steps in this order:

1. It emits `mycroft.audio.speech.stop`, if `stop_tts=True`. It does not emit it for `ovos.stop`. It also does not emit it for `<skill_id>.stop` when an `ovos.audio.stop` with the same `utterance_id` arrived first.
2. It calls `skill.stop()`, if `call_stop=True` and the abort message is not a stop topic. See the stop messages below.
3. It raises `AbortIntent` in the handler thread until the thread ends.
4. It calls `callback`, if you gave one. A callback with one parameter gets the skill instance.

With `react_to_stop=True`, the handler also aborts on `<skill_id>.stop` and on the global `ovos.stop` broadcast (see [Stop Pipeline](stop-pipeline.md)). An abort message from another session is ignored. Each abort listener is a one-time listener, and the decorator removes all of them when the handler ends on its own.

A listener fires one time, also when the decorator ignores the message. After a message from another session on a topic, the listener for that topic is gone. A later message on that topic does not abort the handler, even from the handler's own session.

Because the call returns at once, the framework reports the intent handler as complete (`mycroft.skill.handler.complete`) while the thread still runs. An exception in the thread does not reach the skill error handler: there is no error dialog and no `mycroft.skill.handler.error`. Catch errors inside the handler.

`@killable_intent` does not register the method. Add `@intent_handler(...)` above it. Without an intent registration, no intent calls the method.

```python
from ovos_workshop.decorators import intent_handler, killable_intent

@intent_handler("count.intent")
@killable_intent(
    msg="mycroft.skills.abort_execution",  # bus message that triggers abort
    callback=None,                          # optional cleanup callable
    react_to_stop=True,                     # also abort on <skill_id>.stop and ovos.stop
    call_stop=True,                         # call skill.stop() on abort
    stop_tts=True,                          # stop TTS playback on abort
)
def handle_long_task(self, message):
    import time
    for i in range(60):
        self.speak(f"Counting {i}")
        time.sleep(1)
```

Default parameters:

| Parameter | Default |
|---|---|
| `msg` | `"mycroft.skills.abort_execution"` |
| `callback` | `None` |
| `react_to_stop` | `True` |
| `call_stop` | `True` |
| `stop_tts` | `True` |

**Abort flow:**

```text
Bus receives "mycroft.skills.abort_execution" (same session)
  └─► abort() runs on the bus thread
      ├─► emit "mycroft.audio.speech.stop"  (if stop_tts=True, see step 1)
      ├─► skill.stop()                       (if call_stop=True, not for a stop topic)
      ├─► t.raise_exc(AbortIntent)           ← repeated until the handler thread ends
      └─► callback()                         (if provided)
```

**Stop messages.** The stop topics are `ovos.stop` and `<skill_id>.stop`. `OVOSSkill` handles both with its own stop handler, which calls `stop()` (or `stop_session()`). For these two topics the decorator does not call `skill.stop()`, so `stop()` runs one time. The stop handler is a separate bus handler, so `stop()` can run before or after the decorator kills the handler thread. For a kill message that is not a stop topic, and for a class that is not an `OVOSSkill`, the decorator calls `skill.stop()` when `call_stop=True`.

---

### `@killable_event`

`killable_event`: `ovos_workshop/decorators/killable.py`

Like `@killable_intent` but for any bus event handler. Does **not** react to stop messages or call `skill.stop()` by default.

`@killable_event` does not register the method. Register it with `self.add_event(...)`:

```python
from ovos_workshop.decorators.killable import killable_event, AbortEvent

def initialize(self):
    self.add_event("my.background.task", self.handle_background_task)

@killable_event(
    msg="my.abort.signal",
    exc=AbortEvent,          # exception to raise (default AbortEvent)
    callback=None,
    react_to_stop=False,     # default False for events
    call_stop=False,         # default False for events
    stop_tts=False,
    check_skill_id=False,    # require skill_id match in message.data
)
def handle_background_task(self, message):
    # long-running work here
    pass
```

With `check_skill_id=True`, an abort message whose `skill_id` names another skill is ignored. A message with no `skill_id` still aborts the handler. The ignored message uses up the listener: a later message on the same topic does not abort the handler.

---

## Intent Layer Decorators

Intent layers let you enable or disable groups of intents at runtime, implementing modal/state-based flows. An active layer is an [intent context](context.md) entry in the session. [Intent Layers](layers.md) describes the model.

!!! warning "Alpha channel only"
    The context-gated layers in this section need `ovos-workshop` 9.0.0a1 or later: `pip install -U --pre ovos-workshop`.
    In `ovos-workshop` 8.0.0, `activate_layer` and `deactivate_layer` enable and disable intents for all sessions.
    A `requires_context` gate on a `.intent` file also needs `ovos-workshop` 9.6.0a1 and `ovos-core` 3.0.1a1, or later.

!!! warning "An active layer expires"
    The context entry of a layer expires `context.timeout` minutes after the last activation. The setting is in the `context` section of the configuration. The default is `2`, and a value of `0` or less sets no expiry.
    After that time the layer intents do not match, although the skill did not deactivate the layer. Call `self.intent_layers.activate_layer("<name>")` to start the time again.
    See [ovos-workshop#835](https://github.com/OpenVoiceOS/ovos-workshop/issues/835).

### `@layer_intent`

`layer_intent`: `ovos_workshop/decorators/layers.py`

Register an intent handler that belongs to a named layer. For an `IntentBuilder` intent, the decorator adds the context token of the layer (`layer_<name>`) to the required keywords. The intent then matches only while the layer is active in the session.

```python
from ovos_workshop.decorators.layers import layer_intent
from ovos_workshop.intents import IntentBuilder

@layer_intent(IntentBuilder("MoveIntent").require("Move"), layer_name="game_active")
def handle_move(self, message): ...
```

The decorator does not gate a `.intent` file name or a built `Intent` object. It only records the name under the layer.

To gate a `.intent` file, require the token on it. Register the layer name so that you can activate it:

```python
from ovos_workshop.decorators import intent_handler

def initialize(self):
    self.intent_layers.update_layer("game_active")

@intent_handler("move.intent", requires_context=["layer_game_active"])
def handle_move_file(self, message): ...
```

An intent engine that does not implement intent context gating (OVOS-CONTEXT-1) ignores `requires_context`. `ovos-core` also checks the gate, and refuses a match of that engine while the layer is not active.

---

### `@enables_layer` / `@disables_layer`

`enables_layer`: `ovos_workshop/decorators/layers.py`
`disables_layer`: `ovos_workshop/decorators/layers.py`

Activate or deactivate a named intent layer **after** the decorated method runs.

`@enables_layer`, `@disables_layer`, `@replaces_layer`, `@removes_layer` and `@resets_layers` do not pass on the return value of the method. Do not put them on a method whose result the caller reads, such as `converse`. A layer exists only after `@layer_intent`, `self.intent_layers.update_layer()` or `@replaces_layer` names it. Activation of an unknown layer does nothing.

```python
from ovos_workshop.decorators.layers import enables_layer, disables_layer

@enables_layer("game_active")
def start_game(self, message):
    self.speak("Game started!")

@disables_layer("game_active")
def stop_game_intent(self, message):
    self.speak("Game stopped!")
```

---

### `@replaces_layer`

`replaces_layer`: `ovos_workshop/decorators/layers.py`

Replace the list of intent names that `IntentLayers` records for a layer, after the method runs. The list is information only. It does not change which intents the layer gates, because each intent requires its own context token (see `@layer_intent`). If the layer does not exist, the decorator creates it.

```python
from ovos_workshop.decorators.layers import replaces_layer

@replaces_layer("my_layer", intent_list=["NewIntent1", "NewIntent2"])
def transition(self, message): ...
```

---

### `@removes_layer`

`removes_layer`: `ovos_workshop/decorators/layers.py`

After the method runs, deactivate a named layer in the current session and delete it from `IntentLayers`.

```python
from ovos_workshop.decorators.layers import removes_layer

@removes_layer("temporary_layer")
def finish_flow(self, message): ...
```

---

### `@resets_layers`

`resets_layers`: `ovos_workshop/decorators/layers.py`

After the method runs, deactivate the layers that `IntentLayers` lists as active, in the session of the current message.

!!! warning "More than one session"
    All sessions share one list of active layers. A reset removes a layer from that list, and removes its context from the current session only.
    A later reset in another session then skips that layer, and the layer stays active there.
    To deactivate a given layer in the current session, call `self.intent_layers.deactivate_layer("<name>")`.
    See [ovos-workshop#836](https://github.com/OpenVoiceOS/ovos-workshop/issues/836).

```python
from ovos_workshop.decorators.layers import resets_layers

@resets_layers()
def reset_everything(self, message):
    self.speak("All modes cleared.")
```

---

## OCP Decorators

!!! warning "Media integrations belong in MediaProvider plugins"
    Do not write an OCP skill for media search or playback. Write a [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins) (`opm.media.provider`), which the OCP pipeline plugin loads in-process.
    OCP skills are only for games (`OVOSGameSkill`). The decorators below work.

!!! warning "Alpha channel only"
    MediaProvider plugins need a prerelease of `ovos-plugin-manager` and `ovos-ocp-pipeline-plugin`. The stable releases do not load them.

OCP (OpenVoiceOS [Common Play](ocp-pipeline.md)) decorators mark the handlers of an `OVOSCommonPlaybackSkill`. `OVOSGameSkill` is a subclass of it with its own search and featured media handlers. It passes `on_play_game`, `on_pause_game` and `on_resume_game` to the base class, so a game needs no decorator for play, pause or resume. See [Conversational game recipe](recipe-conversational-game.md).

**Source:** `ovos_workshop/decorators/ocp.py`

| Decorator | Attribute set | Description |
|---|---|---|
| `@ocp_search()` | `is_ocp_search_handler` | Search for playable content; yield/return `MediaEntry` results. |
| `@ocp_play()` | `is_ocp_playback_handler` | Handle a play request (start playback). |
| `@ocp_pause()` | `is_ocp_pause_handler` | Handle a pause request. |
| `@ocp_resume()` | `is_ocp_resume_handler` | Handle a resume request. |
| `@ocp_next()` | `is_ocp_next_handler` | Handle skip-forward. |
| `@ocp_previous()` | `is_ocp_prev_handler` | Handle skip-backward. |
| `@ocp_featured_media()` | `is_ocp_featured_handler` | Provide featured/recommended media for the OCP GUI. |

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Settings](skill-settings.md)
**Related:** [Decorators](decorators.md) · [Skill Classes](skill-classes.md) · [OCP Pipeline](ocp-pipeline.md) · [Intent Layers](layers.md)
