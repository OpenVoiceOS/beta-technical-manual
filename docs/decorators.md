# Decorators

<!-- agent-hint
covers: The skill decorators of ovos-workshop for intents, converse, fallback, common query, context, homescreen, resting screen and skill API, and how they stack.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/killable.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/layers.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/ocp.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: decorators-advanced.md
-->

!!! abstract "In a nutshell"
    A "decorator" is a small label you place on a line just above one of your skill's functions (it starts with an `@`). The label tells OVOS what that function is for, for example, "run this when the user asks about the weather" or "run this only if nothing else understood the request." It's like sticking a labeled note on a drawer, so the system knows what's inside without opening it. The sections below list the available labels and what each one does. New to skills? See [Skill Classes](skill-classes.md) or the [Glossary](glossary.md).

All decorators on this page are importable from `ovos_workshop.decorators`, except `ocp_next`. Import `ocp_next` from `ovos_workshop.decorators.ocp`. You can also import the layer and OCP decorators from their submodules.

```python
from ovos_workshop.decorators import (
    intent_handler,
    fallback_handler,
    converse_handler,
    conversational_intent,
    common_query,
    skill_api_method,
    adds_context,
    removes_context,
    homescreen_app,
    resting_screen_handler,
    killable_intent,
    killable_event,
)
from ovos_workshop.decorators.layers import (
    layer_intent,
    enables_layer,
    disables_layer,
    replaces_layer,
    removes_layer,
    resets_layers,
)
from ovos_workshop.decorators.ocp import (
    ocp_search,
    ocp_play,
    ocp_pause,
    ocp_resume,
    ocp_next,
    ocp_previous,
    ocp_featured_media,
)

```

---

## Intent Decorators

### `@intent_handler`

`intent_handler`: `ovos_workshop/decorators/__init__.py`

Register a method as a [Padatious](padatious-pipeline.md) (`.intent` file) or [Adapt](adapt-pipeline.md) (`IntentBuilder`) intent handler.

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.intents import IntentBuilder

# Padatious intent file
@intent_handler("my.intent")
def handle_my(self, message): ...

# Adapt intent
@intent_handler(IntentBuilder("GreetIntent").require("Hello"))
def handle_greet(self, message): ...

# With voc blacklist (.intent files only): an utterance with a StopKeyword word does not match.
# For an Adapt intent, use IntentBuilder(...).exclude("StopKeyword") instead.
@intent_handler("my.intent", voc_blacklist=["StopKeyword"])
def handle_my_no_stop(self, message): ...

# Required slots: the intent matches only when {city} is filled (template intents only)
@intent_handler("weather.intent", required_slots=["city"])
def handle_weather(self, message): ...

# Context gates: match only while "Location" is set, never while "Busy" is set
@intent_handler("where.intent", requires_context=["Location"], excludes_context=["Busy"])
def handle_where(self, message): ...

```

!!! warning "Alpha channel only"
    `requires_context` and `excludes_context` need `ovos-workshop>=9.6.0a1`. `required_slots` needs `ovos-workshop>=9.9.0a1`. A stable install raises `TypeError` on these arguments. A stable install accepts `voc_blacklist`, but Padatious ignores it there, so check the utterance in the handler. Prerelease `ovos-core` and the prerelease intent engines apply them. To get them, run `pip install -U --pre -U ovos-core ovos-workshop ovos-adapt-parser ovos-padatious`.

A method can have multiple `@intent_handler` decorators to handle multiple intents with the same function.

---

### `@conversational_intent`

`conversational_intent`: `ovos_workshop/decorators/__init__.py`

Register a Padatious `.intent` file as a converse-only matcher. Requires the skill to extend `ConversationalSkill`.

> **Note:** Only Padatious intents are supported, not Adapt.

The handler can run only when the skill is active and `can_converse()` returns `True` for the utterance. The skill then matches the utterance against its conversational `.intent` files with Padacioso. The minimum confidence is the skill setting `min_intent_conf`, default `0.5`. If no file matches, the skill calls `converse()`, so define both methods. See [Converse](converse.md).

!!! warning "Alpha channel only"
    `@conversational_intent` needs `ovos-workshop>=9.8.14a1`: `pip install -U --pre ovos-workshop`. On stable `ovos-workshop`, a skill that uses the decorator fails to load. There, check the utterance in `can_converse()` and handle it in `converse()`.

```python
from ovos_workshop.decorators import conversational_intent
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def can_converse(self, message):
        return "help" in message.data["utterances"][0]

    def converse(self, message):
        self.speak("Ask me for help.")

    @conversational_intent("help.intent")
    def handle_help_in_converse(self, message):
        self.speak("Here is some help.")

```

---

### `@fallback_handler`

`fallback_handler`: `ovos_workshop/decorators/__init__.py`

Register a method as a fallback handler with a given priority. Use a value from `1` to `100`; the default is `50`. A lower value runs earlier. Do not use `0`. Decorate one method per skill.

!!! warning "Alpha channel only"
    In prerelease `ovos-core`, a handler with priority `0` never runs. Stable `ovos-core` registers priority `0` as `101`, in the `fallback_low` stage. In prerelease `ovos-workshop`, a skill has one fallback handler: when more than one method is decorated, the one with the lowest priority value is registered and the others are refused with an error log. Stable `ovos-workshop` runs every decorated handler of the skill in priority order, until one returns `True`.

The skill must extend `FallbackSkill` and implement `can_answer()`. A plain `OVOSSkill` ignores the decorator and logs no error. See [Fallback Skill](fallbacks.md).

```python
from ovos_workshop.decorators import fallback_handler
from ovos_workshop.skills.fallback import FallbackSkill

class MyFallback(FallbackSkill):
    def can_answer(self, message):
        return True

    @fallback_handler(priority=50)
    def handle_unknown(self, message):
        self.speak("I don't know.")
        return True  # the handler handled the utterance

```

The configuration key `skills.fallbacks.fallback_priorities`, a `{skill_id: priority}` map, overrides the priority of the handler.

---

### `@common_query`

`common_query`: `ovos_workshop/decorators/__init__.py`

Register a method as a [CommonQuery](common-query.md) handler. The method must return `(answer, confidence)` or `None`. `confidence` is a number from `0.0` to `1.0`, and an answer below `0.5` is dropped.

```python
from ovos_workshop.decorators import common_query

@common_query(callback=None)
def handle_query(self, phrase, lang):
    if "meaning of life" in phrase:
        return "42", 0.99
    return None, 0

```

`callback` is optional. If provided, it is called with `(phrase, answer, lang)` after the answer is spoken. A callback that is a method must name its first parameter `self`.

---

## Converse Decorators

### `@converse_handler`

`converse_handler`: `ovos_workshop/decorators/__init__.py`

Alias a method as the skill's `converse` handler instead of overriding `converse()` directly.
A skill has one converse handler: the skill ignores a second marked method and logs an error.
The skill must also define `can_converse`. A skill without it declines every converse ping.
When `can_converse` returns `True`, the skill must handle the utterance fully: ovos-core does not read the return value of the handler.

!!! warning "Alpha channel only"
    `@converse_handler` needs `ovos-workshop>=9.10.7a1`: `pip install -U --pre ovos-workshop`. In stable `ovos-workshop`, the decorator has no effect. There, override `converse()`.

```python
from ovos_workshop.decorators import converse_handler
from ovos_workshop.skills.converse import ConversationalSkill

class MySkill(ConversationalSkill):
    def can_converse(self, message):
        return "weather" in message.data["utterances"][0]

    @converse_handler
    def my_converse(self, message):
        self.speak("handled")
        return True

```

---

## Context Decorators

`adds_context`: `ovos_workshop/decorators/__init__.py`
`removes_context`: `ovos_workshop/decorators/__init__.py`

These run **after** the decorated method completes. A [context](context.md) entry that `@adds_context` sets expires after `context.timeout` minutes, default `2`.

!!! warning "Alpha channel only"
    In prerelease `ovos-bus-client`, an entry does not expire when `context.timeout` is `0` or less. In a stable install, such a value makes each entry expire at once.

### `@adds_context`

```python
from ovos_workshop.decorators import adds_context

@adds_context("OrderContext", "ordering")
def handle_order(self, message):
    self.speak("What would you like to order?")

```

### `@removes_context`

```python
from ovos_workshop.decorators import removes_context

@removes_context("OrderContext")
def handle_cancel(self, message):
    self.speak("Order cancelled.")

```

---

## Killable, Intent Layer, and OCP Decorators

The killable/abortable decorators (interrupting a running handler), the intent
layer decorators (enabling/disabling groups of intents for modal flows), and
the OCP media-playback decorators are each substantial families of their own.
They are documented on [Advanced Decorators](decorators-advanced.md).

Do not write an OCP skill for media search or playback. Write a [MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins).

!!! warning "Alpha channel only"
    MediaProvider plugins need a prerelease of `ovos-plugin-manager` and `ovos-ocp-pipeline-plugin`: `pip install -U --pre ovos-plugin-manager ovos-ocp-pipeline-plugin`.

---

## GUI / Homescreen Decorators

!!! warning "Homescreens are being deprecated"
    Skill-provided home/idle screens are on their way out. In the GUI rework, the
    idle screen becomes a job for the display backend rather than a skill (see
    [Home Screen](homescreen.md) and [Screens on OVOS](gui-status.md)). The
    decorators below still work on the legacy stack but should not be treated as
    the forward-looking way to build a home screen.

### `@homescreen_app`

`homescreen_app`: `ovos_workshop/decorators/__init__.py`

Register a method as a homescreen app launcher. The icon file must be inside the `gui/` subfolder of the skill.

```python
from ovos_workshop.decorators import homescreen_app

@homescreen_app(icon="my_app.png", name="My App")
def launch_app(self, message):
    self.gui.show_page("main")

```

### `@resting_screen_handler`

`resting_screen_handler`: `ovos_workshop/decorators/__init__.py`

Register a method as a **resting screen** (idle screen) handler, optionally shown
when the device enters idle mode. `name` is the name the resting screen registers
under. See [Home Screen](homescreen.md) for the full idle-screen walkthrough.

```python
from ovos_workshop.decorators import resting_screen_handler

@resting_screen_handler(name="Clock")
def show_clock(self, message):
    self.gui.show_page("clock")

```

---

## API Decorator

### `@skill_api_method`

`skill_api_method`: `ovos_workshop/decorators/__init__.py`

Expose a method over the bus so other skills or applications can call it via `SkillApi`. See [Skill API: Inter-Skill RPC](skill-api.md) for the full RPC documentation.

```python
from ovos_workshop.decorators import skill_api_method

@skill_api_method
def get_data(self, key: str) -> dict:
    """Return data for key."""
    return {"key": key, "value": self.settings.get(key)}

```

The method is registered as `{skill_id}.get_data` on the bus.

---

## Combining Decorators

Python applies stacked decorators **bottom-up** (innermost first). Whether
order matters depends on what each decorator does to the function:

- `@intent_handler`, `@fallback_handler`, `@common_query`, `@conversational_intent`,
  `@homescreen_app`, and `@skill_api_method` are pure **tags**. They set an
  attribute on the function object and return it unchanged, without wrapping
  it. You can stack one of these with a wrapping decorator (like
  `@killable_intent` or `@adds_context`) in **either order**, and the
  registration is the same. A wrapper uses `functools.wraps`, which copies the
  tag to the wrapper.

```python
# Both of these register the intent correctly — order does not matter here,
# because @intent_handler never wraps the function.
@killable_intent(react_to_stop=True)
@intent_handler("long_task.intent")
def handle_long_task(self, message):
    ...

@intent_handler("long_task.intent")
@killable_intent(react_to_stop=True)
def handle_long_task(self, message):
    ...
```

- `@adds_context`, `@removes_context`, `@killable_intent`, `@killable_event`,
  and the layer decorators `@enables_layer`, `@disables_layer`, `@replaces_layer`,
  `@removes_layer` and `@resets_layers` do wrap the function. They run code before
  and/or after calling it.

`@adds_context` and `@removes_context` keep the return value of the method.
`@killable_intent`, `@killable_event` and the layer decorators do not.
`@layer_intent` is the exception: it is a pure tag, like `@intent_handler`, and
does not wrap the function. The killable decorators return the thread object, and
the other layer decorators return `None`. OVOS reads the return value of a
`@fallback_handler`, `@common_query` or `@skill_api_method` method. Do not put a
killable or layer decorator on these methods.

When you stack two wrapping decorators, the order changes what runs and when.
The context and layer decorators act after the function that they wrap returns.
A killable decorator returns as soon as it starts the handler thread. Put the
context or layer decorator below the killable decorator:

```python
@killable_intent()
@adds_context("ConfirmContext")   # runs after the handler body returns, not after an abort
@intent_handler("confirm_order.intent")
def handle_confirm(self, message):
    self.speak("Order confirmed.")
```

In this order the context decorator does not find the message of the request, so
it sets or removes the context entry in the `default` session. If the skill must
also serve other sessions, such as a HiveMind satellite, do not use a context
decorator with a killable decorator. Call `self.set_context()` or
`self.remove_context()` in the handler body instead.

!!! warning "Alpha channel only"
    In prerelease `ovos-workshop`, `@enables_layer`, `@disables_layer`, `@removes_layer` and `@resets_layers` set or remove context entries. Below a killable decorator, they also act on the `default` session. For other sessions, call the method of `self.intent_layers` in the handler body, such as `activate_layer()`.

---

## Coming from mycroft-core

!!! note "Deprecated decorator removed"
    mycroft-core marks `@intent_file_handler` as deprecated, and its
    `@intent_handler` also accepts an `.intent` filename. In `ovos-workshop`,
    **`@intent_file_handler` does not exist**. Use the
    [`@intent_handler`](#intent_handler) shown above, which accepts either an
    `.intent` filename (Padatious) or an `IntentBuilder` (Adapt). If you are
    porting an old skill, replace every `@intent_file_handler("x.intent")`
    with `@intent_handler("x.intent")`. See
    [Migrating from Mycroft](migrating-from-mycroft.md) for the full list of
    changes.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Advanced Decorators](decorators-advanced.md)
**Related:** [Skill Classes](skill-classes.md) · [OVOSSkill](ovos-skill.md) · [Intent Design](intents.md) · [Converse](converse.md) · [Fallback Skill](fallbacks.md) · [Common Query](common-query.md) · [Context](context.md) · [Permissions & Activation Control](permissions.md)
