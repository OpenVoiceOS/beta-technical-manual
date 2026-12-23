# Bidirectional Translation

<!-- agent-hint
covers: the utterance and dialog translation plugins, their options, a tested setup and its limits
source: OpenVoiceOS/ovos-bidirectional-translation-plugin:ovos_bidirectional_translation_plugin/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: translation-plugins.md, utterance-transformers.md, dialog-transformers.md
-->

!!! warning "Alpha channel only"
    Use the alpha channel for this feature. The stable release of the plugin, 0.1.2, translates
    what you say and then
    [discards the result](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/6),
    so a skill never gets the translation. Releases from 0.1.3a2 use it.
    [Release Channels](release-channels.md) tells you how to check your channel and how to
    change it.

!!! abstract "In a nutshell"
    Many OVOS skills only "speak" one language, usually English. This plugin acts like a live interpreter sitting between you and the assistant: it translates what you say into the language the skills understand, and then translates the assistant's reply back into your language before it is spoken aloud. So you can ask a question in Spanish, have an English-only skill answer it, and still hear the response in Spanish. See [Translation Plugins](translation-plugins.md) or the [Glossary](glossary.md) for related terms.

??? info "📐 Formal specification"
    This "interpreter in the middle" is built entirely from transformers, as
    defined by
    **[OVOS-TRANSFORM-1 — Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)**.
    The spec defines **six** ordered chains (audio / utterance / metadata /
    intent / dialog / tts) at fixed points in the utterance lifecycle:
    inbound translation runs as an **utterance-transformer** (before intent
    matching), outbound translation as a **dialog-transformer** (after a skill
    responds, before speech synthesis). For the full set see the
    **[spec index](architecture-specs.md)**.

The **Bidirectional Translation Plugin** (`ovos-bidirectional-translation-plugin`) lets OpenVoiceOS interact in **any language**, even if the installed skills are only available in a single primary language, like English.

It translates user utterances into the primary language of the system (`lang` in `mycroft.conf`) before intent matching. Then it translates the spoken responses back into the user's language.

---

## How it Works

The plugin consists of two main components:

1.  **Utterance Transformer**: Reads the language of the [session](session.md). If the system does not handle that language, it translates the utterance into the primary language. With `verify_lang`, it also detects the language of the text, and the detected language wins.
2.  **Dialog Transformer**: Gets the dialog of a skill and translates it into the language that the utterance transformer recorded.

### Interaction Flow

```mermaid
sequenceDiagram
    participant U as User (ES)
    participant STT
    participant UT as UtteranceXForm
    participant Core as ovos-core
    participant Skill as Time Skill (EN)
    participant DT as DialogXForm
    participant TTS

    U->>STT: "¿Qué hora es?"
    STT->>UT: text (Spanish)
    UT->>Core: "What time is it?"<br/>(translated to English)
    Core->>Skill: match TimeIntent
    Skill->>DT: "The time is 10:00 AM"
    DT->>TTS: "Son las 10:00 AM"<br/>(translated back to Spanish)
    TTS->>U: speaks Spanish response
```

*Diagram:* The sequence starts with the Spanish-speaking user and ends with TTS speaking the Spanish response, branching through translation to English for the skill match and back to Spanish for the reply.

1.  **User speaks** in Spanish: *"¿Qué hora es?"*
2.  **STT** transcribes to text (Spanish).
3.  **Utterance Transformer** finds Spanish, translates to English: *"What time is it?"*. It records Spanish as the reply language in the message context.
4.  **ovos-core** matches the `TimeIntent` in the English-only Time Skill.
5.  **Skill responds** in English: *"The time is 10:00 AM"*.
6.  **Dialog Transformer** reads the recorded language and translates the response: *"Son las 10:00 AM"*.
7.  **TTS** speaks the Spanish response. This step needs [a Spanish voice](#give-the-reply-a-spanish-voice).

!!! note "Text clients get replies in the primary language"
    `ovos-audio` translates only the speech of its own device. A client with its own session,
    for example a chat bot, gets its question translated, but it must translate the reply
    itself. See [Set up a text client](#set-up-a-text-client).

---

## Set it up

This plugin does not translate anything itself. A language **detection** plugin and a **translation** plugin do the work (see [Translation Plugins](translation-plugins.md)). The utterance transformer needs both, even when `verify_lang` is off. The dialog transformer needs only the translation plugin.

This section is for a voice device, which also needs [a speech detector](#hear-spanish-on-a-device-with-a-microphone) and [a voice in the user's language](#give-the-reply-a-spanish-voice).

Translation runs offline after the first start, which downloads about 1.8 GB of models: 1.2 GB for the detector and 0.6 GB for the translator. The speech detector also installs PyTorch, which is several GB on an x86 PC. The setup needs Python 3.11 or 3.12. On Linux it also needs a C++ compiler to build `fasttext` (`sudo apt install build-essential` on Debian and Raspberry Pi OS).

Run the command in the environment of OVOS. For an install by the [`ovos-installer`](ovos-installer.md), use `~/.venvs/ovos/bin/pip`.

```bash
pip install --pre -U ovos-bidirectional-translation-plugin ovos-translate-plugin-nllb ovos-lang-detector-fasttext-plugin "numpy<2"
```

The fastText plugin [fails with NumPy 2](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin/issues/33), so the command asks for NumPy 1. NumPy 1 has no prebuilt package for Python 3.13 or later.

Merge this into [`~/.config/mycroft/mycroft.conf`](config.md), then restart OVOS. If the file already has one of these keys, change that key and do not add it a second time. This configuration lets an English-only skill answer in Spanish:

```json
{
  "lang": "en-US",
  "secondary_langs": ["es-ES"],
  "intents": {
    "multilingual_matching": true
  },
  "language": {
    "detection_module": "ovos-lang-detector-fasttext-plugin",
    "translation_module": "ovos-translate-plugin-nllb"
  },
  "utterance_transformers": {
    "ovos-utterance-translation-plugin": {
      "verify_lang": true,
      "translate_secondary_langs": true
    }
  },
  "dialog_transformers": {
    "ovos-dialog-translation-plugin": {}
  }
}
```

Each key has a purpose:

- **`secondary_langs`**: the listener accepts a language from a speech detector only when it is in `lang` or `secondary_langs`. Add each language that people speak to the device. Text clients do not need this key.

- **`translate_secondary_langs`**: tells the plugin to translate those languages. Without it, a secondary language counts as already understood.

- **`verify_lang`**: the listener does not write the spoken language into the session. The plugin must detect it from the text.

- **`multilingual_matching`**: `ovos-core` matches the translated text [in the user's language first](https://github.com/OpenVoiceOS/ovos-core/issues/1151). This key makes it try the other enabled languages next, English included. Without it, this configuration does not match an English-only skill. The key also adds work to each command that does not match at once.

> The two transformers are keyed by their **entry-point names** — `ovos-utterance-translation-plugin` (an `opm.transformer.text` plugin, the class `UtteranceTranslator`) and `ovos-dialog-translation-plugin` (an `opm.transformer.dialog` plugin, the class `DialogTranslator`). Both ship from the single package `ovos-bidirectional-translation-plugin`.

### Hear Spanish on a device with a microphone

The Speech-to-Text (STT) plugin must transcribe Spanish as Spanish before anything can translate it. By default, it transcribes in the primary language, here English. An audio transformer that detects the language of the speech corrects this:

```bash
pip install --pre ovos-audio-transformer-plugin-speechbrain-langdetect "numpy<2"
```

Keep `"numpy<2"` in this command. Without it, pip can replace NumPy 1 and break the fastText plugin.

Add this section to the same `mycroft.conf`:

```json
{
  "audio_transformers": {
    "ovos-audio-transformer-plugin-speechbrain-langdetect": {}
  }
}
```

The detector selects between `lang` and `secondary_langs`, and it assigns speech in any other language to one of them. Its default model knows 45 languages. Your STT plugin must support each language that you configure.

Two other settings look right but do not help:

- The `lang` key in the config block of an STT plugin [has no effect](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/293) unless the plugin streams. The same key directly in the `stt` section stops the listener.

- The `stt_lang` key of a wake word [does not reach the STT plugin](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/292).

### Give the reply a Spanish voice

`ovos-audio` translates the text of the reply, but it [gives the Text-to-Speech (TTS) plugin the primary language](https://github.com/OpenVoiceOS/ovos-audio/issues/284). A plugin that selects a voice by language then reads the Spanish text with an English voice.

Set a fixed voice in the TTS plugin to prevent this. This example uses [phoonnx](tts-plugins-reference.md#ovos-tts-plugin-phoonnx), and its Spanish voice needs the `espeak` extra:

```bash
pip install --pre "phoonnx[espeak]" "numpy<2"
```

```json
{
  "tts": {
    "module": "ovos-tts-plugin-phoonnx",
    "ovos-tts-plugin-phoonnx": {
      "voice": "OpenVoiceOS/phoonnx_es-ES_dii_espeak"
    }
  }
}
```

This voice then speaks every reply, English ones included.

### Check that it works

Ask a question in Spanish. The log of `ovos-core` (see [Troubleshooting](troubleshooting.md)) shows the translation:

```text
Translated utterance: What time is it?
```

If the detection or translation plugin fails to load, the log shows `Failed to load utterance transformer plugin` at startup, and no utterance is translated.

### Where to install the plugins

In a split deployment such as ovos-docker, each half runs in its own service:

| Service | Transformer | Plugins to install there |
|---------|-------------|--------------------------|
| `ovos-core` | utterance | translation plugin and detection plugin |
| `ovos-audio` | dialog | translation plugin and the fixed voice |
| `ovos-dinkum-listener` | audio | speech detector |

The ovos-docker images use Python 3.13, so the fastText plugin and `"numpy<2"` do not install there. Use another detector and leave `"numpy<2"` out.

### Set up a text client

A client that sends the correct language needs less. It needs no `verify_lang`, no `secondary_langs` and no speech detector. The detection plugin must still be installed.

```json
{
  "intents": {
    "multilingual_matching": true
  },
  "language": {
    "detection_module": "ovos-lang-detector-fasttext-plugin",
    "translation_module": "ovos-translate-plugin-nllb"
  },
  "utterance_transformers": {
    "ovos-utterance-translation-plugin": {}
  }
}
```

Set the language in the session of each message. The plugin does not read `data.lang`:

```json
{
  "type": "recognizer_loop:utterance",
  "data": {"utterances": ["Wie spät ist es?"]},
  "context": {"session": {"session_id": "user-1", "lang": "de-DE"}}
}
```

The reply has the primary language. Translate it in the client, for example with [a translation plugin](translation-plugins.md#standalone-usage).

### Other detection and translation plugins

- **Voter detector**: `ovos-lang-detector-plugin-voter` runs on Python 3.13 and later. It is a poor match for `verify_lang`, because it [often names the wrong language for a short sentence](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin/issues/30). The voter loads cld2, langdetect and fastlang and raises at startup if any of them is missing, so install it as `ovos-lang-detector-classics-plugin pycld2 langdetect fastlang`.

- **Remote**: `ovos-translate-plugin-server` for translation and `ovos-lang-detector-plugin-server` for detection. Both come from `ovos-translate-server-plugin` and use an [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server).

!!! danger "The default plugins send text to public servers"
    Without a `language` section in your `mycroft.conf`, OVOS selects the two remote plugins,
    and they use public servers. With `verify_lang`, the text of every utterance goes to such a
    server. Select offline plugins, or set `host` to your own server for
    [both plugins](translation-plugins.md#configuring-ovos-translate-plugin-server).

### Option Reference

These keys go in the `ovos-utterance-translation-plugin` config block. Defaults are what the plugin uses when the key is absent.

| Key | Default | Effect |
|-----|---------|--------|
| `bidirectional` | `true` | When an utterance is translated in, also translate the spoken response back to the user's language. If `false`, OVOS understands the user but answers in its primary language. |
| `verify_lang` | `false` | Run the detector on every utterance and trust the detected language over the `Session` language. A voice device needs it. It also helps with chat clients that send an unreliable language tag. A wrong detection gives a wrong translation and a reply in the wrong language. |
| `ignore_invalid_langs` | `false` | Only meaningful with `verify_lang`. Ignore a detected language that the system does not handle. This guards against false detections on short text, but it also stops the translation of each language that only the detector finds. Leave it `false` to translate speech. |
| `translate_secondary_langs` | `false` | If `true`, the system handles only the primary `lang`, and the plugin translates the `secondary_langs` too. If `false`, secondary languages are treated as already understood and pass through untranslated. |

The languages that the system handles are `lang` and `secondary_langs` in `mycroft.conf`, or only `lang` with `translate_secondary_langs`. The plugin translates an utterance when its language is not close to one of them. Most regional variants are close: `pt-BR` passes untranslated when the system handles `pt-PT`. `zh-TW` and `zh-CN` are not close. This comparison starts in release 0.1.4a1.

---

## Forcing the Output Language (Bus API)

The `DialogTranslator` listens on the [messagebus](bus-service.md). A skill can use it to set the language of the spoken replies of the device, independent of what the user spoke:

| Message | `data` | Effect |
|---------|--------|--------|
| `ovos.language.output.force` | `{"lang": "<bcp47>"}` | Translate the dialog of skills into `<lang>` until reset. `lang` is required. |
| `ovos.language.output.reset` | — | Clear the forced output language. |

Both messages apply to the session in their context. `ovos-audio` speaks only for the session `default`, the device itself, so a forced language on another session has no effect there. A restart of `ovos-audio` also clears it.

---

## Known limits

- **Stable release:** version 0.1.2 of the plugin [discards the translated utterance](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/6). Only the reply half works.

- **Short commands:** `verify_lang` [trusts the text detector more than the speech detector](https://github.com/OpenVoiceOS/ovos-bidirectional-translation-plugin/issues/30). The fastText detector often names the wrong language for one or two words, in English too. "Stop.", "no" and "cancel" are examples. OVOS can then miss the command and answer in another language.

- **Languages:** the NLLB plugin [refuses the tags of ten languages](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb/issues/24) from the fastText detector, Arabic and Swahili among them. A client that sends `ar` in the session does not have this problem.

- **Speech that stays untranslated:** `ovos-audio` transforms only speech that names its skill. Speech that does not answer a translated question, such as an alert, stays in the primary language. It skips the skills in `dialog_transformers.blacklisted_skills`, which holds the joke skill `skill-ovos-icanhazdadjokes.openvoiceos` by default.

- **Audio for remote clients:** a reply that `ovos-audio` renders as audio for a remote client [skips the dialog transformers](https://github.com/OpenVoiceOS/ovos-audio/issues/272).

- **First utterance only:** when STT gives several candidate utterances, the plugin translates only the first. The others pass through untranslated.

- **Latency:** each turn can need two translations, one for the utterance and one for the reply.

- **Early software:** the README of the plugin marks it as alpha.

---
**Read next:** [Contributing Translations](ovos-localize-tutorial.md)
**Related:** [Translation Plugins](translation-plugins.md) · [Customizing Language Resources](lang-customization.md) · [Dialog Transformers](dialog-transformers.md)
