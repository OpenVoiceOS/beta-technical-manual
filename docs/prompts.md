# Asking the User for Responses in OVOS Skills

<!-- agent-hint
covers: speak(expect_response=True), get_response, ask_yesno, ask_selection, retries, timeouts, and a stop during a question
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-YesNo-plugin:ovos_yes_no/__init__.py, OpenVoiceOS/ovos-option-matcher-fuzzy-plugin:ovos_option_matcher_fuzzy/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/stop_service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: converse.md
-->

!!! abstract "In a nutshell"
    Sometimes a skill needs to ask the user something back: "which flavor?", "are you sure?",
    "pick one of these". An OVOS skill has four built-in ways to do that: an
    open-ended question, a specific question that captures the reply (`get_response`), a yes/no
    question (`ask_yesno`), and a multiple-choice question (`ask_selection`). OVOS keeps the
    microphone open and parses the answer for you. For the *design* side, when to ask versus
    just tell the user, see the [Skill Design Guidelines](skill-design-guidelines.md).

??? info "📐 Formal specification"
    Asking the user back is the spec's **response mode**, defined by
    **[OVOS-CONVERSE-1: Active Handlers and Interactive Response](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md)**.
    When a handler enters response mode (it sets `session.response_mode`), the
    orchestrator suspends normal intent matching and routes the *next*
    utterance straight back to that handler as the awaited reply. This is the
    interactive-response window.

    The methods below (`get_response`, `ask_yesno`, `ask_selection`) are the
    skill-API surface over this one session-resident mechanism. For the full
    set see the **[spec index](architecture-specs.md)**.

OVOS provides several built-in methods for engaging users in interactive conversations. These include asking open-ended questions, confirming yes/no responses, and offering multiple-choice selections, all handled in a natural, voice-first way.

Here we look at how to implement the most common ways of asking the user for input. For more information on conversation design see
the [Skill Design Guidelines](skill-design-guidelines.md).

---

## Usage Guide

Here's how to ask the user for different kinds of input in your OVOS skills:

`get_response`, `ask_yesno` and `ask_selection` are methods of `OVOSSkill` in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop).

### 1. Open-Ended Questions

Let the user respond freely, either to trigger another skill or to handle the response with a custom intent.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class AskMeSkill(OVOSSkill):
    @intent_handler('ask_me_something.intent')
    def handle_ask_me(self, message):
        self.speak_dialog('what.would.you.like', expect_response=True)

```

> `expect_response=True` keeps the mic open after speaking, so the response can be handled by OVOS's intent pipeline.

---

### 2. Request Extra Information with `get_response()`

Use this to ask a specific question and directly capture the user's reply.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class IceCreamSkill(OVOSSkill):
    @intent_handler('set.favorite.intent')
    def handle_set_favorite(self, message):
        favorite_flavor = self.get_response('what.is.your.favorite.flavor')
        if favorite_flavor is None:
            return
        self.speak_dialog('confirm.favorite.flavor', {'flavor': favorite_flavor})

```

**Optional `get_response()` arguments:**

- `data`: Dictionary to format the dialog file (default `None`)


- `validator`: A function `(str) -> bool` to check if the user response is valid


- `on_fail`: A fallback string to say if validation fails, or a callable that receives the list of transcriptions and returns that string


- `num_retries`: How many silent answers in a row stop the question (default `-1`). With `0` or `1`, the first silent answer stops it. A silent answer opens the microphone again and does not repeat the question. An answer that fails validation causes a reprompt and sets the count to zero.

!!! warning "Alpha channel only"
    With `num_retries=-1`, the prerelease of `ovos-workshop` stops the question after two silent
    answers. In the stable `ovos-workshop`, silence never stops the question with `-1`.

Each prompt waits `skills.get_response_timeout` seconds (default `20`) for an answer. The wait
starts again when the listener starts or ends a recording. An answer that fails validation has no
limit. The skill asks again until the answer is valid, the user says a cancel phrase, the silent
answers reach the `num_retries` limit, or a stop or a `mycroft.skills.abort_question` message
arrives.

!!! warning "Alpha channel only"
    In the prerelease of `ovos-workshop`, each prompt of one call opens a fresh response window. A
    reprompt after a rejected or missing answer sets a new expiry for the skill, so a late answer
    in the same call still reaches `get_response()` (OVOS-CONVERSE-1 §5.2).

`get_response()` returns the matched utterance as a `str`. If the `validator` returns a true
value other than `True`, for example a parsed number, `get_response()` returns that value. It
returns `None` when it captures no valid answer. It also returns `None` when the user says a
cancel phrase from `cancel.voc`. In English, the phrases are "cancel", "nevermind" and "forget
it".

The first argument is the dialog to speak. If you give no dialog, the skill starts to listen at
once.

`get_response()` suspends the converse channel for this skill until the user responds or a
timeout is hit. To end a pending question from outside the handler, emit
`mycroft.skills.abort_question` in the same session. The data key `skill_id` is optional.
`get_response()` then returns `None`. Do not raise
[`AbortQuestion`](decorators-advanced.md#killable-abortable-decorators) in a `validator` or
`on_fail` function, because `get_response()` then does not return `None` to the handler.

!!! warning "A stop cancels a pending `get_response()`"
    Calling `get_response()` puts this skill in response mode for the session, the same state
    [Stop](stop-pipeline.md) checks. When a stop for this skill arrives in the same session,
    `get_response()` returns `None` at once. The return value of `stop()` and `stop_session()`
    has no effect on this. Treat a `None` return as "no answer", whether it came from a stop,
    silence, or a cancel phrase. The return value alone does not show which one it was.

!!! warning "Alpha channel only"
    In the prerelease of `ovos-workshop`, a global stop (`ovos.stop`) in the same session also ends
    a pending `get_response()`.

For a full example with a `validator`, see
[Validated slot collection](recipe-validated-get-response.md).

---

### 3. Yes/No Questions with `ask_yesno()`

Detects affirmations or negations from user responses.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class IceCreamSkill(OVOSSkill):
    @intent_handler('do.you.like.intent')
    def handle_do_you_like(self, message):
        likes_ice_cream = self.ask_yesno('do.you.like.ice.cream')
        if likes_ice_cream == 'yes':
            self.speak_dialog('does.like')
        elif likes_ice_cream == 'no':
            self.speak_dialog('does.not.like')
        else:
            self.speak_dialog('could.not.understand')

```

**Behavior:**

- Returns `"yes"` or `"no"` for matching phrases.


- Returns the full utterance if unclear.


- Returns `None` if no valid response is detected.

!!! warning "Alpha channel only"
    The stable `ovos-workshop` always uses `ovos-solver-yes-no-plugin`. In the prerelease of
    `ovos-workshop`, yes/no detection is a pluggable OPM [agent plugin](agent-plugins.md)
    (group `opm.agents.yesno`). Set the `ask_yesno_plugin` setting for one skill, or
    `skills.ask_yesno_plugin` in `mycroft.conf` for all skills. The default is
    [`ovos-yes-no-plugin`](https://github.com/OpenVoiceOS/ovos-YesNo-plugin). When the plugin
    does not load, the skill uses the bundled `HeuristicYesNoEngine`, a heuristic engine that
    understands complex affirmations and denials, even double negations.

Example mappings:

| User Says                        | Detected As |
|----------------------------------|--------------|
| "yes"                            | yes          |
| "no"                             | no           |
| "don't think so"                 | no           |
| "that's affirmative"             | yes          |
| "no, but actually, yes"          | yes          |
| "yes, but actually, no"          | no           |
| "correct, he is lying"            | yes          |
| "beans"                           | no match: `ask_yesno()` returns "beans" |

??? example "More mappings: the plugin handles double negatives and indirect answers"
    | User Says                        | Detected As |
    |----------------------------------|--------------|
    | "yes, yes, yes, but actually, no" | no            |
    | "please"                          | yes           |
    | "please don't"                    | no            |
    | "no! please! I beg you"           | no            |
    | "yes, i don't want it for sure"   | no            |
    | "please! I beg you"               | yes           |
    | "i want it for sure"              | yes           |
    | "obviously"                       | yes           |
    | "indeed"                          | yes           |
    | "no, I obviously hate it"         | no            |
    | "that's certainly undesirable"    | no            |
    | "yes, it's a lie"                 | yes           |
    | "no, it's a lie"                  | no            |
    | "he is lying"                     | no            |
    | "it's a lie"                      | no            |
    | "you are mistaken"                | no            |
    | "that's a mistake"                | no            |
    | "wrong answer"                    | no            |
    | "it's not a lie"                  | yes           |
    | "he is not lying"                 | yes           |
    | "you are not mistaken"            | yes           |
    | "you are not wrong"               | yes           |

---

### 4. Multiple-Choice Questions with `ask_selection()`

Let users choose from a list of options, by name or number.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class IceCreamSkill(OVOSSkill):
    def initialize(self):
        self.flavors = ['vanilla', 'chocolate', 'mint']

    @intent_handler('request.icecream.intent')
    def handle_request_icecream(self, message):
        self.speak_dialog('welcome')
        selection = self.ask_selection(self.flavors, 'what.flavor')
        if selection is None:
            return
        self.speak_dialog('coming_right_up', {'flavor': selection})

```

**Optional arguments:**

- `min_conf` (float): Minimum confidence threshold for fuzzy matching (default `0.65`)


- `numeric` (bool): If `True`, speak the list with numbered options (default `False`)


- `num_retries` (int): How many silent answers in a row stop the question, as in `get_response()` (default `-1`). If a reply matches no option, `ask_selection()` does not ask again. It returns `None`.


- `data` (dict): Fills the dialog, as in `get_response()` (default `None`)

The skill speaks the options first and the dialog after them. `ask_selection()` returns the
selected list element, or `None` if nothing matched. User responses like "chocolate", "the second
one", or "option three" are all supported.

A list with one item returns that item with no question. An empty list returns `None`. A value
that is not a `list` raises `ValueError`.

!!! warning "Alpha channel only"
    The prerelease of `ovos-workshop` matches the reply with a pluggable OPM
    [agent plugin](agent-plugins.md) (group `opm.agents.option_matcher`). Set the
    `ask_selection_plugin` setting for one skill, or `skills.ask_selection_plugin` in
    `mycroft.conf` for all skills. The default is
    [`ovos-option-matcher-fuzzy-plugin`](https://github.com/OpenVoiceOS/ovos-option-matcher-fuzzy-plugin).
    The stable `ovos-workshop` loads no plugin for this.

---

## Technical Notes

- All methods handle microphone activation and parsing behind the scenes.


- OVOS automatically integrates with the intent pipeline to resolve follow-up responses.


- These interactions are designed to support natural dialogue flows, validating and re-asking as needed.

---

## Tips

- Always confirm user input when using `get_response()` or `ask_selection()` for clarity.


- Use `validator` with `get_response()` to catch unclear or unwanted input.


- Use `ask_yesno()` for quick binary decisions, but gracefully handle unexpected answers.

---
**Read next:** [Continuous Conversation](converse.md)
**Related:** [Intent Design](intents.md) · [Converse](converse.md) · [Session Aware Skills](session.md) · [Statements](statements.md) · [Continuous conversation recipe](recipe-multi-turn-conversation.md)

