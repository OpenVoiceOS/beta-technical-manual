# Intent Layers

<!-- agent-hint
covers: IntentLayers, the layer decorators, per-session intent gating, and enable_intent and disable_intent.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/layers.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/game_skill.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: context.md
-->

!!! abstract "In a nutshell"
    Normally a skill listens for all of its commands at once. Intent Layers let a skill turn
    commands on and off as a conversation progresses, so only the choices that make sense
    are available at that point, much like a "choose your own adventure" book where each page
    unlocks the next set of options. This is handy for step-by-step flows, games, or anything
    that should react differently depending on what the user just did. For the broader
    picture, see the [Glossary](glossary.md).

!!! warning "Alpha channel only"
    The context-gated layers on this page need `ovos-workshop` 9.0.0a1 and `ovos-core` 2.2.3a1, or later:
    `pip install -U --pre ovos-workshop ovos-core`. Stable `ovos-core` 2.1 does not accept `ovos-workshop` 9
    and ignores the `exclude_pipeline` argument of the `can_converse` example.
    In `ovos-workshop` 8.0.0, `activate_layer` and
    `deactivate_layer` enable and disable intents for all sessions. A `requires_context` gate
    on a `.intent` file also needs `ovos-workshop` 9.6.0a1 and `ovos-core` 3.0.1a1, or later.
    The `ovos.intent.enable` and `ovos.intent.disable` bus messages need `ovos-adapt-parser`
    1.4.0a1 and `ovos-padatious` 2.0.18a1, or later. The stable releases of the Model2Vec,
    Nebulento, Palavreado and Padacioso plugins do not read these messages.

??? info "📐 Formal specification"
    `IntentLayer` gating is implemented through the session's **intent context**. Each layer is a session context token its intents require. The mechanism is specified by **[OVOS-CONTEXT-1: Intent Context](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md)** (see [Context](context.md) and the [spec index](architecture-specs.md)).

    **`IntentLayers` are per-session.** `IntentLayer` state lives in the **session**, so layered skills are concurrency-safe across [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellites. Two satellites can be in different layers at the same time. (The lower-level `enable_intent` / `disable_intent` calls in the next section still change the **global** intent set, so prefer layers for per-session flows.)

    **One list is shared.** The context of a layer is in the session, but all sessions share the list behind `active_layers`. `reset()`, `disable()` and `@resets_layers()` deactivate only the layers in that list. After a reset in one session, a reset in a second session can leave its layers active. To close the layers of the current session, call `deactivate_layer(name)` for each layer. See [ovos-workshop#836](https://github.com/OpenVoiceOS/ovos-workshop/issues/836).

    **Not the same as skill permissions.** Intent layers switch groups of *intents* on and off inside one already-active skill. Whether a skill is even allowed to participate in converse at all (whitelists, blacklists, `ConverseMode`) is a separate, coarser gate. See [Permissions & Activation Control](permissions.md).

## Managing Intents

Sometimes you might want to manually enable or disable an intent. In OVOSSkills you can do this explicitly to create stateful interactions:

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills.ovos import OVOSSkill


class RotatingIntentsSkill(OVOSSkill):

    def initialize(self):
        # the decorated intents are registered during super().__init__():
        # disable them here, or in __init__ after that call
        self.disable_intent("B.intent")
        self.disable_intent("C.intent")
        
    @intent_handler("A.intent")
    def handle_A_intent(self, message):
        # do stuff
        self.enable_intent("B.intent")
        self.disable_intent("A.intent")

    @intent_handler("B.intent")
    def handle_B_intent(self, message):
        # do stuff
        self.enable_intent("C.intent")
        self.disable_intent("B.intent")
        
    @intent_handler("C.intent")
    def handle_C_intent(self, message):
        # do stuff
        self.enable_intent("A.intent")
        self.disable_intent("C.intent")

```

> **NOTE**: `enable_intent` / `disable_intent` change the **global** intent set. These states are shared across [Sessions](session.md). For per-session gating, use [Intent Layers](#decorators) (which gate via intent context) instead.

!!! warning "Two mechanisms, similar names, different scope"

    The skill methods `self.enable_intent()` and `self.disable_intent()` are device-wide. They work by deregistering the intent and registering it again, so the effect lands on the shared pipeline registry no matter which session the calling skill was serving, and no matter whether it was serving one at all.

    The bus messages `ovos.intent.enable` and `ovos.intent.disable` (OVOS-INTENT-4 §8.5) are a different mechanism with a different scope. With the adapt and padatious pipeline plugins, each applies only to the session that its message carries. The padatious pipeline plugin stores the `session_id` with the disabled intent and excludes the intent only for utterances of that session.

    The adapt pipeline plugin adds the intent to the `blacklisted_intents` list of that session. OVOS keeps that list between messages for the `default` session only. A satellite that has its own `session_id` sends its session with each utterance. To disable an adapt intent for such a satellite, put `<skill_id>:<intent_name>` in the `blacklisted_intents` list of the session that the satellite sends. A message under the `default` session does not disable the intent for a satellite that has its own `session_id`.

    Some other plugins have a different scope. The [Model2Vec](m2v-pipeline.md) plugin applies an `ovos.intent.disable` message of the `default` session to all sessions. The [Nebulento](nebulento.md), [Palavreado](palavreado.md) and [Padacioso](padacioso.md) plugins apply each `ovos.intent.disable` message to all sessions.

    A skill method is therefore not the in-process shortcut for the bus message of nearly the same name. Reach for the bus message when one session must differ from the others, and for intent layers when a skill is walking one session through a sequence of states.

    `enable_intent` registers the intent again without its `requires_context`, `excludes_context` and `voc_blacklist` arguments. Do not call `disable_intent` and `enable_intent` on an intent that has one of these.


## State Machines

[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) also provides `IntentLayers`, to manage groups of intents together. [Advanced Decorators](decorators-advanced.md) lists the layer decorators.

`IntentLayers` work well for implementing state machines.

### The Manual way

In this example we implement the [Konami Code](https://en.wikipedia.org/wiki/Konami_Code), doing everything the manual way instead of using decorators. A start command opens the first layer. `update_layer` only records which intents belong to a layer. It does not add a gate. Each key intent below requires its `layer_<name>` token itself, so only the intent of the next step can match. A key that occurs in two layers needs one intent for each layer.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> up1: start
    up1 --> up2: up
    up2 --> down1: up
    down1 --> down2: down
    down2 --> left1: down
    left1 --> right1: left
    right1 --> left2: right
    left2 --> right2: left
    right2 --> B: right
    B --> A: b
    A --> [*]: a
```

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import intent_handler
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills.converse import ConversationalSkill

# (layer, key) in the order of the code
STEPS = [("up1", "Up"), ("up2", "Up"), ("down1", "Down"), ("down2", "Down"),
         ("left1", "Left"), ("right1", "Right"), ("left2", "Left"),
         ("right2", "Right"), ("B", "B"), ("A", "A")]


class KonamiCodeSkill(ConversationalSkill):

    def initialize(self):
        for layer, key in STEPS:
            # one intent for each layer: each one requires its layer token
            name = f"Konami_{layer}_Intent"
            intent = (IntentBuilder(name)
                      .require(f"Konami{key}Keyword")
                      .require(f"layer_{layer}")
                      .build())
            self.register_intent(intent, self.handle_key)
            self.intent_layers.update_layer(layer, [name])

    def end_code(self):
        for layer, _ in STEPS:
            self.intent_layers.deactivate_layer(layer)

    def current_step(self, session=None):
        for step, (layer, _) in enumerate(STEPS):
            if self.intent_layers.is_active(layer, session):
                return step
        return None

    @intent_handler(IntentBuilder("KonamiStartIntent").require("KonamiStartKeyword"))
    def handle_start(self, message):
        self.end_code()
        self.intent_layers.activate_layer("up1")
        self.acknowledge()

    def handle_key(self, message):
        step = self.current_step()
        if step is None:
            return
        self.intent_layers.deactivate_layer(STEPS[step][0])
        if step + 1 < len(STEPS):
            self.intent_layers.activate_layer(STEPS[step + 1][0])
            self.acknowledge()
        else:
            self.play_audio(self.find_resource("power_up.mp3", "snd"))

    def can_converse(self, message):
        # in a layer, claim every utterance without the expected key; that key goes to its intent
        step = self.current_step(SessionManager.get(message))
        if step is None:
            return False
        utterance = message.data["utterances"][0]
        return not self.voc_match(utterance, f"Konami{STEPS[step][1]}Keyword")

    def converse(self, message):
        self.speak("Wrong cheat code")
        self.end_code()
        return True

```

### Decorators

When you have many complex chained intents, `IntentLayers` often makes your work easier. A
layer is a named group of intents that you can manage at once.

Slightly more complex than the previous example, we may want to offer several "forks" on the
intent execution, enabling different intent groups depending on previous interactions.

`ovos-skill-moon-game` (a VoiceGamez title, not public) is a full voice game built with layers
on [`ConversationalGameSkill`](recipe-conversational-game.md). The smaller example below shows
the `IntentLayers` decorators on `ConversationalSkill`.

> **NOTE**: `IntentLayers` are **per-session**, gated via [intent context](context.md) ([OVOS-CONTEXT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md)), so each [voice satellite](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/) keeps its own layer context instead of all joining the same game.

```python
from ovos_bus_client.session import SessionManager
from ovos_workshop.decorators import intent_handler
from ovos_workshop.decorators.layers import layer_intent, enables_layer, \
    disables_layer, resets_layers
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills.converse import ConversationalSkill


class Apollo11GameSkill(ConversationalSkill):

    def initialize(self):
        self.playing = set()  # session ids with a game in progress
        # start with all game states disabled
        self.intent_layers.disable()

    @intent_handler(IntentBuilder("StartApollo11Intent"). \
                    optionally("startKeyword"). \
                    require("MoonGameKeyword"))
    def handle_start_intent(self, message=None):
        session_id = SessionManager.get(message).session_id
        if session_id not in self.playing:
            self.playing.add(session_id)
            self.speak_dialog("start.game")
            self.handle_intro()
        else:
            self.speak_dialog("already.started")

    @layer_intent(IntentBuilder("StopApollo11Intent"). \
                  require("stopKeyword"). \
                  optionally("MoonGameKeyword"),
                  layer_name="stop_game")
    @resets_layers()  # closes the layers in the shared list only
    def handle_game_over(self, message=None):
        session_id = SessionManager.get(message).session_id
        if session_id in self.playing:
            self.playing.discard(session_id)
            self.speak_dialog("stop.game")

    @enables_layer(layer_name="guard")
    @enables_layer(layer_name="stop_game")
    def handle_intro(self):
        self.speak_dialog("reach_gate")
        self.speak_dialog("guard")
        self.speak_dialog("present_id", expect_response=True)

    @layer_intent(IntentBuilder("Yes1Apollo11Intent").require("yesKeyword"),
                  layer_name="guard")
    def handle_yes1(self, message=None):
        self.speak_dialog("guard_yes")
        self.briefing_question1()

    @layer_intent(IntentBuilder("No1Apollo11Intent").require("noKeyword"),
                  layer_name="guard")
    @enables_layer(layer_name="guard2")
    @disables_layer(layer_name="guard")
    def handle_no1(self, message=None):
        self.speak_dialog("guard_no")
        self.speak_dialog("present_id", expect_response=True)
        
    # (...) more intent layers
    
    def can_converse(self, message):
        session = SessionManager.get(message)
        if session.session_id not in self.playing:
            return False
        # converse runs before adapt: claim only what no intent of this skill matches
        return not self.skill_will_match(
            message.data["utterances"][0], message.data.get("lang"),
            timeout=0.3, session=session,
            exclude_pipeline=["converse", "common_qa", "common-query",
                              "common_query", "fallback"])

    def converse(self, message):
        # (...)
        # take corrective action when no intent matched
        if self.intent_layers.is_active("guard") or \
                self.intent_layers.is_active("guard2"):
            self.speak_dialog("guard_dead")
            self.handle_game_over(message)
        # (...)
        else:
            self.speak_dialog("invalid.command", expect_response=True)
        return True

```

### Under the hood

`self.intent_layers` is an instance of `IntentLayers`
(`ovos_workshop.decorators.layers.IntentLayers`), created in `OVOSSkill.__init__` and bound
to the skill during `bind()` — so it is always available by the time your skill code runs,
decorator or not (which is why the "Manual way" above can call `update_layer` from
`initialize()`).

A layer is **not** a separate matching mechanism. It's a named group of intents mapped to a
single synthetic [intent context](context.md) token (`layer_<name>`, prefixed internally with
the skill id). The `@layer_intent` decorator makes each IntentBuilder intent it registers *require* that token. An intent registered by hand, or a `.intent` file, is gated only when it requires the token itself.

To gate a `.intent` file, declare the token with `requires_context` and register the layer name.
`activate_layer` does nothing for a name that no `@layer_intent` and no `update_layer` call
registered.

```python
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills.ovos import OVOSSkill


class PassSkill(OVOSSkill):

    def initialize(self):
        self.intent_layers.update_layer("guard")

    @intent_handler("show.pass.intent", requires_context=["layer_guard"])
    def handle_show_pass(self, message):
        self.speak_dialog("show.pass")
```

For a gated intent:

- `activate_layer("guard")` calls `self.set_context(...)` for the layer's token. The layer's
  intents become matchable.
- `deactivate_layer("guard")` calls `self.remove_context(...)`. They stop matching again.
- The intents themselves stay registered with the intent service for the skill's whole
  lifetime. Only whether their required context is present changes. There's no
  detach/re-attach churn.

!!! warning "A layer expires"
    `activate_layer` writes a context entry that expires after `context.timeout` minutes (default
    `2`, in the `context` section of `mycroft.conf`). After that time the layer intents do not
    match, although the skill did not deactivate the layer. A new `activate_layer` call starts
    the time again. See
    [ovos-workshop#835](https://github.com/OpenVoiceOS/ovos-workshop/issues/835).

    A call outside a message handler, for example from `initialize()`, writes only the default
    session. Activate a layer from a handler of the session that needs it.

Because layer state rides on intent context, and intent context is per-session, each
[voice satellite](https://jarbashivemind.github.io/HiveMind-community-docs/satellites/)
talking to a shared skill has its own layer context. The `active_layers` list is not per
session: all sessions share it.

---
**Read next:** [Permissions & Activation Control](permissions.md)
**Related:** [Context](context.md) · [Intent Design](intents.md) · [Converse](converse.md) · [Decorators](decorators.md) · [Advanced Decorators](decorators-advanced.md) · [Conversational game recipe](recipe-conversational-game.md) · [Adapt Pipeline](adapt-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md)
