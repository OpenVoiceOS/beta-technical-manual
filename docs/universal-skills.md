# UniversalSkill

<!-- agent-hint
covers: UniversalSkill, UniversalFallback and the translation of incoming messages and replies
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/auto_translatable.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/language.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-classes-reference.md
-->

!!! abstract "In a nutshell"
    A "Universal" skill has handler code that works in one language, while the intent files stay per language. It translates what the user said into your chosen working language before your handler runs. It is designed to translate your replies back into the user's language, but a [known fault](#overview) stops this. Think of it as a built-in interpreter between the user and your handler. It needs translation plugins to work. For the family of skill templates see [Skill Classes](skill-classes.md). For term definitions see the [Glossary](glossary.md).

The `UniversalSkill` class, from [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop), translates the messages that a skill receives into one internal language. See the [class reference](skill-classes-reference.md#universalskill).

Use it when native language support is not feasible. It gives you a simple way to handle multilingual interactions.

> A `UniversalFallback` class (`ovos_workshop.skills.auto_translatable.UniversalFallback`) combines `UniversalSkill` with `FallbackSkill` for auto-translating [fallback](fallbacks.md) handlers. Do not use the `UniversalCommonQuerySkill` class that stable `ovos-workshop` 8 has. The answer of a `@common_query` handler is spoken with `self.speak`, which has a [known fault](#overview). For translated question answering, use `@common_query` on a plain `OVOSSkill`, and translate the question and the answer with `self.translator`.

!!! warning "Alpha channel only"
    `ovos-workshop` 8.0.4a3 and later do not have the `UniversalCommonQuerySkill` class. See
    [CommonQuerySkill removal](migration-workshop-7.md#commonqueryskill-removal). To install a
    prerelease, run `pip install -U --pre ovos-workshop`.

!!! bug "Known fault in `UniversalFallback`"
    `UniversalFallback` calls the handler as `handler(self, message)`. A bound method, such as
    a `@fallback_handler` method, then gets `self` twice. A handler declared as
    `(self, message)` raises `TypeError`, and the fallback does not handle the utterance.
    Declare the handler as `(self, *args)` and read `message = args[-1]`, as the
    [class reference](skill-classes-reference.md#universalfallback) shows.

A `UniversalFallback` subclass must also implement `can_answer`. That method receives the utterances without translation.

## Overview

This skill ensures that intent handlers receive utterances in the skill's internal language. The class is designed for handlers that reply in the same internal language, but a [known fault](#overview) stops the translation of the reply. Give the base `speak` method a reply in the session language, as shown below.

Write `internal_language` in canonical BCP-47 form, for example `en-US`. The skill compares it with the session language as text.

`speak_dialog` and the other resource methods read the files of the session language (`self.lang`), not of `internal_language`. When the locale folder of that language has no file for a dialog, the skill speaks the dialog name. When the skill has no locale folder for that language, `speak_dialog` raises `TypeError` if the language is not `internal_language` or `autodetect` is `True`. To get the text of a dialog file in the internal language, use `self.load_lang(lang=self.internal_language).dialog_renderer.render("key", {})`.

!!! bug "Known fault: replies are not translated into the user's language"
    `UniversalSkill.speak` gives the translator the two languages in the wrong order. It asks
    for a translation from the user's language into `internal_language`, so the user does not
    hear the reply in their language. `speak_dialog` uses `speak`, so it has the same fault.
    To reply in the user's language, translate the reply in the skill and call the base method:

    ```python
    from ovos_workshop.skills.ovos import OVOSSkill

    # inside a handler
    reply = "Hello, how are you?"
    if self.lang != self.internal_language:
        reply = self.translate_utterance(reply, target_lang=self.lang,
                                         sauce_lang=self.internal_language)
    OVOSSkill.speak(self, reply)
    ```

    A dialog file of the user's language needs no translation:
    `OVOSSkill.speak(self, self.dialog_renderer.render("key", {}))`.

> **NOTE:** The `self.lang` attribute reflects the original query language, while received utterances are always in `self.internal_language`.

!!! warning "Intent matching happens before translation"
    The skill translates the message inside the handler, after the intent is already matched.
    Intent and vocabulary files are registered for the device `lang` and `secondary_langs`, not
    for `internal_language`. The skill must ship `locale/<lang>/` intent files for each of those
    languages. To translate the utterance before intent matching, use
    [Bidirectional Translation](bidirectional-translation.md).

The translation step changes only the keys in `translate_keys`, and the Adapt `__tags__` value. A slot value that the intent engine extracted stays in the user's language, unless you name its key in `translate_keys`. Your list replaces the default list, `["utterance", "utterances"]`.

## Language Plugins

`UniversalSkill` uses the [Translation plugins](translation-plugins.md) that `mycroft.conf` names. The default configuration selects the two server plugins below. They come from [ovos-translate-server-plugin](https://github.com/OpenVoiceOS/ovos-translate-server-plugin), which `ovos-workshop` does not install:

```bash
pip install ovos-translate-server-plugin
```

The plugins are clients of [`ovos-translate-server`](translate-server.md). The default configuration selects them with these two keys (the `fallback_module` entries of the section are not shown):

```javascript
  // Translation plugins
  "language": {
    // by default uses public servers
    // https://github.com/OpenVoiceOS/ovos-translate-server    
    "detection_module": "ovos-lang-detector-plugin-server",
    "translation_module": "ovos-translate-plugin-server"
  },

```

!!! warning "Latency and missing-plugin behavior"
    Every incoming utterance and every spoken reply that needs translating adds a round trip
    to the configured translation plugin. This can be a remote server call for
    `ovos-translate-plugin-server`, or local model inference for an offline plugin. Plan for
    this extra delay before speech starts.

    If a configured plugin fails to load, the plugin factory can try the `fallback_module` of
    that plugin. The default configuration sets one for both server plugins. Stable
    `ovos-plugin-manager` 2 tries a fallback only when the `language` section also has a key
    with the name of the fallback plugin. The default configuration has no
    `ovos-google-translate-plugin` key. To enable the translation fallback, install
    `ovos-google-translate-plugin` and add `"ovos-google-translate-plugin": {}` to the
    `language` section.

    When the chain ends with no plugin, `self.translator` raises the error, and the handler
    that needed the translation fails. A failure of the language detector does not stop the skill:
    `detect_language` logs the error and returns the language of the session.

    To keep the original text when a translation fails, wrap your own calls. This `try` block
    does not protect the automatic translation of messages:

    ```python
    try:
        translated = self.translator.translate(text, target="en")
    except Exception as e:
        self.log.warning(f"Translation unavailable, using original text: {e}")
        translated = text
    ```

!!! warning "Alpha channel only"
    `ovos-plugin-manager>=3.3.4a1` tries each named `fallback_module` and needs no such key:
    `pip install -U --pre ovos-plugin-manager`.

## Usage

### Initialization

```python

# Example initialization
from ovos_workshop.skills.auto_translatable import UniversalSkill

class MyMultilingualSkill(UniversalSkill):
    """
    Skill that auto translates input/output from any language

    This skill is designed to automatically translate input and output messages
    between different languages. The intent handlers are ensured to receive
    utterances in the skill's internal language, and they are expected to produce
    utterances in the same internal language.

    The `speak` method has a known fault: it does not translate a reply into the
    original query language (`self.lang`).

    NOTE: `self.lang` reflects the original query language, but received utterances
          are always in `self.internal_language`.
    """
    def __init__(self, *args, **kwargs):
        """
        Initialize the UniversalSkill.

        Parameters for super():

        - internal_language (str): The language in which the skill internally operates.


        - translate_tags (bool): Whether to translate the private __tags__ value (adapt entities).
                                 Default True; set False to skip translating that internal
                                 bookkeeping value if your skill doesn't rely on it.


        - autodetect (bool): If True, the skill will detect the language of the utterance
                            and ignore self.lang / Session.lang.

        - translate_keys (list): default ["utterance", "utterances"] 
                                 Keys in this list have their values translated in message.data.
                                 Your list replaces the default list.
        """
        # skill hardcoded in portuguese
        super().__init__(internal_language="pt-PT", translate_tags=True,
                         autodetect=False, translate_keys=["utterance", "utterances"],
                         *args, **kwargs)

```

### Intents and Utterances

Register intents with the `@intent_handler` decorator, or with `register_intent` and `register_intent_file`. All of them wrap the handler with the translation step. The handler must accept the `message` argument.

!!! warning "Alpha channel only"
    `@intent_handler` works on a `UniversalSkill` with `ovos-workshop>=9.10.6a1`:
    `pip install -U --pre ovos-workshop`. Stable `ovos-workshop` 8 has these faults
    ([ovos-workshop#745](https://github.com/OpenVoiceOS/ovos-workshop/issues/745)):

    - `@intent_handler` raises `TypeError` when the skill loads. `register_intent` with an
      `.intent` file name raises the same error. Use `register_intent_file` for `.intent`
      files, and `register_intent` for Adapt intents.
    - With `translate_tags=True` (the default), a message that needs translation and has no
      `__tags__` key raises `KeyError`. Pass `translate_tags=False` unless every message comes
      from Adapt.

The `speak` method is used to generate spoken responses.
It calls the translator when the session language differs from the skill's internal language, or autodetection is enabled. It passes the two languages in the wrong order: see the [known fault](#overview) and its workaround.

### Universal Intent Handler

!!! info
    Users should NOT use the `create_universal_handler` method manually in skill intents. `self.register_intent` already calls it for you.

The following example demonstrates its usage with `self.add_event`.

```python

# Example universal handler creation
def my_event_handler(message):
    # Your event handling logic here
    pass

# Manual usage with self.add_event
my_handler = self.create_universal_handler(my_event_handler)
self.add_event("my_event", my_handler)

```

## EnglishCatFacts [Skill](skill-design-guidelines.md) Example

This tutorial skill interacts with an API to fetch cat facts in English.

It uses the `UniversalSkill` class to support translations for other languages.

!!! warning "Alpha channel only"
    The `@intent_handler` form in this example needs `ovos-workshop>=9.10.6a1`:
    `pip install -U --pre ovos-workshop`. On stable `ovos-workshop` 8, remove the decorator, call
    `self.register_intent_file("cat_fact.intent", self.handle_cat_fact_request)` in
    `initialize`, and pass `translate_tags=False` to `super().__init__()`.

```python
from ovos_workshop.skills.auto_translatable import UniversalSkill
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import intent_handler


class EnglishCatFactsSkill(UniversalSkill):
    def __init__(self, *args, **kwargs):
        """
        This skill is hardcoded in english, indicated by internal_language
        """
        super().__init__(internal_language="en-US", *args, **kwargs)
        
    def fetch_cat_fact(self):
        # Your logic to fetch a cat fact from an API
        cat_fact = "Cats have five toes on their front paws but only four on their back paws."
        return cat_fact

    @intent_handler("cat_fact.intent")
    def handle_cat_fact_request(self, message):
        # Fetch a cat fact in self.internal_language
        cat_fact = self.fetch_cat_fact()
        # Translate to self.lang and call the base method (known fault in speak)
        if self.lang != self.internal_language:
            cat_fact = self.translate_utterance(cat_fact, target_lang=self.lang,
                                                sauce_lang=self.internal_language)
        OVOSSkill.speak(self, cat_fact)

```

In this example, the `EnglishCatFactsSkill` class extends `UniversalSkill`. The handler translates each cat fact into the user's language and calls the base `speak` method, because of the [known fault](#overview).


## SpanishDatabase Skill Example

This more advanced example is a skill that listens to bus messages.

The skill listens for messages containing a `"phrase"` payload in message.data. This payload is in the language of the bus message [Session](session.md). For a payload in any language, pass `autodetect=True`. The skill saves this phrase *in spanish* to a database. Then it translates a hardcoded spanish utterance into the Session language and speaks it.

```python
from ovos_bus_client.message import Message
from ovos_workshop.skills.auto_translatable import UniversalSkill
from ovos_workshop.skills.ovos import OVOSSkill

class SpanishDatabaseSkill(UniversalSkill):
    def __init__(self, *args, **kwargs):
        """
        This skill is hardcoded in spanish, indicated by internal_language
        """
        translate_keys=["phrase"] # translate "phrase" in message.data
        super().__init__(internal_language="es-ES",
                         translate_keys=translate_keys,
                         translate_tags=False,  # the message has no Adapt __tags__
                         *args, **kwargs)
    
    def initialize(self):
        # wrap the event into a auto translation layer
        handler = self.create_universal_handler(self.handle_entry)
        self.add_event("skill.database.add", handler)
        
    def handle_entry(self, message: Message):
        phrase = message.data["phrase"]  # assured to be in self.internal_language
        
        # Your logic to save phrase to a database
        
        reply = "agregado a la base de datos"
        # Translate to self.lang and call the base method (known fault in speak)
        if self.lang != self.internal_language:
            reply = self.translate_utterance(reply, target_lang=self.lang,
                                             sauce_lang=self.internal_language)
        OVOSSkill.speak(self, reply)

```

---
**Read next:** [Testing Skills with `ovoscope`](ovoscope-overview.md)
**Related:** [OCP Skills](ocp-skills.md) · [Common Query Framework](common-query.md) · [Fallback Skill](fallbacks.md) · [Skill Classes](skill-classes.md)
