# Cool Things You Can Do

<!-- agent-hint
covers: fun things to try: jokes, parrot, personas, voices
source: OpenVoiceOS/ovos-skill-icanhazdadjokes:__init__.py, OpenVoiceOS/ovos-skill-parrot:__init__.py, TigreGotico/phoonnx:phoonnx/opm.py, OpenVoiceOS/ovos-tts-plugin-edge-tts:ovos_tts_plugin_edge_tts/__init__.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-examples.md
-->

!!! abstract "In a nutshell"
    OVOS is a voice-first assistant. You can point it at other people's brains, other people's
    voices, and your own code. Here is a tour of fun, slightly silly things you can build or
    turn on. Each one is a real OVOS skill or feature, with a link to go deeper. Some are
    installed by default, and some you add yourself. You need no hardware skills to start. The
    last example combines several pieces for a Halloween-prop style build.

---

## Make it tell jokes

The [Dad Jokes skill](skill-examples-fun.md#dad-jokes)
([`ovos-skill-icanhazdadjokes`](https://github.com/OpenVoiceOS/ovos-skill-icanhazdadjokes)) answers
"tell me a joke" or "do you know any Chuck Norris jokes?". It has a few categories, such as dad,
Chuck Norris and programmer jokes.

For another topic, such as "tell me a joke about dentists",
it says that it cannot find a joke.

A RaspOVOS image includes the skill, and `ovos-installer` adds it with the `extra-skills` feature.
To add it yourself, first activate the Python environment that OVOS runs in. On `ovos-installer`
and RaspOVOS systems, run `source ~/.venvs/ovos/bin/activate`. Then run
`pip install ovos-skill-icanhazdadjokes` and restart OVOS:

--8<-- "snippets/restart-ovos.md"

## Turn it into a parrot

The [Parrot skill](skill-examples-fun.md#parrot)
([`ovos-skill-parrot`](https://github.com/OpenVoiceOS/ovos-skill-parrot)) makes OVOS repeat whatever
you say back to you. "Repeat Once upon a midnight dreary…" or "say Goodnight, Gracie" gets echoed
verbatim. It's a fun way to show that speech really is captured and understood, not faked.

Say "start parroting" to make OVOS repeat each thing that you say after the wake word. Say "stop
parroting" to end it. The echo also stops after 300 seconds without an utterance, which is the
default of `skills.converse.timeout`.

The default virtualenv method of `ovos-installer` and the RaspOVOS image include the skill. If your
system does not have it, run `pip install ovos-skill-parrot` in the environment that OVOS runs in,
then restart OVOS.

## Give it a personality in three steps

Beyond built-in skills, OVOS can hand off anything it doesn't understand to a large language model,
answering ChatGPT-style. The [Personas page](personas.md) has the full three-step recipe:

1. Install a chat backend: a cloud [OpenAI-compatible](openai-plugin.md) model or a fully local
   [GGUF](gguf-plugin.md) model.
2. Create a small persona JSON file describing who it is.
3. Turn on the [persona pipeline](persona-pipeline.md) so unanswered questions reach it.

Give the persona a name and a system prompt ("You are a grumpy pirate who answers every question
in character"). Every fallback question then gets answered in that voice. This is a cheap way to
build a themed assistant for a party or a kid's room.

## Change its voice

Swapping which [TTS plugin](tts-plugins.md) OVOS uses changes what it sounds like. Some plugins
also expose several distinct voices through their own `voice` config key. For example,
[`ovos-tts-plugin-phoonnx`](tts-plugins-reference.md#ovos-tts-plugin-phoonnx)
picks a specific model and speaker with `"voice": "OpenVoiceOS/matxa-cat-multiaccent-wavenext"`
plus a `speaker_id` (the model holds four Catalan dialects with two speakers each), and
[`ovos-tts-plugin-edge-tts`](tts-plugins-reference.md#ovos-tts-plugin-edge-tts) offers dozens of
cloud voices across many languages and accents. The source code is in the
[phoonnx](https://github.com/TigreGotico/phoonnx) and
[edge-tts plugin](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts) repositories.

!!! warning "Alpha channel only"
    The `matxa-cat-multiaccent-wavenext` voice and the `speaker_id` key need a prerelease of
    `phoonnx`. The voice also needs the `espeak` extra, because it uses the eSpeak phonemizer.
    Install both in the environment that OVOS runs in:

    ```bash
    pip install -U --pre -U "phoonnx[espeak]"
    ```

    The prerelease of `ovos-tts-plugin-edge-tts` uses your `voice` only when it is a voice for the
    language of the request. Otherwise it speaks with the first voice of that language. For
    example, on an `en-US` assistant, `en-GB-SoniaNeural` gives `en-US-AriaNeural`. To use a
    British voice, set the assistant language (`lang`) to `en-GB`.

Set the plugin (and, where supported, its `voice`) under the `tts` section of `mycroft.conf` and
restart to hear the change:

--8<-- "snippets/restart-ovos.md"

## Change how it sounds

Most spoken replies are flat, one-tone sentences, but they don't have to be. The reliable way
to change how OVOS sounds is to pick a different [TTS plugin or voice](tts-plugins.md), as in
the section above. An eerie voice, a different accent, or a faster or slower speaker all exist as
plugin/voice choices, and they work the same on every install. [SSML](ssml.md) markup (pauses,
emphasis, a slower rate for one sentence) exists too. It is an **experimental**,
engine-dependent feature that most TTS plugins ignore. Treat it as a niche option for the few
engines that support it, not the primary way to change a voice's character.

## Combine it all: a Halloween prop

None of the above needs to be used alone. A classic seasonal build, a talking jack-o'-lantern or
skeleton that reacts to trick-or-treaters, is really just three ordinary OVOS pieces stacked
together:

1. **A scheduled greeting.** Use
   `self.schedule_repeating_event(handler, None, 180, name="spooky-greeting")` to make the prop
   speak on its own every three minutes, unprompted. For example, the handler says "Who dares
   approach?". Call `self.cancel_scheduled_event("spooky-greeting")` to stop it. See
   [Scheduling Events](ovos-skill.md#scheduling-events).
2. **A spooky voice.** Pick an eerie-sounding [TTS voice](tts-plugins.md) so the scheduled lines
   and any replies sound in character.
3. **A parrot-style reply for trick-or-treaters.** Reuse the same idea as the
   [Parrot skill](skill-examples-fun.md#parrot). Echo back whatever the kids say, in the spooky
   voice, for an instant "it's alive!" reaction. Or use
   [`converse`](recipe-multi-turn-conversation.md)
   to hold a short back-and-forth instead of a single line.

Nothing here needs custom hardware. A device that runs OVOS, with a microphone and a speaker, is
enough to try the pattern indoors before building it into a prop.

By default, a trick-or-treater
must say the wake word first, unless your skill asks a question with
[`get_response`](recipe-multi-turn-conversation.md). The experimental
[`listener.continuous_listen`](speech-service.md#listening-state-machine) setting removes the wake
word. See [Hardware Integrators](hardware-integrators.md) for the boards that OVOS runs on and for
how to drive your own LEDs and buttons.

!!! note "This one's for people who write skills"
    The Halloween-prop recipe above uses skill code (`self.schedule_repeating_event`, `converse`) rather
    than voice/config alone. If you haven't written a skill yet, [Your First Skill](first-skill.md)
    is a gentler starting point.

## Play your own music, or control your smart home

OVOS plays internet radio ([PyRadios](skill-examples-media.md#pyradios),
[SomaFM](skill-examples-media.md#somafm)) and local audio files through
[MediaProvider plugins](ocp-pipeline.md#mediaprovider-plugins).

A default `ovos-installer` install
includes none of these plugins. With the virtualenv method it includes the Spotify playback plugin,
which needs a Spotify Premium account and its own setup, but no plugin that searches Spotify or
another streaming service. Install the providers that you want, as
[Music & Radio](skill-examples-media.md) shows. See [Media Plugins](media-plugins.md) for the
playback backends that you can add.

!!! warning "Alpha channel only"
    The OCP pipeline loads MediaProvider plugins from version 1.3.0a1 of
    `ovos-ocp-pipeline-plugin`. The stable release does not load them. The provider packages have
    only prereleases. For example, for SomaFM:

    ```bash
    pip install -U --pre -U "ovos-ocp-pipeline-plugin>=1.3.0a1" ovos-media-provider-somafm
    ```

Turning lights and other smart-home devices on and off by voice is also not built in. It needs a
separate skill that talks to Home Assistant. See [OVOS & Home Assistant](home-assistant.md) for
the setup and example commands.

---

**Read next:** [What can I say?](skill-examples.md)
**Related:** [Make it yours](personalize.md) · [Skill Cookbook](skill-cookbook.md) · [Personas & PersonaService](personas.md) · [OVOS & Home Assistant](home-assistant.md)
