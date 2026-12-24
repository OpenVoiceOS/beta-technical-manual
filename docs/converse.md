# Converse

<!-- agent-hint
covers: the skill-side converse API (ConversationalSkill, conversational_intent, the active skill list)
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: converse-pipeline.md
-->

!!! info "Which page do you want?"
    Read on for the skill-side `converse()` API. [Converse Pipeline](converse-pipeline.md)
    covers the pipeline stage that dispatches to it. [Session](session.md) covers session
    state. [Layers](layers.md) covers intent layers. [Permissions](permissions.md) covers
    activation control. Just want to ask one blocking yes/no question and get the answer in
    the same handler? You don't need `converse()` at all — use `ask_yesno()` /
    `get_response()`, covered in [Statements and Prompts](prompts.md).

!!! abstract "In a nutshell"
    Normally a skill answers one request and then forgets about you. "Converse" lets a skill stay in the conversation for a little while after it has spoken, so it can catch a quick follow-up like "yes", "no", "thanks", or "the red one" that only makes sense as a reply. This is the difference between a one-off answer and a short back-and-forth chat. See [Converse Pipeline](converse-pipeline.md) for how this feature is implemented as a pipeline plugin inside [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core). The skill API is in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop). New terms are explained in the [Glossary](glossary.md).

??? info "📐 Formal specification"
    Converse is specified by **[OVOS-CONVERSE-1 — Active Handlers & Interactive Response](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md)** (a formal [architecture spec](architecture-specs.md)). A skill that was active a short time ago stays on the session's **converse-handler list** (`session.converse_handlers`, called the *Active Skills List* below). It is separate from `session.active_handlers`, the recency list that the stop cascade reads. See [Converse Pipeline](converse-pipeline.md) for the mapping of spec names to code. The "wait for the next reply" feature (the response window) is the session field `session.response_mode`, delivered via the reserved `intent_name` **`response`**. Both `converse` and `response` are reserved names no skill may register. The list and the response window are **session-resident state** that rides every message. This is why session-aware skills behave correctly across satellites.

    ```mermaid
    sequenceDiagram
        participant U as User
        participant P as Converse pipeline plugin
        participant S as Skill (active)
        participant O as Orchestrator
        U->>P: new utterance
        P-->>S: ovos.converse.ping (broadcast)
        P->>S: <skill_id>.converse.ping (legacy, per skill)
        S-->>P: ovos.converse.pong (or legacy skill.converse.pong)
        alt skill claims
            P->>O: Match(match_type=converse:skill)
            O->>P: dispatch converse:skill
            P->>S: <skill_id>.converse.request
        else no claim
            P->>O: fall through to intent pipeline
        end
    ```

    *Diagram:* The sequence starts with a new user utterance. If the skill claims the turn, the orchestrator dispatches `converse:skill` and the converse plugin sends `<skill_id>.converse.request` to the skill. If not, the utterance falls through to the intent pipeline.

!!! note "`stop` is a reserved name too"
    `stop` is a reserved `intent_name` alongside `converse` and `response` (OVOS-STOP-1 §2).
    Some dispatches do not push the skill onto `session.active_handlers` and send no
    `{skill_id}.activate`. `ovos-core` identifies a `stop` dispatch by its intent name. It
    identifies converse, `get_response()` and common-query dispatches by the pipeline that
    produced the match. A fallback dispatch does push the skill. A global stop pushes the stop
    plugin's own id. See [Life of an Utterance](life-of-an-utterance.md) and
    [Intent Service](intent-service.md).

**What / why (beginners):** `converse()` lets a skill keep listening after it has just spoken, without registering a new intent for every possible follow-up. Once your skill runs, it goes onto the **Active Skills List** for a few minutes. While it is there, `ovos-core` asks its `can_converse()` method about each new utterance before normal intent parsing. When the answer is `True` and `ovos-core` chooses the skill, its `converse()` method receives the utterance. This is how you handle "yes / no / thanks / the red one" replies that only make sense right after your skill acted.

Each [Skill](skill-design-guidelines.md) that subclasses `ConversationalSkill` defines `can_converse()` and `converse()`. While the skill is recently active, `ovos-core` asks `can_converse()` about each new utterance that reaches the converse stage. `converse()` runs only when `can_converse()` returns `True` and `ovos-core` chooses this skill.

The converse method expects a single argument, a standard `Message` object, the same object an intent handler receives. Name it `message`, because the skill passes it by name.

`ovos-core` consumes the utterance when it chooses the skill, before `converse()` runs. Intent parsing does not run, whatever `converse()` returns. Return `True` by convention.

!!! warning "Requires `ConversationalSkill`"
    `converse()`, `activate()`, `deactivate()`, `handle_activate()`/`handle_deactivate()`, and
    `@conversational_intent` are **not** available on the plain `OVOSSkill` base class. Subclass
    [`ConversationalSkill`](skill-classes-reference.md#conversationalskill)
    (`from ovos_workshop.skills.converse import ConversationalSkill`) instead
    to use any of these features.

!!! note "A second gate sits in front of `converse()`"
    Being on the Active Skills List is necessary but not sufficient. Whether a skill is allowed
    to converse **at all** is a separate, coarser control — `ConverseMode` and the converse
    whitelist/blacklist — covered on [Permissions & Activation Control](permissions.md). If
    `converse()` never fires even though your skill is active, check that gate first.

## Basic usage

This example extends the Ice Cream Skill from [Asking the User for Responses](prompts.md), adding a converse method to catch any brief statement of thanks that might directly follow an order.

```python
from ovos_workshop.skills.converse import ConversationalSkill
from ovos_workshop.decorators import intent_handler


class IceCreamSkill(ConversationalSkill):
    def initialize(self):
        self.flavors = ['vanilla', 'chocolate', 'mint']

    @intent_handler('request.icecream.intent')
    def handle_request_icecream(self, message):
        self.speak_dialog('welcome')
        selection = self.ask_selection(self.flavors, 'what.flavor')
        if selection is None:
            return
        self.speak_dialog('coming_right_up', {'flavor': selection})

    def can_converse(self, message):
        return self.voc_match(message.data['utterances'][0], 'Thankyou')

    def converse(self, message):
        self.speak_dialog("you-are-welcome")
        return True

```

In this example:

1. A user might request an ice cream, which `handle_request_icecream()` handles.


2. The skill is added to the system Active Skill list for up to 5 minutes.


3. While the skill is considered active, `ovos-core` asks it about each new utterance. `can_converse` answers that question, before `converse()` can run. It is abstract on `ConversationalSkill`, so a skill that leaves it undefined never claims an utterance and `converse()` never runs. Any skill that overrides `converse()` must also override `can_converse`, as this example does.


4. If the user follows up with a pleasantry such as "Hey Mycroft, thanks", `can_converse` matches this vocab against the `Thankyou.voc` file in the skill and returns `True`. ovos-core stops the pipeline and calls `converse()`, which speaks the contents of the `you-are-welcome.dialog` file. The intent parsing service never triggers.


5. For any utterance that does not match, `can_converse` returns `False`. Another active skill can claim the utterance. If none does, normal intent parsing handles it.

!!! warning "The decision is in `can_converse`"
    ovos-core stops the pipeline when `can_converse` returns `True`. It does not read the return value of `converse()`. Thus `return False` inside `converse()` does not pass the utterance on. Put every check that decides whether the skill handles the utterance in `can_converse`.


!!! warning "`can_converse` must be fast"
    `ovos-core` waits at most 0.5 seconds for the answers of all active skills. A skill that answers later does not get the utterance. Do not make slow network or model calls in `can_converse`.


!!! warning
    Skills that are not [Session](session.md) aware may behave unpredictably with [voice satellites](satellites.md) (see the [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/)). See the [parrot skill](https://github.com/OpenVoiceOS/ovos-skill-parrot/) for an example.


## Active Skill List

A Skill is considered active if it has been called in the last 5 minutes. This window is the
`skills.converse.timeout` config value (default `300` seconds) and can be changed in
`mycroft.conf`:

```jsonc
{
  "skills": {
    "converse": {
      "timeout": 300
    }
  }
}
```

Note the nesting. `ConverseService` reads `skills.converse` only when its own
`intents.ovos-converse-pipeline-plugin` section is empty. If you set any key in that section,
`ConverseService` ignores `skills.converse`, so keep the converse settings in one place (see
[Permissions & Activation Control](permissions.md)). Per-skill overrides of the window go in the
`skill_timeouts` mapping, next to `timeout`.

`ConversationalSkill.activate()` accepts a `duration_minutes` argument, but `ovos-core` does not
read it. The window is always `timeout`, or the skill's `skill_timeouts` entry.

`ovos-core` asks all active skills at the same time. When more than one skill claims an utterance,
the most recently active one gets it. A skill that waits for a `get_response()` answer is the
exception: it gets the utterance without a poll.

As an example, a user speaks the following commands:

> Hey Mycroft, set a timer for 10 minutes
>
> Hey Mycroft, what's the weather

For "what's the weather", `ovos-core` asks the Timer Skill's `can_converse()`. It returns `False`, so the utterance goes to normal intent parsing, which calls the Weather Skill.

The Weather Skill is then at the front of the Active Skills List. For the next utterance, `ovos-core` asks both skills:

- If both return `True`, `WeatherSkill.converse()` runs.


- If only the Timer Skill returns `True`, `TimerSkill.converse()` runs.


- If neither returns `True`, normal intent parsing handles the utterance.

When does a skill become active?

1. **Before** an intent is called, the skill is **activated**.


2. When a fallback skill is chosen, it is **activated** right **before** its fallback handler runs, whatever the handler returns.


3. When a skill is chosen to converse or to receive a `get_response()` answer, its place on the list is **refreshed** right **before** the handler runs, whatever the handler returns.


4. A skill can activate or deactivate itself at any time.

!!! warning "Alpha channel only"
    `session.converse_handlers`, `session.response_mode`, and the activation, selection and removal rules on this page describe prerelease `ovos-core`. Stable `ovos-core` 2.x keeps one list, `session.active_skills`, and sends only the per-skill `{skill_id}.converse.ping`. It activates a skill when it dispatches an intent or a converse match to it. It does not activate a fallback skill. When more than one skill claims an utterance, the skill that answers the ping first gets it, not the most recently active one. A global stop does not clear the list, and a list request does not remove expired skills.

## Making a Skill Active

There are occasions where a user has not triggered a skill, but it should still be considered "Active".

In the case of our Ice Cream Skill, we might have a function that runs when the customer's order is ready.
At this point, we also want to be responsive to the customer's thanks, so we call `self.activate()` to manually add our skill to the front of the Active Skills List.

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills.converse import ConversationalSkill


class IceCreamSkill(ConversationalSkill):
    def on_order_ready(self, message):
        self.activate()
        
    def handle_activate(self, message: Message):
        """
        Called when this skill is activated.
        Override this method to do any optional preparation.
        @param message: `{self.skill_id}.activate` Message
        """
        self.log.info("Skill has been activated")

```

## Deactivating a Skill

`ovos-core` removes a skill from the Active Skills List when the skill was not active for more than `timeout` seconds (default `300`). A skill that waits for a `get_response()` answer stays on the list. The removal happens at the next utterance or list request. It sends no bus message, so `handle_deactivate()` does not run on a timeout. To keep a skill on the list longer, set `skills.converse.skill_timeouts`.

`handle_deactivate()` runs when a deactivation request removes the skill, for example after `self.deactivate()`. A global stop also clears the list without this call. Do not depend on `handle_deactivate()` to clean up after an abandoned conversation.

A skill can react to an explicit deactivation to clean up state:

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills.converse import ConversationalSkill


class TidySkill(ConversationalSkill):

    def handle_deactivate(self, message: Message):
        self.log.info("Skill was deactivated")

```

A skill can also deactivate itself at any time.

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills.converse import ConversationalSkill


class LazySkill(ConversationalSkill):

    def handle_intent(self, message: Message):
        self.speak("leave me alone")
        self.deactivate()

```

## Conversational Intents

Skills can have extra intents valid while they are active. Those intents are internal and not part of the main intent system. They run only after `can_converse` returns `True` and `ovos-core` chooses the skill, so a skill with conversational intents must define `can_converse`. The skill then checks its `@conversational_intent` handlers first. If none of them matches, its `converse()` method runs. All of this happens before the utterance reaches the Adapt and Padatious pipeline.

The [`@conversational_intent` decorator](decorators.md#conversational_intent) defines converse intent handlers.

These intents only trigger after an initial interaction. They are essentially follow-up questions.

!!! warning "Alpha channel only"
    `@conversational_intent` needs prerelease `ovos-workshop` (`pip install -U --pre ovos-workshop`). On stable `ovos-workshop`, a skill that uses the decorator fails to load. On the stable channel, check the utterance in `can_converse()` and handle it in `converse()`.

```python
from ovos_workshop.skills.converse import ConversationalSkill
from ovos_workshop.decorators import intent_handler, conversational_intent


class DogFactsSkill(ConversationalSkill):

    @intent_handler("dog_facts.intent")
    def handle_intent(self, message):
        fact = "Dogs sense of smell is estimated to be 100,000 times more sensitive than humans"
        self.speak(fact)

    @conversational_intent("another_one.intent")
    def handle_followup_question(self, message):
        fact2 = "Dogs have a unique nose print,  making each one distinct and identifiable."
        self.speak(fact2)

    def can_converse(self, message):
        # claim only the follow-up phrases; list them in AnotherOne.voc
        return self.voc_match(message.data['utterances'][0], 'AnotherOne')

    def converse(self, message):
        # runs when can_converse is True and no conversational intent matched
        self.speak("Ask me for another one")
        return True

```
> **NOTE**: Only works with `.intent` files. [Adapt](adapt-pipeline.md)/keyword intents are NOT supported.

> Two skill settings control the match. `min_intent_conf` (default `0.5`) is the lowest confidence that triggers a conversational intent. `strict_intents` (default `false`) turns fuzzy matching off when it is `true`.

A more complex example: a game skill that allows saving or exiting the game only during playback. The `playing` attribute and the `start_game`, `exit_game`, `save_game` and `game_over` methods are the game's own code.

```python
from ovos_workshop.skills.converse import ConversationalSkill
from ovos_workshop.decorators import intent_handler, conversational_intent


class MyGameSkill(ConversationalSkill):

    @intent_handler("play.intent")
    def handle_play(self, message):
        self.start_game(load_save=True)

    @conversational_intent("exit.intent")
    def handle_exit(self, message):
        self.exit_game()

    @conversational_intent("save.intent")
    def handle_save(self, message):
        self.save_game()
        
    def handle_deactivate(self, message):
        self.game_over() # runs on an explicit deactivation, not on a timeout

    def can_converse(self, message):
        return self.playing

    def converse(self, message):
        # can_converse returned True: handle the utterance fully
        return True

```

> **NOTE**: If these intents trigger, they are called **INSTEAD** of `converse`.

---
**Read next:** [Session Aware Skills](session.md)
**Related:** [Permissions & Activation Control](permissions.md) · [Context](context.md) · [Asking the User for Responses in OVOS Skills](prompts.md) · [Fallback Skill](fallbacks.md)

**Recipes:** [Continuous conversation](recipe-multi-turn-conversation.md) · [A voice game](recipe-conversational-game.md)

