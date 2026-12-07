# Advanced Decorators

!!! abstract "In a nutshell"
    Beyond the everyday intent and context decorators, three advanced families cover interruption handling, modal intent groups, and media playback. They are the killable/abortable decorators, the intent layer decorators, and the OCP decorators. Looking for the everyday ones? See [Decorators](decorators.md).

---

## Killable / Abortable Decorators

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

These exceptions are **raised inside the handler thread** when the kill message is received. They propagate through the call stack. Wrap long-running loops to catch and clean up:

```python
from ovos_workshop.decorators.killable import killable_intent, AbortIntent

@killable_intent()
def handle_long_task(self, message):
    for step in range(1000):
        try:
            self.speak(f"Step {step}")
        except AbortIntent:
            self.speak("Task was cancelled.")
            return
```

---

### `@killable_intent`

`killable_intent`: `ovos_workshop/decorators/killable.py`

Mark an intent handler that can be interrupted while it runs. The decorated call starts the handler in a daemon thread and returns that thread at once. When the abort message arrives from the same session, the decorator does these steps in this order:

1. It emits `mycroft.audio.speech.stop`, if `stop_tts=True`.
2. It calls `skill.stop()`, if `call_stop=True` and the abort message is not a stop topic. See the stop messages below.
3. It raises `AbortIntent` in the handler thread until the thread ends.
4. It calls `callback`, if you gave one. A callback with one parameter gets the skill instance.

With `react_to_stop=True`, the handler also aborts on `<skill_id>.stop` and on the global `ovos.stop` broadcast. An abort message from another session is ignored. Each listener is a one-time listener, and the decorator removes all of them when the handler ends on its own.

```python
from ovos_workshop.decorators import killable_intent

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
      ├─► emit "mycroft.audio.speech.stop"  (if stop_tts=True)
      ├─► skill.stop()                       (if call_stop=True, not for a stop topic)
      ├─► t.raise_exc(AbortIntent)           ← repeated until the handler thread ends
      └─► callback()                         (if provided)
```

**Stop messages.** The stop topics are `ovos.stop` and `<skill_id>.stop`. `OVOSSkill` handles both with its own stop handler, which calls `stop()` (or `stop_session()`). For these two topics the decorator does not call `skill.stop()`, so `stop()` runs one time. The stop handler is a separate bus handler, so `stop()` can run before or after the decorator kills the handler thread. For a kill message that is not a stop topic, and for a class that is not an `OVOSSkill`, the decorator calls `skill.stop()` when `call_stop=True`.

---

### `@killable_event`

`killable_event`: `ovos_workshop/decorators/killable.py`

Like `@killable_intent` but for any bus event handler. Does **not** react to stop messages or call `skill.stop()` by default.

```python
from ovos_workshop.decorators.killable import killable_event, AbortEvent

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

With `check_skill_id=True`, an abort message whose `skill_id` names another skill is ignored. A message with no `skill_id` still aborts the handler.

---

## Intent Layer Decorators

Intent layers let you enable or disable groups of intents at runtime, implementing modal/state-based flows.

### `@layer_intent`

`layer_intent`: `ovos_workshop/decorators/layers.py`

Register an intent handler that belongs to a named layer. The decorator makes the intent require the context token of the layer, so the intent matches only while the layer is active in the session.

```python
from ovos_workshop.decorators.layers import layer_intent
from ovos_workshop.intents import IntentBuilder

@layer_intent(IntentBuilder("MoveIntent").require("Move"), layer_name="game_active")
def handle_move(self, message): ...
```

---

### `@enables_layer` / `@disables_layer`

`enables_layer`: `ovos_workshop/decorators/layers.py`
`disables_layer`: `ovos_workshop/decorators/layers.py`

Activate or deactivate a named intent layer **after** the decorated method runs.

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

Replace the intent list of a named layer after the method runs.

```python
from ovos_workshop.decorators.layers import replaces_layer

@replaces_layer("my_layer", intent_list=["NewIntent1", "NewIntent2"])
def transition(self, message): ...
```

---

### `@removes_layer`

`removes_layer`: `ovos_workshop/decorators/layers.py`

Remove a named layer entirely (and disable its intents) after the method runs.

```python
from ovos_workshop.decorators.layers import removes_layer

@removes_layer("temporary_layer")
def finish_flow(self, message): ...
```

---

### `@resets_layers`

`resets_layers`: `ovos_workshop/decorators/layers.py`

Disable **all** intent layers after the method runs.

```python
from ovos_workshop.decorators.layers import resets_layers

@resets_layers()
def reset_everything(self, message):
    self.speak("All modes cleared.")
```

---

## OCP Decorators

!!! warning "Media search belongs in MediaProvider plugins"
    The **media search/provider** role (a skill implementing `@ocp_search` to
    return media results) is deprecated. **MediaProvider plugins**
    (`opm.media.provider`), loaded in-process by the [OCP pipeline plugin](ocp-pipeline.md),
    replace it. Other OCP skill uses stay supported:
    voice games (`OVOSGameSkill`), ebook readers, and playback handlers. The decorators
    below work. Write a media-search integration as a MediaProvider plugin rather than an
    `@ocp_search` skill.

OCP (OpenVoiceOS [Common Play](ocp-pipeline.md)) decorators are used with `OVOSCommonPlaybackSkill` and `OVOSGameSkill`.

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

```python
from ovos_workshop.skills.common_play import OVOSCommonPlaybackSkill
from ovos_workshop.decorators.ocp import ocp_search, ocp_featured_media
from ovos_utils.ocp import MediaType, PlaybackType, MediaEntry, Playlist


class MyMusicSkill(OVOSCommonPlaybackSkill):

    @ocp_search()
    def search_music(self, phrase: str, media_type: MediaType):
        if media_type == MediaType.MUSIC:
            yield MediaEntry(
                uri="https://example.com/song.mp3",
                title="My Song",
                playback=PlaybackType.AUDIO,
                media_type=MediaType.MUSIC,
                match_confidence=80,
            )

    @ocp_featured_media()
    def featured(self) -> Playlist:
        pl = Playlist(title="My Playlist", playback=PlaybackType.AUDIO,
                      media_type=MediaType.MUSIC, match_confidence=90)
        pl.add_entry(MediaEntry(uri="https://example.com/song.mp3",
                                title="My Song",
                                playback=PlaybackType.AUDIO,
                                media_type=MediaType.MUSIC,
                                match_confidence=90))
        return pl
```

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Settings](skill-settings.md)
**Related:** [Decorators](decorators.md) · [Skill Classes](skill-classes.md) · [OCP Pipeline](ocp-pipeline.md) · [Intent Layers](layers.md)
