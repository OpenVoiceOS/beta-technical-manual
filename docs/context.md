# Context

<!-- agent-hint
covers: Intent context on a session, the requires_context and excludes_context gates, set_context, cross-skill context and context decay.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/context.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, OpenVoiceOS/architecture:intent-context.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: session.md
-->

!!! abstract "In a nutshell"
    Normally each thing you say to your assistant is treated on its own, with no memory of the last sentence. Conversational context is the short-term memory that lets you ask a follow-up like "where's *he* from?" right after "how tall is John Cleese?" The assistant remembers you were talking about Cleese and fills in the blank. Skill authors mark which details to remember. That memory is kept separate for each ongoing conversation, so different people or devices don't get mixed up. See [Skill design guidelines](skill-design-guidelines.md) or the [Glossary](glossary.md).

??? info "📐 Formal specification"
    Intent context is specified by **[OVOS-CONTEXT-1 — Intent Context](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md)**, the *declarative* gating primitive over **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)** (its imperative complement is the converse plugin, **[OVOS-CONVERSE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md)**, see [Converse Pipeline](converse-pipeline.md)). See the [spec index](architecture-specs.md).

    **The spec model: a decaying per-session store that *gates* matching.** In CONTEXT-1 terms, intent context is the field **`session.intent_context`**, a flat map of **entries**, each `{value, expires_at?, turns_remaining?}`. An entry can carry a decay field. An entry with neither `expires_at` nor `turns_remaining` stays until it is removed or the session ends. By default, `set_context`, `set_cross_skill_context` and the `add_context` handler set `expires_at` from `context.timeout`. When `context.timeout` is `0` or less, they set no expiry. The [orchestrator](intent-service.md) prunes dead entries before each match round and decrements `turns_remaining` after it (CONTEXT-1 §4), so a confirmation flag set with `turns_remaining: 1` lives for exactly the next utterance. An intent **gates** on context by declaring **`requires_context`** (match only while a key is live) and/or **`excludes_context`** (match only while a key is absent). These are normative across every intent engine (CONTEXT-1 §6/§6.1). Keys are **scoped by shape**: a bare key like `person` is **shared** (cross-skill), and a prefixed key `<skill_id>:flag` is **private** to that owner. Bare-string `requires_context` entries default to private scope, the safe default, so a foreign skill's shared `person` can never accidentally satisfy a private gate. You must write `{key: person, scope: shared}` to read across skills.

    **Four different things called 'context': do not conflate them.** CONTEXT-1 §1.1 is explicit that the word *context* names four unrelated things:

    | Name | What it is | JSON path |
    |---|---|---|
    | `Message.context` | the bus-envelope metadata on every Message (routing keys, the `session` carrier) | `context` |
    | `session.intent_context` | the field *inside* the session that holds context entries | `context.session.intent_context` |
    | **intent context** (the term) | the decaying key/value state itself — the entries in that field | (entries of the above) |
    | `Match.slots` | the slot map produced *at match time* for one dispatch | `data.slots` |

    The sections below cover the third (and the field that holds it). It is not `Message.context`, and a context entry is not a `Match.slot`. CONTEXT-1 §7's context-supplied-slot rule is the bridge, and it is independent of `requires_context`. A live, non-null entry whose key is the name of a slot or vocabulary of the intent is a candidate for that slot. A private `<skill_id>:k` entry has precedence over a shared `k` entry. `requires_context` and `excludes_context` only gate the match. This is exactly the "remember which person" mechanism below.

    **A capped store.** CONTEXT-1 §2 says the orchestrator SHOULD enforce a maximum
    live-entry count per session, evicting the entry closest to natural expiry when a write
    would exceed it. [`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools) ships the eviction helper with
    `DEFAULT_MAX_ENTRIES = 1024`, but [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) does not call it. The only
    bound on the store is entry expiry. Either way this is a safety bound, not a limit a
    skill author needs to plan around.

    **When context and the utterance both fill a slot, the utterance wins.** CONTEXT-1 §7 only
    fills a slot from context when the utterance itself left it empty; a value the matcher
    already extracted from what the user said is never overridden by a stored context entry.

Conversational context makes voice interactions feel more natural. The assistant keeps track of the subject you are discussing, so you do not have to repeat it.

!!! warning "Alpha channel only"
    The `requires_context` and `excludes_context` gates, the `session.intent_context` field and
    the `turns_remaining` and `expires_at` arguments need prerelease packages. Install them with
    `pip install -U --pre -U ovos-core ovos-workshop ovos-adapt-parser ovos-padatious`. If you use the
    M2V pipeline, also run `pip install -U --pre -U ovos-m2v-pipeline`: the gate filter inside its
    matcher needs a prerelease. A stable install has `set_context`, `remove_context`,
    `set_cross_skill_context` and the Adapt `.require()` path, on `Session.context`.

**What works in a skill**: the declarative `requires_context=`/`excludes_context=`
kwargs on `@intent_handler` (on any intent, see below), a blocking prompt,
`ask_yesno()`/`get_response()` (see [Statements and Prompts](prompts.md)), keeping the skill in
the conversation with [`converse()`](converse.md), or the Adapt path: `self.set_context()` plus
`IntentBuilder('MyIntent').require('MyKeyword')` (the [TeaSkill example](#using-context-to-enable-intents) below).

`requires_context` and `excludes_context` gate matching in both the
[Adapt](adapt-pipeline.md) and [Padatious](padatious-pipeline.md) pipelines, as CONTEXT-1 §6
requires of every intent engine. Adapt gates keyword intents. Padatious gates template intents,
carrying the two declarations on the intent registration payload and dropping any candidate
whose gate is not satisfied against `session.intent_context` at match time.

Part of the `data` of an `ovos.intent.register.template` message with a gate:

```json
{
  "skill_id": "context.skill",
  "intent_name": "guarded",
  "lang": "en-US",
  "samples": ["do the guarded thing"],
  "requires_context": ["confirming"],
  "excludes_context": ["muted"]
}
```

The private/shared scoping rules are identical on both sides: a bare key gates privately
against the registering `skill_id`, and reading a shared key needs the explicit
`{"key": "person", "scope": "shared"}` form.

`@intent_handler` carries the declaration side too, on any
intent, adapt or file-registered:

```python
from ovos_workshop.decorators import intent_handler

@intent_handler("guarded.intent",
                 requires_context=["confirming"],
                 excludes_context=["muted"])
def handle_guarded(self, message):
    ...
```

The declaration reaches every engine, but each engine gates on it independently: the template
engines ([Padatious](padatious-pipeline.md), [Padacioso](padacioso.md), [M2V](m2v-pipeline.md)) filter candidates against `session.intent_context` at match
time, and so does Adapt, whose keyword matcher stores each intent's declared
`requires_context`/`excludes_context` at registration and admits a candidate only when the gate
is satisfied (OVOS-CONTEXT-1 §6/§6.1). Adapt also keeps its own separate legacy mechanism
(`.require()` on a context keyword, the TeaSkill example below) for gating, so a skill can
use either the declarative kwargs or `.require()`.

!!! danger "A bare-string entry silently never matches a shared entry"
    A bare string like `requires_context=["prev_dialog"]` resolves to **private** scope, keyed
    to the declaring skill (the safe default). If the context entry was stored with
    `scope: "shared"`, or by a different skill's private key, the gate never sees it. This is
    not a crash or a warning. The intent just never matches. Use the long form,
    `requires_context=[{"key": "prev_dialog", "scope": "shared"}]`, to read an entry another
    skill wrote as shared.

Context lives on the per-conversation [Session](session.md), in `Session.intent_context`. It
is **session-scoped**, not a single global store, so concurrent users and devices keep
separate context.

`Session.context` resolves as a read/write view projected over `intent_context`, kept
for legacy code: reads project from the canonical map and legacy writes
(`inject_context`, `update_context`, `remove_context`, `clear_context`) fold back into it,
so legacy mutation calls take effect. Touching it warns. Write to
`intent_context` directly.

---

## Follow-up questions

### Keyword Contexts

> How tall is John Cleese?

`"John Cleese is 196 centimeters"`

> Where's he from?

`"He's from England"`

Context is added manually by the **[Skill](skill-design-guidelines.md)** creator using either the `self.set_context()` method or the [`@adds_context()` decorator](decorators.md#context-decorators).

Consider the following intent handlers:

```python
    @intent_handler(IntentBuilder('LengthIntent').require('PythonPerson').require('Length'))
    def handle_length(self, message):
        python = message.data.get('PythonPerson')
        self.speak(f'{python} is {length_dict[python]} cm tall')

    @intent_handler(IntentBuilder('WhereFromIntent').require('PythonPerson').require('WhereFrom'))
    def handle_from(self, message):
        python = message.data.get('PythonPerson')
        self.speak(f'{python} is from {from_dict[python]}')

```

To interact with the above handlers the user would need to say

```text
User: How tall is John Cleese?
OVOS: John Cleese is 196 centimeters
User: Where is John Cleese from?
OVOS: He's from England

```

To get a more natural response the functions can be changed to let OVOS know which `PythonPerson` we're talking about by using the `self.set_context()` method to give context:

```python
    @intent_handler(IntentBuilder('LengthIntent').require('PythonPerson').require('Length'))
    def handle_length(self, message):
        # PythonPerson can be any of the Monty Python members
        python = message.data.get('PythonPerson')
        self.speak(f'{python} is {length_dict[python]} cm tall')
        self.set_context('PythonPerson', python)

    @intent_handler(IntentBuilder('WhereFromIntent').require('PythonPerson').require('WhereFrom'))
    def handle_from(self, message):
        # PythonPerson can be any of the Monty Python members
        python = message.data.get('PythonPerson')
        self.speak(f'He is from {from_dict[python]}')
        self.set_context('PythonPerson', python)

```

When either method is called, OVOS adds the `PythonPerson` keyword to its context. If there is a match with `Length` but `PythonPerson` is missing, OVOS assumes the last mention of that keyword. The interaction can then become the one described at the top of the page.

> User: How tall is John Cleese?

OVOS detects the `Length` keyword and the `PythonPerson` keyword

> OVOS: 196 centimeters

John Cleese is added to the current context

> User: Where's he from?

OVOS detects the `WhereFrom` keyword but not any `PythonPerson` keyword. The Adapt pipeline takes the latest `PythonPerson` value from the context, which is _John Cleese_

> OVOS: He's from England


## Cross Skill Context

The context is limited by the keywords provided by the **current** Skill. 

There is also `self.set_cross_skill_context` / `self.remove_cross_skill_context`, intended
to share a keyword with **other** Skills as well.

`set_cross_skill_context` writes a shared entry (the bare keyword) into
`session.intent_context`. A declarative gate of any skill reads that entry with
`{"key": "Location", "scope": "shared"}`. `remove_cross_skill_context` removes the entry.

`set_cross_skill_context` also emits the `mycroft.skill.set_cross_context` bus message.
Every loaded `OVOSSkill` receives it and sends `add_context` with the keyword under its own
skill prefix, for its legacy Adapt `.require()` gates. The matching
`mycroft.skill.remove_cross_context` message makes each skill send `remove_context`.

```python
    @intent_handler(IntentBuilder('WhereFromIntent').require('PythonPerson').require('WhereFrom'))
    def handle_from(self, message):
        # PythonPerson can be any of the Monty Python members
        python = message.data.get('PythonPerson')
        self.speak(f'He is from {from_dict[python]}')
        self.set_context('PythonPerson', python) # context for this skill only
        
        self.set_cross_skill_context('Location', from_dict[python])  # context for ALL skills

```


!!! warning "Generic shared names are effectively global"
    A shared-scope context entry is stored under its bare, un-namespaced key. The munged
    key that `set_context`, `@adds_context` and `.require()` use is also a bare key, because
    it has no `:`. CONTEXT-1 §3 reads it as a shared entry (see
    [Using context to enable Intents](#using-context-to-enable-intents)). A plain,
    generic name (`prev_dialog`, `date`, `person`, `sleeping_state`) with a non-empty
    string value can satisfy any other skill's legacy Adapt `require()` of that name,
    because the Adapt keyword lookup also probes the plain, un-munged keyword. The entry
    also counts for a `requires_context` or `excludes_context` item of that name that
    declares `"scope": "shared"`. A bare-string item is private and does not read it.
    Nothing stops a different skill from writing the
    same generic name for an unrelated purpose. Prefer a distinctive, skill-specific
    keyword (`WhereFromLocation` rather than `Location`) for anything you don't
    deliberately intend to share, or use the declarative `{"key": ..., "scope": "shared"}`
    form only when cross-skill visibility is exactly what you want.

In this example `Location` keyword is shared with the WeatherSkill

```text
User: Where is John Cleese from?
OVOS: He's from England
User: What's the weather like over there?
OVOS: Raining and 14 degrees...

```

## Hint Keyword contexts

Context does not need a value. Its presence alone can indicate a previous interaction happened.

In this case, context can also be implemented with decorators instead of calling `self.set_context`.

`.require('MilkContext')` below needs no matching `MilkContext.voc` file. A `require()`
keyword with no backing vocabulary is not matched against the utterance at all. It can
only ever be satisfied by a context entry of the same name, so it behaves as a pure
context gate: present in the current context, or the intent does not match.

```python
from ovos_workshop.decorators import intent_handler, adds_context, removes_context
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills import OVOSSkill


class TeaSkill(OVOSSkill):
    @intent_handler(IntentBuilder('TeaIntent').require("TeaKeyword"))
    @adds_context('MilkContext')
    def handle_tea_intent(self, message):
        self.milk = False
        self.speak('Of course, would you like Milk with that?',
                   expect_response=True)

```

The full, worked-through version of this `TeaSkill`, with every handler, is in
[Using context to enable Intents](#using-context-to-enable-intents) below.

> **NOTE**: decorators do not expose cross skill context.


## Using context to enable **Intents**

Context can create "bubbles" of available intent handlers, so certain **intents** can't trigger unless some previous stage in a conversation has occurred.

> This is the *idea* behind the **`requires_context`** gate of CONTEXT-1 §6, expressed through the legacy mechanism: `@adds_context` stores `MilkContext` under the skill's munged key (the alphanumeric skill id followed directly by the keyword). That key has no `:`, so CONTEXT-1 §3 reads it as a **shared** entry, not a private one. Only the `<skill_id>:<key>` spelling is private. An intent that `.require('MilkContext')` declares it as an Adapt keyword precondition, so the `yes`/`no` intents are invisible except in the narrow window between the question and the reply, with no skill-side state machine. Note that `.require()` keyword matching and the declarative `requires_context=` / `excludes_context=` intent kwargs are **different code paths**: the declarative gate looks entries up under the resolved `<skill_id>:<key>` shape, which `set_context` / `@adds_context` also write (see the note "Two write paths into `intent_context`" below). The complementary `excludes_context` gate (CONTEXT-1 §6.1) handles fire-once intents (for example, "greet only once per session").

```text
User: Hey Mycroft, bring me some Tea
OVOS: Of course, would you like Milk with that?
User: No
OVOS: All right, any Honey?
User: All right then
OVOS: Here's your Tea with Honey

```

```python
from ovos_workshop.decorators import intent_handler, adds_context, removes_context
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills import OVOSSkill

class TeaSkill(OVOSSkill):
    @intent_handler(IntentBuilder('TeaIntent').require("TeaKeyword"))
    @adds_context('MilkContext')
    def handle_tea_intent(self, message):
        self.milk = False
        self.speak('Of course, would you like Milk with that?',
                   expect_response=True)

    @intent_handler(IntentBuilder('NoMilkIntent').require("NoKeyword").
                                  require('MilkContext').build())
    @removes_context('MilkContext')
    @adds_context('HoneyContext')
    def handle_no_milk_intent(self, message):
        self.speak('all right, any Honey?', expect_response=True)

    @intent_handler(IntentBuilder('YesMilkIntent').require("YesKeyword").
                                  require('MilkContext').build())
    @removes_context('MilkContext')
    @adds_context('HoneyContext')
    def handle_yes_milk_intent(self, message):
        self.milk = True
        self.speak('What about Honey?', expect_response=True)

    @intent_handler(IntentBuilder('NoHoneyIntent').require("NoKeyword").
                                  require('HoneyContext').build())
    @removes_context('HoneyContext')
    def handle_no_honey_intent(self, message):
        if self.milk:
            self.speak('Heres your Tea with a dash of Milk')
        else:
            self.speak('Heres your Tea, straight up')

    @intent_handler(IntentBuilder('YesHoneyIntent').require("YesKeyword").
                                require('HoneyContext').build())
    @removes_context('HoneyContext')
    def handle_yes_honey_intent(self, message):
        if self.milk:
            self.speak('Heres your Tea with Milk and Honey')
        else:
            self.speak('Heres your Tea with Honey')

```

At startup, only the `TeaIntent` is available. Once it triggers and adds _MilkContext_, the `YesMilkIntent` and `NoMilkIntent` become available, since _MilkContext_ is set. When a _yes_ or _no_ is received, _MilkContext_ is removed and can't be accessed. In its place, _HoneyContext_ is added, making the `YesHoneyIntent` and `NoHoneyIntent` available.

You can find an example [Tea Skill using conversational context on Github](https://github.com/krisgesling/tea-skill).

As you can see, Conversational Context lends itself well to implementing a [dialog tree or conversation tree](https://en.wikipedia.org/wiki/Dialog_tree).

## Under the hood

`set_context` / `remove_context` are thin wrappers. They prefix the keyword with the
skill id (the legacy Adapt dialect: `alphanumeric_skill_id + context`, no separator)
and emit [bus messages](bus-events.md) that `ovos-core` handles on the active Session:

| Message | Effect |
|---|---|
| `add_context` | write a keyword (and optional value) into `session.intent_context` |
| `remove_context` | drop a single keyword |
| `clear_context` | wipe all context for the session |

`set_context` and `remove_context` send `add_context` / `remove_context` with the legacy
munged `context` field. The message data also has an additive `key` field, the original,
unmunged keyword.
This lets a consumer resolve the same call under either spelling: the legacy
Adapt dialect (`context`) or the colon-separated `<skill_id>:<key>` shape that
CONTEXT-1's declarative `requires_context` / `excludes_context` gate (above) expects.
The deprecated `set_adapt_context` / `remove_adapt_context` methods of `self.intent_service`
send the same `key`. `set_cross_skill_context` writes the shared entry into the session
itself. Its `mycroft.skill.set_cross_context` message carries `context`, `word` and
`origin`, and no `key`.

!!! note "Two write paths into `intent_context`"
    The skill-side write and the core-side write are two different paths.

    - **Skill side.** `set_context` (`_AdaptIntentApi.set_context` in [`ovos_workshop`](https://github.com/OpenVoiceOS/ovos-workshop))
      writes one entry directly into the session bound to the dispatch message
      (`SessionManager.get(message)`, CONTEXT-1 §5.3): the private `<skill_id>:<key>`
      spelling. Because that write lands on the live session object that the handler runs
      against, the next dispatch sees it, with no race.
    - **Core side.** `set_context` also emits the legacy `add_context` bus message. When
      `ovos-core` gets it, `handle_add_context` writes the munged bare key into
      `intent_context`. When the message carries the original `key` and a `skill_id`, it
      also writes the `<skill_id>:<key>` spelling. The munged key is a shared entry
      (CONTEXT-1 §3).

    `ovos-core` always computes `expires_at` from `context.timeout` (minutes, default `2`).
    The skill side does the same when the call gives no `expires_at`. With a timeout above `0`,
    the entries decay, and a re-set refreshes the expiry. The legacy emit logs a
    deprecation warning once per process. It is scheduled for removal at `ovos-workshop`
    10.0.0.

!!! note "Writing a key replaces the whole entry"
    Writing an entry under a key that already exists **replaces the whole entry**, value and
    decay timer both. It does not merge onto the old one. A re-set refreshes the decay
    window, which is what naptime-style "keep this alive while we talk" flows rely on.
    (`set_context` stamps an explicit `expires_at`, computed from the `context.timeout` config
    value in minutes, default `2`. See [Session](session.md#intent-context). Spec-shaped writes
    can instead carry `turns_remaining`.)

    `OVOSSkill` has no `get_context` method. A skill reads an entry from the session of the
    dispatch message:

    ```python
    from ovos_bus_client.session import SessionManager

    session = SessionManager.get(message)
    entry = session.intent_context.get(f"{self.skill_id}:MilkContext")
    ```

    `entry` holds the `value` and the `expires_at` or `turns_remaining` of the entry. It is
    `None` when the entry is absent or removed. `SessionManager` comes from
    [`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client).

    A flag-style call with no explicit value, `self.set_context('MilkContext')`, writes an
    empty string into the private entry and sends `word: ""` on `add_context`. `ovos-core`
    writes the shared entry with the munged key as its value. A gate checks only that the
    entry is live.

`set_context` and `set_cross_skill_context` also accept `turns_remaining` (the number of
utterances that the entry survives) and `expires_at` (Unix time in seconds). Without
`expires_at`, the method sets it from `context.timeout`. For a confirmation flag that applies
to the next utterance only, declare `requires_context=["confirming"]` on the answer intent.
Then call `self.set_context('confirming', turns_remaining=1)`. `turns_remaining` applies to
the entry that the method writes. The copy that `ovos-core` writes for the Adapt `.require()`
path has no `turns_remaining`, so `.require()` can still match after that utterance.
`ovos-core` also writes the `<skill_id>:<key>` entry without `turns_remaining`. In the `default`
session, this write can replace the entry of the skill, and `requires_context` then passes until
`expires_at`. To close the gate, call `self.remove_context('confirming')` in the answer handler.

The decorators are equivalent to calling these methods:

- `@adds_context('MilkContext')` calls `set_context('MilkContext')` after the handler runs.
- `@removes_context('MilkContext')` calls `remove_context('MilkContext')`.

Context is attached to the Session of the message that triggered the handler. The Adapt
pipeline reads the live entries of `session.intent_context` when it matches intents. An entry
whose key is the name of a keyword of the intent, and whose value is a non-empty string,
supplies the keyword that the utterance does not contain.

---
**Read next:** [Intent Layers](layers.md)
**Related:** [Asking the User for Responses in OVOS Skills](prompts.md) · [Session Aware Skills](session.md) · [Intent Design](intents.md) · [Converse](converse.md) · [Multi-turn recipe](recipe-multi-turn-conversation.md)

