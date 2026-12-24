# SSMLBuilder 

<!-- agent-hint
covers: the SSMLBuilder class and how TTS plugins filter and read SSML tags
source: OpenVoiceOS/ovos-utils:ovos_utils/ssml.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-tts-plugin-espeakNG:ovos_tts_plugin_espeakng/__init__.py, OpenVoiceOS/ovos-tts-plugin-polly:ovos_tts_plugin_polly/__init__.py, OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, TigreGotico/phoonnx:phoonnx/opm.py, TigreGotico/phoonnx:phoonnx/ssml.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-plugins.md
-->

!!! warning "Maturity: Alpha — most TTS plugins do not support SSML"
    See the [Maturity Scale](maturity.md). SSML handling works end to end, but almost no
    TTS plugin acts on the tags, so treat every SSML effect as optional polish. SSML support
    is **experimental** and engine-dependent, not universal. Most TTS plugins ignore or strip
    SSML tags entirely rather than acting on them. The
    [**espeakNG**](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG) and
    [**Amazon Polly**](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly) plugins act on
    SSML markup. Most other plugins declare no SSML support, and OVOS removes the tags before
    synthesis. A plugin that declares some tags can also receive tags that it does not support
    (see [below](#ssml-support-in-tts-plugins)). Do not build a skill that *depends* on SSML
    for meaning. If a voice effect matters, choose a TTS plugin/voice that can actually
    produce it instead.

!!! abstract "In a nutshell"
    Normally the assistant just reads text aloud in a flat voice. SSML is a way to add stage directions to that text: pause here, say this word louder, slow down, whisper, change the pitch. This makes speech sound more natural and expressive. The `SSMLBuilder` helper lets you add those directions without memorizing the markup by hand. **Most TTS voices do not actually support SSML.** For a voice with no SSML support that is harmless: OVOS strips the directions and reads the plain words. For spoken replies in general, see [Statements](statements.md). For term definitions, see the [Glossary](glossary.md).

## What is SSML?

Speech Synthesis Markup Language (SSML) is a markup language used to enhance synthesized speech output. It provides developers with a way to control various aspects of speech synthesis, such as pronunciation, intonation, volume, and speed, by using predefined tags and attributes.

SSML allows developers to create more natural and expressive speech output, making interactions with voice-based applications more engaging and user-friendly.

These use cases demonstrate how SSML can be applied in various contexts to improve the quality, expressiveness, and accessibility of synthesized speech output, ultimately enhancing the overall user experience.

1. **Narration with Emphasis**: In storytelling applications or audiobooks, developers can use SSML to emphasize specific words or phrases to convey emotions or highlight key points in the narrative. For example, during a suspenseful moment in a story, the narrator's voice could be slowed down for dramatic effect using SSML.


2. **Interactive Voice Responses**: In voice-based applications such as virtual assistants or customer service bots, SSML can be used to provide more natural and engaging interactions with users. For instance, developers can use SSML to insert pauses between sentences to mimic natural speech patterns or adjust the pitch and volume of the voice to convey empathy or urgency.


3. **Educational Content**: SSML can be valuable in educational applications where synthesized speech is used to deliver instructional content or quizzes. Developers can use SSML to modify the speaking rate to accommodate different learning paces or employ phonetic pronunciation tags to ensure correct pronunciation of specialized terms or foreign words.


4. **Accessibility Features**: For applications designed to assist users with visual impairments or reading difficulties, SSML can improve accessibility. Developers can use SSML to provide auditory cues, such as tone changes or speech emphasis, to indicate important information or user interface elements.


## SSMLBuilder

The `SSMLBuilder` class simplifies the creation of SSML strings by providing intuitive methods to control various aspects of speech synthesis. It offers a range of methods for manipulating text, adjusting timing and prosody, specifying voice and phoneme characteristics, and more.

`SSMLBuilder(speak_tag=True)` wraps the output in `<speak>`. `SSMLBuilder(ssml_tag=True)` wraps it in `<ssml>`.

```python
from ovos_utils.ssml import SSMLBuilder
from ovos_workshop.skills import OVOSSkill

class MySkill(OVOSSkill):

    def handle_intent(self, message):
        # Create an instance of SSMLBuilder (speak_tag=True wraps output in <speak>)
        ssml_builder = SSMLBuilder(speak_tag=True)
        
        # Generate SSML
        ssml_text = ssml_builder.sentence("Hello, world!").pause(500, "ms").say_slow("How are you today?").build()
        
        # Output:
        # "<speak>\n<s>Hello, world!</s> <break time=500ms/> <prosody rate='0.4'>How are you today?</prosody>\n</speak>"
        
        # Speak the SSML text
        self.speak(ssml_text)

```

!!! warning "Unquoted attributes"
    `pause()`, `pause_by_strength()`, `audio()`, `phoneme()` and `voice()` write attribute
    values without quotes. The result is not well-formed XML, and an XML parser rejects it.
    For values without spaces and quotes, add the quotes before you speak the text:

    ```python
    import re

    ssml_text = re.sub(r"\b(time|strength|src|name|ph)=([^'\"\s>]+?)(/?>)", r"\1='\2'\3", ssml_text)
    ```

`say_strong`, `say_weak`, `say_softly` and `say_auto_breaths` write Amazon extension tags
(`amazon:effect` and `amazon:auto-breaths`). The Polly plugin reads them.

`whisper` and `say_whispered` write a `<whispered>` tag, which is not standard SSML. Only the
Polly plugin translates it.

!!! warning "Alpha channel only"
    The prerelease of the Polly plugin translates the `<whispered>` tag pair correctly. The
    stable release also puts the `name` attribute in the closing tag, which is not valid XML.

    A prerelease of [phoonnx](https://github.com/TigreGotico/phoonnx) reads the Amazon
    extension tags, but not `<whispered>`. For phoonnx, write
    `<amazon:effect name="whispered">text</amazon:effect>`.

### Text Manipulation

1. `sub(alias, word)`: Replaces a word with a specified alias.


2. `emphasis(level, word)`: Emphasizes a word with a specified level.


3. `parts_of_speech(word, role)`: Specifies the usage or role of a word.


4. `pause_by_strength(strength)`: Inserts a pause with a specified strength.


5. `sentence(text)`: Wraps text with `<s>` tags to denote a sentence.


6. `say_emphasis(text)`: Emphasizes the text strongly.


7. `say_strong(text)`: Modifies the vocal-tract length to increase speech intensity.


8. `say_weak(text)`: Modifies the vocal-tract length to decrease speech intensity.


9. `say_softly(text)`: Modifies the phonation to produce softer speech.


10. `say_auto_breaths(text)`: Adds automatic breaths to the speech.


11. `paragraph(text)`: Wraps text with `<p>` tags to denote a paragraph.


12. `audio(audio_file, text)`: Embeds audio with specified text.

### Timing and Prosody

1. `pause(time, unit)`: Inserts a pause for a specified duration.


2. `prosody(attribute, text)`: Wraps the text in `<prosody>`. `attribute` is the complete attribute string, for example `rate='slow'`.


3. `pitch(pitch, text)`: Changes the pitch of the text.


4. `volume(volume, text)`: Modifies the volume of the text. `volume` must be a string.


5. `rate(rate, text)`: Adjusts the speaking rate of the text.

### Voice and Phoneme

1. `say(text)`: Adds normal speed text to SSML.


2. `say_loud(text)`: Increases the volume of the text.


3. `say_slow(text)`: Slows down the speaking rate of the text.


4. `say_fast(text)`: Speeds up the speaking rate of the text.


5. `say_low_pitch(text)`: Lowers the pitch of the text.


6. `say_high_pitch(text)`: Raises the pitch of the text.


7. `say_whispered(text)`: Converts text into whispered speech.


8. `phoneme(ph, text)`: Specifies the phonetic pronunciation of the text.


9. `voice(voice, text)`: Specifies the voice to use for the text.


10. `whisper(text)`: Converts text into whispered speech.

!!! warning "espeakNG and signed percentages"
    The espeakNG plugin removes the sign from a value such as `-10%` or `+10%` and sends `0.1`
    for each. With this plugin, `say_low_pitch()` and `say_high_pitch()` give the same result.

### Build and Utility

1. `build()`: Constructs the final SSML string. Call it one time for each builder. A second call adds the outer tags again.


2. `remove_ssml(text)`: Removes SSML tags from the given text.


3. `extract_ssml_tags(text)`: Extracts SSML tags from the given text.

## SSML Support in [TTS](tts-plugins.md) Plugins

### Engines that support SSML

Most [TTS plugins](tts-plugins.md) declare no SSML support at all. These two plugins in the
OVOS plugin set declare SSML tags and act on them:

| Plugin | Declared tags (`ssml_tags`) |
|--------|----------------|
| [ovos-tts-plugin-espeakNG](tts-plugins-reference.md#ovos-tts-plugin-espeakng) | `speak`, `say-as`, `voice`, `audio`, `prosody`, `break`, `emphasis`, `sub`, `tts:style`, `p`, `s`, `mark` |
| [ovos-tts-plugin-polly](tts-plugins-reference.md#ovos-tts-plugin-polly) | `speak`, `say-as`, `voice`, `prosody`, `break`, `emphasis`, `sub`, `lang`, `phoneme`, `w`, `whisper`, `p`, `s`, `mark`, plus the Amazon-specific `amazon:auto-breaths` and `amazon:effect` |

A declared tag is not always a tag that the engine supports. The Polly plugin declares `voice` and
`whisper`, but Amazon Polly does not support them. With a standard, neural or long-form voice, it
returns an error for an unsupported tag. See the
[tags that Amazon Polly supports](https://docs.aws.amazon.com/polly/latest/dg/supportedtags.html).

For a plugin that declares no `ssml_tags`, OVOS strips the SSML tags before synthesis (see
below). Check the source of a plugin for its `ssml_tags` list.

!!! warning "Alpha channel only"
    The prerelease of the Polly plugin also declares `amazon:domain` and the legacy
    `whispered` tag.

    A prerelease of [phoonnx](https://github.com/TigreGotico/phoonnx), an offline engine, reads
    SSML 1.1 and the Amazon Polly and Alexa extensions. Its plugin is
    [ovos-tts-plugin-phoonnx](tts-plugins-reference.md#ovos-tts-plugin-phoonnx). See
    [SSML in phoonnx](https://github.com/TigreGotico/phoonnx/blob/dev/docs/ssml.md) for each
    element. Install it with:

    ```bash
    pip install -U --pre phoonnx
    ```

    Use `SSMLBuilder(speak_tag=True)` with phoonnx. If the only tags in a text are `<p>`,
    `<s>`, `<sub>`, `<audio>` or `<mark>`, phoonnx reads them as markup only inside `<speak>`.
    phoonnx overrides `validate_ssml()`, so an SSML document goes to its `get_tts()` unchanged.
    If phoonnx cannot parse a document, for example one with unquoted attributes, it speaks only
    the plain words. Do not use `say_loud()` with phoonnx: it writes `volume='1.6'`, which phoonnx
    reads as 1.6 percent of the full level. Use `volume("loud", text)`.

!!! tip "It is safe to send SSML to engines that don't support it"
    **Most TTS engines do not support SSML.** That's fine: for a `speak` message, an engine that
    declares no SSML tags does not get the markup. The base `TTS` class **strips the tags before
    such an engine sees them**, so it speaks the plain text and nothing breaks. An engine that
    declares tags receives markup, so send well-formed SSML with only the tags that the engine
    supports. You only need an SSML-capable engine if you actually want the *effect* (a pause,
    emphasis, a pitch change) to be heard.

By default a plugin declares **no** SSML support: the `ssml_tags` list is empty, so OVOS removes
all SSML before synthesis. A plugin opts in by passing `ssml_tags=[...]` (the standard tags it can
handle) to the `TTS` base class. The base class then does the filtering for it. See
[Writing a TTS Plugin](tts-plugin-development.md).

The default TTS plugin, [ovos-tts-plugin-server](https://github.com/OpenVoiceOS/ovos-tts-server-plugin),
declares no tags. With the default configuration, OVOS removes all SSML before the text goes to
the server. To hear SSML effects, set `tts.module` to a plugin that declares SSML tags.

The base class filters the text as follows:

- **SSML Validation**: `validate_ssml()` runs on the text *before* it reaches the engine's
  `get_tts()`. If `ssml_tags` is empty (the common case), **every** tag is stripped via
  `remove_ssml()`. If the engine declared some supported tags, a tag is kept when a declared
  name is a substring of it. A short declared name such as `"p"` or `"s"` therefore keeps most
  tags, and an undeclared tag can reach the engine.


- **SSML Tag Handling**: for the tags an engine *does* support, `modify_tag()` lets the plugin
  rewrite each one (e.g. translate a standard tag into a vendor-specific form) before it is passed
  through to synthesis.

For a `speak` message, only a plugin with an empty `ssml_tags` is sure to get plain text. A plugin
that declares tags must handle undeclared tags in `get_tts()`. In the stable release of
`ovos-audio`, the `speak:b64_audio` handler does not call `validate_ssml()`, so with that message
each plugin gets the text with its markup.

!!! warning "Alpha channel only"
    This excerpt shows `TTS.modify_tag()` and `TTS.validate_ssml()` in the prerelease of
    `ovos-plugin-manager`, from
    [`ovos_plugin_manager/templates/tts.py`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/tts.py).
    The stable release filters the tags in the same way, but it does not process the
    `<speak>` pair first, so the text outside `<speak>` stays. Install the prerelease with:

    ```bash
    pip install -U --pre ovos-plugin-manager
    ```

    ```python
    def modify_tag(self, tag):
        """Hook to rewrite a supported SSML tag before synthesis."""
        return tag

    def validate_ssml(self, utterance):
        """Remove the SSML tags that the engine does not support."""

        if not self.ssml_tags or "speak" not in self.ssml_tags:
            utterance = self.format_speak_tags(utterance, False)
        elif "<speak>" in utterance or "</speak>" in utterance:
            # normalize speak tags that are present, never inject them
            utterance = self.format_speak_tags(utterance)

        if not self.ssml_tags:
            return self.remove_ssml(utterance)

        for tag in SSML_TAGS.findall(utterance):
            if any(supported in tag for supported in self.ssml_tags):
                utterance = utterance.replace(tag, self.modify_tag(tag))
            else:
                utterance = utterance.replace(tag, "")

        return utterance.replace("  ", " ")
    ```

### Platform-Specific SSML Handling

Some TTS plugins, like the PollyTTS plugin, may support platform-specific SSML tags that are not part of the standard specification. For example, Amazon Polly supports additional SSML tags specific to Amazon's speech synthesis service.

The `PollyTTS` plugin passes a list of supported tags, standard and Amazon-specific, to its base
class. It rewrites the legacy `<whispered>` tag as an Amazon `amazon:effect` tag.

!!! warning "Alpha channel only"
    This excerpt shows the prerelease of the plugin, which builds on `StreamingTTS`. The stable
    release builds on the `TTS` base class. Install the prerelease with:

    ```bash
    pip install -U --pre ovos-tts-plugin-polly
    ```

    ```python
    class PollyTTS(StreamingTTS):
        def __init__(self, *args, **kwargs):
            ssml_tags = ["speak", "say-as", "voice", "prosody", "break", "emphasis",
                         "sub", "lang", "phoneme", "w", "whisper", "amazon:auto-breaths",
                         "amazon:domain", "whispered", "p", "s", "amazon:effect", "mark"]
            super().__init__(*args, **kwargs, audio_ext="mp3",
                             ssml_tags=ssml_tags, validator=PollyTTSValidator(self))
            # client and voice setup follow

        @staticmethod
        def _prepare_text(sentence):
            sentence = re.sub(r"<whispered\s*>",
                              '<amazon:effect name="whispered">', sentence)
            sentence = re.sub(r"</whispered\s*>", "</amazon:effect>", sentence)
            tags = (r"(?:speak|say-as|voice|prosody|break|emphasis|sub|lang|phoneme|w|p|s|mark|"
                    r"amazon:(?:auto-breaths|effect|domain))")
            text_type = "ssml" if re.search(rf"</?{tags}(?:\s[^>]*)?/?>", sentence) else "text"
            if text_type == "ssml" and not re.search(r"<speak(?:\s|>)", sentence):
                sentence = f"<speak>{sentence}</speak>"
            return sentence, text_type
    ```

    The plugin sends the text to Amazon Polly as SSML when it finds a known tag. It adds
    `<speak>` when the text has no opening `<speak>` tag.

### Behavior with Plugins That Do Not Support SSML

When SSML text is sent to a TTS plugin that does not support SSML, again **the common case**,
OVOS strips the tags (via `remove_ssml()`) before the engine runs, and the engine speaks the
remaining plain text. The SSML-specific effects (pauses, emphasis, prosody) are simply **dropped**.
Nothing errors, and the user still hears the words.

Only the TTS step removes the tags. The `speak` bus message keeps the markup. Code that shows the
utterance as text must call `SSMLBuilder.remove_ssml(text)`.

Because of this, **you do not need to check for SSML support when the engine declares no SSML tags.**
An engine that declares SSML tags receives the markup, so the markup must be well-formed and must
use only tags that the engine supports. Amazon Polly rejects invalid SSML and unsupported tags,
for example the output of `voice()`, or of `audio()` inside `<speak>`. The default configuration
has no fallback TTS, so the user then hears nothing (see the "Unquoted attributes" warning above).
Then consider whether the effect *matters*: if a pause or emphasis
is essential to be heard, choose one of the [engines that support SSML](#engines-that-support-ssml).
If it is just a nice-to-have, emit the SSML anyway and let non-supporting engines fall back to the
plain text.

---

*Source code: [OpenVoiceOS/ovos-utils](https://github.com/OpenVoiceOS/ovos-utils).*

---
**Read next:** [Customization](customization.md)
**Related:** [Statements](statements.md) · [TTS Plugins](tts-plugins.md) · [Accessibility](accessibility.md) · [Resource Files](resource-files.md) · [Skill Metadata File](skill-json.md)
