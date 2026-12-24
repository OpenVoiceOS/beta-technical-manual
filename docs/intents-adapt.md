# Adapt Intents (Keyword Intents)

<!-- agent-hint
covers: keyword intents with .voc and .rx files, IntentBuilder, intent_handler, and why an utterance does not match
source: OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/opm.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/entity_tagger.py, OpenVoiceOS/ovos-adapt-pipeline-plugin:ovos_adapt/intent.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-workshop:ovos_workshop/intents.py, OpenVoiceOS/ovos-utterance-normalizer:ovos_utterance_normalizer/__init__.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: adapt-pipeline.md
-->

!!! abstract "In a nutshell"
    Keyword intents (also called Adapt intents) match an utterance by looking for required
    and optional keywords, not whole phrases. You define the keywords in `.voc` files and,
    optionally, capture free-form entities with `.rx` regex files. Keyword intents are more
    flexible than template intents and integrate tightly with
    [conversational context](context.md), but a badly designed one can produce false
    matches. See [Intent Design](intents.md) for how the two intent styles compare, and
    [Adapt Pipeline](adapt-pipeline.md) for how the plugin matches these intents at runtime.
    New terms are explained in the [Glossary](glossary.md).

Keyword-based pipeline plugins determine user intent from a list of keywords or entities
contained in a user's utterance.

## Defining keywords and entities

### Vocab (.voc) Files

Vocab files define keywords that the pipeline plugin looks for in a user's utterance to
determine their intent.

These files live in the skill's `locale/<lang>/` directory (e.g. `locale/en-us/potato.voc`).
They can have one or more lines listing synonyms or terms with the same meaning in the
context of this skill. OVOS matches _any_ of these keywords with the intent.

A line can use `(a|b)` for alternatives and `[word]` for an optional word. A line that starts
with `#` is a comment. See [Resource Files](resource-files.md) for all the resource types.

Name the file in lowercase, because OVOS-INTENT-2 §2 requires lowercase base names. In
`require()`, `optionally()` and `one_of()`, write the keyword name as the file name without
`.voc`, in the same case. For a `.rx` file, the keyword name is the name of the regex group
(`Type`), not the file name.

> Language directories are named with BCP-47 tags and compared case-insensitively, so `en-us` and `en-US` denote the same language (OVOS-INTENT-2 §2). The legacy split layout (`vocab/<lang>/`, `regex/<lang>/`, `dialog/<lang>/`) also loads, but a skill you write should use a single `locale/<lang>/` folder per language.

Consider a simple `potato.voc`. Within this file we might include:

```text
potato
potatoes
spud

```

If the User speaks _either_:

> potato

or

> potatoes

or

> spud

OVOS recognizes each of these words as the `potato` keyword. An intent that uses the keyword
matches only when all its other required keywords are also present.

### Regular Expression (.rx) Files

Regular expressions (or regex) let us capture entities based on the structure of an utterance.

We strongly recommend you avoid regex. It is hard to make portable across languages, hard to
translate, and the reported confidence of the intents is not great. A regex written for one
language rarely carries over: copying an English preposition pattern like `\b(at|in)` into
another language's `.rx` file is syntactically valid but matches nothing useful there if that
language marks the same relationship with a different preposition, word order, or no
preposition at all. Agglutinative languages such as Basque, Hungarian, or Turkish mark case
through a suffix on the noun instead of a separate preposition, so a preposition-shaped regex
cannot express the equivalent there no matter how it is translated.

We suggest using template intents (`.intent` files) instead if you find yourself needing regex.
See [Padatious Intents](intents-padatious.md).

> Regex (`.rx`) is **not** a resource role in the [OVOS-INTENT-2](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md) specification. It is an Adapt-specific extension. Prefer `.entity` slot constraints or template intents for portability.

!!! warning "Alpha channel only"
    A prerelease [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) logs a
    deprecation warning when a skill registers a regex. The warning says that regex support is
    removed with the Adapt engine support in the next major release of `ovos-workshop`. Do not
    use `.rx` files in a new skill.

These files live in the skill's `locale/<lang>/` directory. They can have one or more lines
providing different ways an entity may be referenced. Adapt tries every line against every run
of consecutive words in the lowercased utterance. A line must match from the first word of the
run. The captured value is therefore lowercase. The order of the lines gives no priority. When
more than one capture is possible, the score of the parse selects one.

Let's consider a `type.rx` file to extract the type of potato we are interested in. Within this file we might include:

```text
.* about (?P<Type>.*) potatoes
.* (make|like) (?P<Type>.*) potato

```

**What is this regex doing?** `.*` matches zero, one, or more of any single character.
`(?P<Type>.*)` is known as a named capturing group. The variable name is defined between the
"<>", and what is captured is defined after this name. In this case we use `.*` to capture
anything.

[Learn more about Regular Expressions](https://github.com/ziishaned/learn-regex/blob/master/README.md).


So our first line would match an utterance such as:

> Tell me about _sweet potatoes_

The second line will match either:

> Do you like _deep fried potato_

or

> How do I make _mashed potato_

From these three utterances, what will the extracted `Type` be:

1. `sweet`
2. `deep fried`
3. `mashed`

This `Type` will be available to use in your Skill's Intent Handler on the `message` object. We can access this using:

```text
message.data.get('Type')

```

## Using Keyword Intents in a Skill

This section uses the vocab and the regular expression above in a simple skill.

For the following example we will use the two files we outlined above:

* `potato.voc`


* `type.rx`

Add these `.voc` files too:

* `what.voc`: containing a single line "what"


* `like.voc`: containing a single line "like"


* `you.voc`: containing a single line "you"


* `i.voc`: containing a single line "I"

The intent handlers speak these `.dialog` files, so add them too:

* `potato_description.dialog`: "A potato is a starchy root vegetable."


* `like_potato_type.dialog`: "Yes, I like {type} potato."


* `like_potato_generic.dialog`: "Yes, I like potatoes."

### Creating the Intent Handler

To construct a keyword intent, we use the `intent_handler()` decorator and pass in the `IntentBuilder` helper class.

[Learn more about _decorators_ in Python](https://en.wikipedia.org/wiki/Python\_syntax\_and\_semantics#Decorators).

Both of these must be imported before we can use them:

```python
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.decorators import intent_handler

```

The `IntentBuilder` is then passed the name of the intent as a string, followed by one or more
parameters that correspond with one of our `.voc` or `.rx` files.

*Excerpt: the decorator on its own. A complete skill using it appears further below.*

```python
@intent_handler(IntentBuilder('IntentName')
                              .require('potato')
                              .require('like')
                              .optionally('Type')
                              .one_of('you', 'i'))

```

In this example:

* the `potato` and `like` keywords are required. Each must be present for the intent to match.


* the `Type` entity is optional. The intent does not need it to match.


* we require at least one of the `you` or `i` keywords.

To stop a false match, use `.exclude('name')`. The intent does not match when that keyword is
in the utterance. For example, make a `hate.voc` file that contains "hate", and add
`.exclude('hate')` to the builder.

!!! warning "Alpha channel only"
    Only a prerelease `ovos-workshop` applies `.exclude()` to a keyword from the skill's own
    `.voc` files. On a stable install, such an exclusion has no effect.

What are some utterances that would match this intent?

> Do you like potato? Do you like fried potato? Will I like mashed potato? Do you really like potato?

Adapt scores how much of the utterance the matched keywords cover. A long utterance with few
keywords, such as "Do you think I would like potato?", scores below the medium threshold
(`conf_med`, 0.45). The default pipeline has no low-confidence Adapt stage, so this utterance
does not match. See [Adapt Pipeline](adapt-pipeline.md).

What are some utterances that would _not_ match the intent?

> How do I make mashed potato?

_The required `like` keyword is missing._

> Is it like a potato?

_Neither the `you` nor `i` keyword is found._

### Including it in a Skill

Put the `.voc`, `.rx` and `.dialog` files in the `locale/en-us/` folder of the skill. See
[Skill Structure](skill-structure.md). Then create the Potato Skill:

```python
from ovos_workshop.intents import IntentBuilder
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler


class PotatoSkill(OVOSSkill):

    @intent_handler(IntentBuilder('WhatIsPotato').require('what')
                    .require('potato'))
    def handle_what_is(self, message):
        self.speak_dialog('potato_description')

    @intent_handler(IntentBuilder('DoYouLikePotato').require('potato')
                    .require('like').optionally('Type').one_of('you', 'i'))
    def handle_do_you_like(self, message):
        potato_type = message.data.get('Type')
        if potato_type is not None:
            self.speak_dialog('like_potato_type',
                              {'type': potato_type})
        else:
            self.speak_dialog('like_potato_generic')

```

To check which utterances match, see [Testing Your Skill](testing-your-skill.md) and
[Debugging Intent Matching](debugging-intent-matching.md).


## Common Problems

### More vocab!

One of the most common mistakes when getting started with skills is that the vocab file
doesn't include all the keywords or terms a user might use to trigger the intent. Map out
your skill and test the interactions with others to see how they might ask questions
differently.

### I have added new phrases in the .voc file, but Mycroft isn't recognizing them

1. The [`ovos-utterance-normalizer`](https://github.com/OpenVoiceOS/ovos-utterance-normalizer) transformer, which the default configuration turns on, gives the matcher up to three forms of each utterance. The forms are: one with contractions expanded ("don't" becomes "do not"), the original, and a normalized one. An intent matches when one of these forms has the keywords that the intent needs. The plugin does not remove articles. "the", "a" and "an" reach the matcher, so you do not need to avoid them in your `.voc` or `.rx` files.


2. A tab is not 4 spaces. Sometimes your text editor or IDE automatically replaces tabs with spaces or vice versa. This may lead to an indentation error. Make sure there are no extra tabs and that your editor doesn't replace your spaces.


3. Wrong order of file directories is a common mistake. You have to make a language sub-folder inside the dialog, vocab, or locale folders, such as `skill-dir/locale/en-us/somefile.dialog`. Make sure your `.voc` files and `.dialog` files sit inside a language subfolder.

### I am unable to match against the utterance string

The capitalization of the utterance string depends on the speech-to-text engine. Keyword
matching ignores case, but `message.data.get('utterance')` can contain capital letters. The
string is the form of the utterance that matched, so its contractions can be expanded. Convert
both sides to lowercase before you compare them. For example, here is a method excerpt from
inside a skill class:

```python
    @intent_handler(IntentBuilder('Example').require('example').require('intent'))
    def handle_example(self, message):
        utterance = message.data.get('utterance').lower()
        if 'Proper Noun'.lower() in utterance:
            self.speak('Found it')

```

### My intent is defined correctly but never matches

If the `.voc`/`.rx` files look right and the utterance still doesn't match anything, check
whether the intent has actually been **disabled** rather than badly written. A skill can turn
individual intents off with `disable_intent()`, and whitelist/blacklist controls can also gate
off a skill or its converse participation entirely. See [Intent Layers](layers.md) for
per-skill intent enable/disable state and [Permissions & Activation Control](permissions.md) for
the coarser skill-level gates.

Also check the score. Adapt scores how much of the utterance the matched keywords cover, and
the default pipeline accepts an Adapt match only at 0.45 or more (`conf_med`). A short keyword
in a long sentence can score below this value. See [Adapt Pipeline](adapt-pipeline.md) for the
thresholds and [Debugging Intent Matching](debugging-intent-matching.md) to find which stage
took the utterance.

---
**Read next:** [Padatious Intents (Example-Based Intents)](intents-padatious.md)
**Related:** [Intent Design](intents.md) · [Intent Layers](layers.md) · [Adapt Pipeline Plugin](adapt-pipeline.md) · [Context](context.md) · [Debugging Intent Matching](debugging-intent-matching.md) · [Testing Your Skill](testing-your-skill.md)

*Source code: [OpenVoiceOS/ovos-adapt-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-adapt-pipeline-plugin) · [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) · [OpenVoiceOS/ovos-utterance-normalizer](https://github.com/OpenVoiceOS/ovos-utterance-normalizer)*
