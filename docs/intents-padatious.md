# Padatious Intents (Example-Based Intents)

<!-- agent-hint
covers: .intent templates, .entity hints, typed slots, required slots, and .required and .blacklist files.
source: OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/padaos.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/intent_container.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/pos_intent.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/expansion.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-typed-slots-transformer:ovos_typed_slots_transformer/__init__.py, TigreGotico/numtag:numtag/tagger.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: padatious-pipeline.md
-->

!!! abstract "In a nutshell"
    Example-based intents (also called Padatious or template intents) match a whole phrase
    against a set of sample sentences you provide in `.intent` files. They are generally more
    accurate than keyword intents, and entities inside `{curly braces}` are extracted for you
    automatically. The trade-off is that you must cover the breadth of ways a user might
    phrase a request. See [Intent Design](intents.md) for how the two intent styles compare,
    and [Padatious Pipeline](padatious-pipeline.md) for how the
    [`ovos-padatious-pipeline-plugin`](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin)
    plugin matches these intents at runtime. New terms are explained in the [Glossary](glossary.md).

Example-based parsers have several key benefits over other intent parsing technologies.

* Intents are easy to create.


* You can easily extract entities and use these in skills. For example, "Find the nearest gas station" becomes `{ "place":"gas station"}`.


* Disambiguation between intents is easier.


* It is harder to create a bad intent that throws the pipeline plugin off.

> NOTE: Padatious replaces each digit with `#` when it trains. A literal number in a template also matches another number of the same length, so do not write digits in templates. A `{slot}` captures the digits as text. See [Number matching](#number-matching).

## Creating Intents

Most example-based pipeline plugins use a series of example sentences to train a machine
learning model to identify an intent. Regex can also run behind the scenes, for example to
extract entities.

The examples are stored in a skill's `locale/<lang>/` directory, in files ending in `.intent`.
[Resource files](resource-files.md) lists the locale file types.
For example, if you were to create a _tomato_ skill to respond to questions about a _tomato_,
you would create the file

`locale/en-us/what_is_a_tomato.intent`

This file would contain examples of questions asking what a _tomato_ is.

```text
what would you say a tomato is
what is a tomato
describe a tomato
what defines a tomato

```

These sample phrases do not require punctuation like a question mark. We can also leave out
contractions such as "what's", since OVOS automatically expands this to "what is" before
parsing the utterance.

As a rule of thumb, aim for several examples per intent covering the different ways a user
might phrase the request. Too few examples gives the model little to generalize from.

The above example lets us map many phrases to a single intent. Often, though, we need to
extract specific data from an utterance. This might be a date, location, category, or some
other `entity`.

### Defining entities

Let's now find out OVOS's opinion on different types of tomatoes. To do this we will create a
new intent file: `locale/en-us/do_you_like.intent`

with examples of questions about that opinion:

```text
are you fond of tomatoes
do you like tomatoes
what are your thoughts on tomatoes
are you fond of {type} tomatoes
do you like {type} tomatoes
what are your thoughts on {type} tomatoes

```

Note the `{type}` in the above examples. These are wild cards where matching content is
forwarded to the skill's intent handler.

!!! warning "Alpha channel only"
    A slot name uses lowercase ASCII letters, digits and underscores. It does not begin with a digit, so `{room1}` is a valid name. Padatious supports a digit in a slot name only in part. The neural matcher binds `{room1}`. The exact-match tier and the context slot fill do not recognize a digit in a slot name. Use `{room_one}` to get all three.

    On a stable install, the neural matcher splits a slot name at each digit and each underscore, and there is no context slot fill. There, use only lowercase letters in a slot name.

### Specific Entities

In the above example, `{type}` matches anything. This makes the intent flexible, but it will
also match if we say something like "Do you like eating tomatoes?" It would think the type of
tomato is `"eating"`, which doesn't make much sense. Instead, we can specify what type of
things the `{type}` of tomato should be. We do this by defining the type entity file here:

`locale/en-us/type.entity`

which might contain something like:

```text
red
reddish
green
greenish
yellow
yellowish
ripe
unripe
pale

```

`self.register_entity_file()` registers the file with the intent engine:

```python
from ovos_workshop.skills import OVOSSkill

class TomatoSkill(OVOSSkill):
    def initialize(self):
        self.register_entity_file('type.entity')

```

!!! warning "Alpha channel only"
    Every `.entity` file in the skill's locale resources registers when the skill's resources
    load for a language. The explicit call is then necessary only for an entity file outside
    the locale resources, or when `"skills": {"auto_register_entity_files": false}` is set.
    A second registration of the same file has no effect.

    The score floor for a value outside an `.entity` file is also prerelease-only. A stable
    install has neither feature. There, `ovos-workshop` adds a hash to the entity name and
    Padatious does not find the entity for the slot, so an `.entity` file does not change the
    score.

Now, we can say things like "do you like greenish tomatoes?" and it will tag type as
`"greenish"`. If we say "do you like eating tomatoes?" instead, `"eating"` is not in our
`type.entity` file, so the match scores lower, not zero. See the warning below for what
that means in practice.

!!! tip "An `.entity` file is a scoring hint, not a closed vocabulary"
    Per [OVOS-INTENT-1 §5.4](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md),
    an `.entity` file is a set of training hints, not an allow-list. Padatious trains its
    neural matcher on those example values and uses them to **score** a candidate slot fill:
    a value in the file is treated as full confidence, and a value outside the file still
    matches, only at a lower, floored confidence. An engine is required to keep out-of-list
    candidates matchable; it must never treat the file as exhaustive. If what you actually
    want is a small, fixed, closed set of surface words — a strict "must be exactly one of
    these" — write them as inline alternation instead of a slot: `(red | green | yellow)`
    rather than `{type}`. Reserve `{slot}` for values you intend to *read* out of
    `message.data` in the handler; if the handler never consumes the captured value, it
    should probably not be a slot at all.

    The pipeline expands each alternation into separate sample sentences before it trains.
    Each branch adds a sample, and several groups on one line multiply them. For a large set
    of values, use a slot with an `.entity` file.

!!! note "Out-of-list matches can land in the medium stage"
    In `ovos-padatious-pipeline-plugin`, an out-of-list value is floored at
    `ENTITY_HINT_FLOOR = 0.8` rather than collapsing the candidate. A listed value scores
    exactly `1.0` through a deterministic exact-match fast path, the same as if
    no entity were attached at all. That floor lands in the plugin's **medium**-confidence band
    (`conf_med = 0.8`, `conf_high = 0.95` by default), below `conf_high`. The floor applies to
    the per-slot entity contribution, not the final confidence, so the exact final score
    varies with the rest of the match, but an out-of-list value lowers the score and can put
    the match below `conf_high`.

    !!! warning "Alpha channel only"
        The default `mycroft.conf` pipeline of a prerelease `ovos-config` includes
        `ovos-padatious-pipeline-plugin-medium`, so a match that
        scores above `conf_med` can still fire. The default
        pipeline of a stable install has only the high Padatious stage.

        On a prerelease deployment that trims the pipeline to the high stage only, an
        out-of-list match that scores below `conf_high` produces no Padatious match.

    On a stable install, the `.entity` file does not change the score, so an out-of-list value
    can match in the high stage.

### Number matching

Use a plain `{slot}` and read the number in the handler with
[`numtag`](https://github.com/TigreGotico/numtag). It reads digits and number words. Which form
you get depends on the Speech-to-Text (STT) engine. Add `numtag` to the dependencies of your
skill:

!!! warning "Alpha channel only"
    PyPI has only prereleases of `numtag`. Install it with `pip install -U --pre numtag`.

```text
Count to {number}.
```

```python
from fractions import Fraction
from numtag import tag_numbers

def handle_count_intent(self, message):
    mentions = tag_numbers(message.data.get("number", ""), self.lang)
    if not mentions:
        return  # no number in the slot
    n = int(Fraction(mentions[0].value))
```

A slot with `five` and a slot with `5` both give `n == 5`. A free-form numeric slot needs no
`.entity` file. A [typed slot](#typed-slots) `{number:number}` gives the value through
`self.typed_slot`.

> **Engine-specific, deprecated:** an inline `#` digit token (each `#` matches one digit, but
> Padatious removes a `#` at the end of a line) is a
> **Padatious extension**. It is not part of the
> [OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md) Sentence
> Template Grammar, so other pipeline plugins do not have it. Use the `{slot}` pattern in new skills.
> A non-normative note in
> [OVOS-INTENT-3 §5.1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)
> covers this.
>
> The `:0` unknown word is also a Padatious extension. It stands for one word only in the
> exact-match tier. The neural matcher reads it as the characters `:` and `0`.

!!! warning "Alpha channel only"
    A prerelease `ovos-padatious-pipeline-plugin` logs a deprecation warning for an unescaped
    inline `#` in a template line. `#` still matches digits. A stable install logs no warning.

### Typed slots

!!! warning "Alpha channel only"
    Typed slots are prerelease-only. A stable install has no type prefix and no
    `self.typed_slot`. There, write a plain `{name}` and parse the text in the handler.

    The [`ovos-typed-slots-transformer`](https://github.com/OpenVoiceOS/ovos-typed-slots-transformer)
    plugin computes the values in `ovos-core`, before the first matcher (see
    [Typed-slots transformers](transformer-plugins.md#7-typed-slots-transformers)). The default
    `mycroft.conf` enables it, but it is not a core dependency of `ovos-core`. Install it with the
    `ovos-core[plugins]` extra, or by itself:

    ```bash
    pip install -U --pre ovos-typed-slots-transformer
    ```

    Without it, `typed_slot` returns `None`. The plugin computes a type only when a registered
    intent declares that type, unless its `all_types` setting is `true`.

A slot can carry a **type prefix**, `{type:name}` instead of the plain
`{name}` from the examples above. The prefix asks the pipeline to compute
a normalized value for the slot ahead of matching, in addition to the
surface text `{name}` always returns:

```text
Remind me to {task} at {date:when}.
Set the lights to {color:shade}.
```

Seven types are registered: `number`, `duration`, `date`, `color`,
`language`, `location`, and `timezone`. The
`ovos-typed-slots-transformer` plugin computes five of them:

| Type | Normalized value |
|---|---|
| `number` | a number |
| `duration` | a number of seconds |
| `date` | an RFC 3339 timestamp in the session's timezone |
| `color` | `{"hex": "#rrggbb", "name": ...}` |
| `language` | `{"code": ..., "name": ...}` |

The plugin does not compute `location` or `timezone`, so `typed_slot`
returns `None` for them. A prefix outside the seven types degrades to the
plain `{name}` form and logs a warning. `message.data["when"]` always
holds the surface text.

Read the normalized value from the handler with `self.typed_slot`:

```python
def handle_reminder_intent(self, message):
    when = self.typed_slot(message, "when")   # a date, already resolved
    task = message.data["task"]               # the surface text, as always
    if when is None:
        # the utterance had no date the parser could resolve
        ...
```

`typed_slot(message, name)` looks up the slot's declared type from the
intent's own registration and returns the matching entry's normalized
value, or `None` if nothing covers it. `typed_slots(message, slot_type)`
returns every entry of one type the parser found in the utterance, not
just the ones a slot captured, useful for a handler that wants to scan
the whole utterance rather than a single named slot. Both read from
`message.data["typed_slots"]`, the map the pipeline attaches ahead of
matching; a handler never has to reach into that map directly.

A typed slot does not make the slot required. When the typed-slot map
lists no date for the utterance, the template match stays as it is. The
handler still fires, and `typed_slot` returns `None` for `when`. To reject
a match that does not bind a slot, declare the slot as required.

A typed slot also limits the match. When the map lists values of the
declared type for the utterance, Padatious rejects a match if the slot
text overlaps none of them. It can also move the slot to the span that
the parser found.

### Required slots

!!! warning "Alpha channel only"
    Required slots are prerelease-only. A stable install has no `required_slots` keyword.
    There, check `message.data` in the handler.

`@intent_handler`, `register_intent` and `register_intent_file` take a
`required_slots` keyword. It lists bare slot names, with no braces and
no type prefix. `required_slots` applies only to a `.intent` template.

```python
@intent_handler("set_reminder.intent", required_slots=["when", "task"])
def handle_reminder_intent(self, message):
    when = self.typed_slot(message, "when")
    task = message.data["task"]
    ...
```

A slot name must match `[a-z_][a-z0-9_]*`. A name that does not match,
or a value that is not a list of strings, raises `ValueError`. The
decorator raises it when Python defines the method. When no template of a
language declares a required slot, the skill does not register the intent
for that language.

[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) checks each match against the required
slots of its intent.
A match that does not have a value for each required slot is a decline:
the pipeline continues to the next plugin, and no bus event is emitted.
A slot that the session's intent context can fill counts as present.

### Rejecting a wrong match

Let's say you want to create an intent to match places:

```text
Directions to {place}.
Navigate me to {place}.
Open maps to {place}.
Show me how to get to {place}.
How do I get to {place}?

```

These templates can also match a phrase like "How do I get to the boss in my game?" An `.entity`
file with place names does not reject other values.

!!! warning "Alpha channel only"
    To reject a wrong match, use a [`.blacklist` file](#blocked-phrases-the-blacklist-file) or a
    [`.required` file](#required-keywords-the-required-file). A stable install does not load
    these files. For `locale/en-us/directions.intent`, the file
    `locale/en-us/directions.blacklist` can contain:

    ```text
    boss
    game
    ```

### Parentheses Expansion

Sometimes you might find yourself writing many variations of the same thing. For example, to
write a skill that orders food, you might write the following intent:

```text
Order some {food}.
Order some {food} from {place}.
Grab some {food}.
Grab some {food} from {place}.

```

Rather than writing out all combinations of possibilities, you can embed them into one or more
lines by writing each possible option inside parentheses with `|` between each part. For
example, that same intent above could be written as:

```text
(Order | Grab) some {food}
(Order | Grab) some {food} from {place}

```

or even on a single-line:

```text
(Order | Grab) some {food} (from {place} | )

```

> The empty-branch trick `(from {place} | )` makes a segment optional. The portable [OVOS-INTENT-1](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md) equivalent is the square-bracket optional `[from {place}]`. `[x]` is defined as exactly equivalent to `(x|)`. Prefer the bracket form when you want spec-conformant templates.

Nested parentheses are supported to create even more complex combinations, such as the following:

```text
(Look (at | for) | Find) {object}.

```

Which would expand to:

```text
Look at {object}
Look for {object}
Find {object}

```

There is no performance benefit to using parentheses expansion. When used appropriately, this
syntax can be much clearer to read. However, break more complex structures down into multiple
lines to aid readability and reduce false utterances in the model. Each group multiplies the
number of samples, so heavy use makes training much slower.

### Required keywords: the `.required` file

!!! warning "Alpha channel only"
    The `.required`, `.blacklist` and `<slot>.blacklist` files are prerelease-only. A stable
    install does not load them. There, Padatious also ignores the `voc_blacklist=` argument of
    `@intent_handler`, so check the utterance in the handler.

A `<intent>.required` file in the same locale folder as `<intent>.intent`
lists keywords, one for each line. The intent matches only when the
utterance contains one or more of these keywords. When the utterance
contains none of them, Padatious suppresses the intent.

This is a hard
reject: the confidence of the match is not important, and an exact
template match is also suppressed.

For `locale/en-us/weather.intent`, the file `locale/en-us/weather.required` can contain:

```text
weather
forecast
(rain|snow)
```

### Blocked phrases: the `.blacklist` file

A `<intent>.blacklist` file lists phrases, one for each line. When the
utterance contains one of these phrases, Padatious suppresses the intent.
This is also a hard reject.

Both files use the same rules:

- The skill loads each file when it registers the intent with `register_intent_file` or `@intent_handler`.
- A line can use alternation `(a|b)`, optional words `[the]` and `<name>` references to a `.voc` file. Each line expands to all of its phrases.
- A keyword or phrase matches at word boundaries, without case. `install` occurs in "install firefox", but not in "installment".

A `<slot>.blacklist` file has a different function. It lists values that
must not bind to the slot `{slot}`. When the full slot value is in the
list, Padatious does not fill the slot.

For example, a `person.blacklist` file that contains `he` and `she` keeps
pronouns out of `{person}`.

Padatious normalizes the utterance, but it does not normalize the lines of
these files. With `cast_to_ascii` or `stem` set to `true`, or when a line
ends in punctuation, a line can fail to match
([ovos-padatious-pipeline-plugin#220](https://github.com/OpenVoiceOS/ovos-padatious-pipeline-plugin/issues/220)).

## Using it in a Skill

The [`intent_handler()` decorator](decorators.md#intent_handler) can create an examples-based intent handler by passing in the
filename of the `.intent` file as a string.

Older skills use the `@intent_file_handler` decorator.
[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) does not have this
decorator, so an import of it fails. Replace each instance with `@intent_handler`:

```python
# before: from ovos_workshop.decorators import intent_file_handler
# before: @intent_file_handler("what_is_a_tomato.intent")
@intent_handler("what_is_a_tomato.intent")
```

From our first example above, we created a file `locale/en-us/what_is_a_tomato.intent`. To
register an intent using this file we can use the following decorator, shown on its own.
Place it above a handler method inside your skill class:

```python
@intent_handler('what_is_a_tomato.intent')

```

This _decorator_ must be imported before it is used:

```python
from ovos_workshop.decorators import intent_handler

```

[Learn more about _decorators_ in Python](https://en.wikipedia.org/wiki/Python_syntax_and_semantics#Decorators).

Now we can create our Tomato Skill:

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

class TomatoSkill(OVOSSkill):

    def initialize(self):
        self.register_entity_file('type.entity')

    @intent_handler('what_is_a_tomato.intent')
    def handle_what_is(self, message):
        self.speak_dialog('tomato_description')

    @intent_handler('do_you_like.intent')
    def handle_do_you_like(self, message):
        tomato_type = message.data.get('type')
        if tomato_type is not None:
            self.speak_dialog('like_tomato_type',
                              {'type': tomato_type})
        else:
            self.speak_dialog('like_tomato_generic')

```

See [Your First Skill](first-skill.md) for a complete, minimal example of a template-intent skill from scratch.

## Common Problems

See [I am unable to match against the utterance string](intents-adapt.md#i-am-unable-to-match-against-the-utterance-string) in the Adapt intents page. The advice there, to convert both sides to lowercase before you compare them, also applies to template-based intent handlers.

### My intent is defined correctly but never matches

If the `.intent`/`.entity` files look right and the utterance still doesn't match anything, check
whether the intent has actually been **disabled** rather than badly written. A skill can turn
individual intents off with `disable_intent()`, and whitelist/blacklist controls can also gate
off a skill or its converse participation entirely. See [Intent Layers](layers.md) for
per-skill intent enable/disable state and [Permissions & Activation Control](permissions.md) for
the coarser skill-level gates.

---
**Read next:** [Context](context.md) · [Intent Layers](layers.md) · [Asking the User](prompts.md)
**Related:** [Intent Design](intents.md) · [Adapt Intents (Keyword Intents)](intents-adapt.md) · [Padatious Pipeline](padatious-pipeline.md) · [Test Your Skill](testing-your-skill.md)
