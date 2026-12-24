# Statements

<!-- agent-hint
covers: Dialog files, speak_dialog, dialog variables, waiting for speech and the SkillResources loaders.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-utils:ovos_utils/dialog.py, OpenVoiceOS/ovos-padatious-pipeline-plugin:ovos_padatious/opm.py, TigreGotico/linguatag:linguatag/_matching.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: resource-files.md
-->

!!! abstract "In a nutshell"
    A "statement" is simply something the assistant says out loud. Instead of writing the exact words inside the program, OVOS keeps them in plain-text "dialog" files — one phrase per line — so the same skill can speak any language and pick from several wordings to sound less robotic. The sections below show how to write those reply files, slotting in details like a name or a number, and waiting for speech to finish. For the broader file layout see [Resource Files](resource-files.md); for term definitions see the [Glossary](glossary.md).

??? info "📐 Formal specification"
    The `.dialog` file is a formal resource format.
    **[OVOS-INTENT-2 — Locale Resource Formats](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md)**
    fixes the `locale/` folder layout and the plain-text format of `.dialog`
    (and its siblings `.intent`, `.voc`, `.entity`, `.prompt`), while
    **[OVOS-INTENT-1 — Sentence Template Grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)**
    defines the template grammar inside each line — including the `{variables}`
    (named slots) filled in by the caller before the text is spoken. For the
    full set see the **[spec index](architecture-specs.md)**.

## Speaking a statement

One of OVOS's most important core capabilities is converting text to speech: speaking a statement.

Within a [Skill](skill-design-guidelines.md)'s Intent handler, you can pass a string of text to OVOS and OVOS speaks it. For example: `self.speak('this is my statement')`. This is useful for experiments, but a hard-coded string does not make a Skill multilingual. OVOS has a design pattern for multilingualism instead.

### Multilingualism

To support multilingualism, the text that OVOS speaks must come from a file. That file is called a dialog file. The dialog file contains statements (lines of text) that a listener in a particular language would consider equivalent. For instance, in USA English, the statements "I am okay" and "I am fine" are equivalent. Both of these statements might appear in a dialog file used for responding to the USA English question: "How are you?".

The dialog filename ends with ".dialog". Its base name contains only lowercase ASCII letters, digits and underscores (OVOS-INTENT-2 §2). The dialog filename should describe the contents as a whole. Sometimes the filename describes the question being answered, and other times it describes the answer itself. For the example above, the dialog filename might be **how_are_you.dialog** or **i_am_fine.dialog**.

Multilingualism is accomplished by translating the dialog files into other languages, and storing them in their own directory named for the country and language. The filenames remain the same. Using the same filenames in separate language-dependent directories keeps Skills language-agnostic, with no hard-coded text strings. Adjust the language setting for your device, and OVOS uses the corresponding set of dialog files.

If no directory exists for that language, OVOS may use the directory of a close language tag. For example, it can use `en-US` for `en-AU`, or `de-DE` for Swiss German (`gsw-CH`). The distance between the two language tags decides which tags are close. OVOS does not fall back to a default language. If OVOS finds no dialog file, `speak_dialog()` speaks the dialog name itself (for example `tomato_description`). See [Language Support](lang-support.md).

As an example of the concept, the contents of **how_are_you.dialog** in the directory for the French language in France (fr-fr) might include the statement: "Je vais bien".

### The Tomato Skill Revisited

To demonstrate the multilingualism design pattern, we examine the usage of the `speak_dialog()` method in the [Tomato Skill](intents-padatious.md).

The Tomato Skill has two Intents: one demonstrates simple, straightforward statements, and the other demonstrates the use of variables within a statement.

### Simple statement

The first Intent within the Tomato Skill, **what_is_a_tomato.intent**, handles inquiries about tomatoes, and the dialog file, **tomato_description.dialog**, provides the statements for OVOS to speak in reply to that inquiry.

Sample contents of the Intent and dialog files:


`what_is_a_tomato.intent`

```text
what is a tomato
what would you say a tomato is
describe a tomato
what defines a tomato

```


`tomato_description.dialog`

```text
The tomato is a fruit of the nightshade family
A tomato is an edible berry of the plant Solanum lycopersicum
A tomato is a fruit but nutritionists consider it a vegetable

```


Observe the statements in the tomato_description.dialog file. They are all acceptable answers to the question: "What is a tomato?" Providing more than one statement in a dialog file is one way to make OVOS sound less robotic and more natural.
OVOS randomly selects one of the statements.

The Tomato Skill code snippet:

```python
@intent_handler('what_is_a_tomato.intent')
def handle_what_is(self, message):
    """Speaks a statement from the dialog file."""
    self.speak_dialog('tomato_description')

```

With the Tomato Skill installed, if the User says "Hey Mycroft, what is a tomato?", the Intent handler method `handle_what_is()` is called.

Inside `handle_what_is()`, we find: `self.speak_dialog('tomato_description')`

The parameter `'tomato_description'` is the dialog filename without the ".dialog" extension. Calling this method opens the dialog file, selects one of the statements, and converts that text to speech. OVOS speaks a statement from the dialog file. In this example, OVOS might say "The tomato is a fruit of the nightshade family".

Remember, OVOS has a language setting that determines from which directory to find the dialog file.

#### File locations

The [Skill Structure](skill-structure.md) section describes where to place the Intent file and
dialog file. Put both in `locale/en-us`.

You will also see an older split layout in existing skills: the dialog file in `dialog/en-us`
and the intent file in `vocab/en-us`. `dialog` and `vocab` are **deprecated**. A skill that you
read can use them, but do not start a new skill that way. When `locale/<lang>/` exists, OVOS does
not read `dialog/<lang>/` or `vocab/<lang>/`. This applies also to a file that only the old
directory has. When you move a skill to `locale`, move all the files of a language together.

### Statements with variables

The second template intent ([Padatious](padatious-pipeline.md)), **do_you_like.intent**, demonstrates the use of variables in the Intent file and in one of the dialog files:


`do_you_like.intent`

```text
do you like tomatoes
do you like {type} tomatoes

```


`like_tomato_type.dialog`

```text
I do like {type} tomatoes
{type} tomatoes are my favorite

```


`like_tomato_generic.dialog`

```text
I do like tomatoes
tomatoes are my favorite

```


Compare these two dialog files. The **like_tomato_generic.dialog** file contains only simple statements. The statements in the **like_tomato_type.dialog** file include a variable named `type`. The variable is a placeholder in the statement specifying where text may be inserted. The `speak_dialog()` method accepts a dictionary as an optional parameter. If that dictionary contains an entry for a variable named in the statement, the value from the dictionary is inserted at the placeholder's location.


Dialog file variables are formed by surrounding the variable's name with curly braces.
In OVOS parlance, curly braces are known as a _mustache_.

For multi-line dialog files, be sure to include the **same** variable on **all** lines.


The Tomato Skill code snippet:

```python
    @intent_handler('do_you_like.intent')
    def handle_do_you_like(self, message):
        tomato_type = message.data.get('type')
        if tomato_type is not None:
            self.speak_dialog('like_tomato_type',
                              {'type': tomato_type})
        else:
            self.speak_dialog('like_tomato_generic')

```

When the User says "Hey Mycroft, do you like red tomatoes?", the second of the two Intent lines, "do you like {type} tomatoes", is recognized by OVOS. The value 'red' is returned in the message dictionary assigned to the 'type' entry when `handle_do_you_like()` is called.

The line `tomato_type = message.data.get('type')` extracts the value from the dictionary for the entry 'type'. In this case, the variable `tomato_type` receives the value 'red'. `speak_dialog()` is called with the 'like_tomato_type' dialog file, and a dictionary with 'red' assigned to 'type'. The statement "I do like {type} tomatoes" might be randomly selected. After inserting the value 'red' for the placeholder variable {type}, OVOS would say: "I do like red tomatoes".

Should the User say "Hey Mycroft, do you like tomatoes?", the first line in the Intent file, "do you like tomatoes", is recognized. There is no variable in this line.

When `handle_do_you_like()` is called, `message.data` has no `type` entry. It still holds other keys, for example `utterance` and `lang`. This means `tomato_type` is `None`. `speak_dialog('like_tomato_generic')` is called, and OVOS might reply with "I do like tomatoes".

## Waiting for speech

By default, the `speak_dialog()` method is non-blocking. Any code following the call to `speak_dialog()` executes while OVOS is talking. This lets your Skill perform actions while it is speaking.

Rather than telling the User that we are fetching some data, then going out to fetch it, we can do both things at once for a better experience.

However, sometimes a Skill must wait until the statement has been spoken before it does something else. Use the `wait` parameter for this.

### Wait Parameter

We can pass a `wait=True` parameter to our `speak_dialog()` method. The method then blocks until the statement has been spoken, or for at most 15 seconds. Pass a number instead of `True` to set another limit in seconds.

```python
@intent_handler('what_is_a_tomato.intent')
def handle_what_is(self, message):
    """Speaks a statement from the dialog file.
       Waits (i.e. blocks) within speak_dialog() until
       the speaking has completed. """
    self.speak_dialog('tomato_description', wait=True)
    self.log.info("I waited for you")

```

## Using translatable resources

There may be a situation where the dialog file and the `speak_dialog()` method do not give the Skill enough flexibility. For instance, there may be a need to manipulate the statement from the dialog file *before* having it spoken by OVOS, or to load a list/lookup table of localized strings.

Use the skill's `SkillResources` object, available as `self.resources`. It is initialized per language for the current [Session](session.md) and exposes loaders for each resource type. Each loader uses the same `locale/<lang>/` directory system, so the right localized file is chosen automatically.

```python
# render a random line from a .dialog file (with mustache substitution),
# WITHOUT speaking it
text = self.resources.render_dialog("how_are_you", {"name": "Alice"})

# load a list of strings from a .list file
items = self.resources.load_list_file("options")

# load a {name: value} lookup from a .value file (CSV-style entries)
mapping = self.resources.load_named_value_file("synonyms")

# load lines from a .template file
templates = self.resources.load_template_file("greeting")
```

> The legacy `self.translate()`, `self.translate_list()`, `self.translate_namedvalues()` and `self.translate_template()` helper methods have been **removed** from `OVOSSkill`. Use the `self.resources.*` loaders shown above instead. [Migrating from Mycroft](migrating-from-mycroft.md) lists the replacement for each helper.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Settings](skill-settings.md)
**Related:** [Session Aware Skills](session.md) · [Asking the User for Responses in OVOS Skills](prompts.md) · [Dialog Transformers](dialog-transformers.md) · [Resource Files](resource-files.md) · [SSML](ssml.md)
