# Language Support in OpenVoiceOS

<!-- agent-hint
covers: language support, the steps to add a language, autoconfigure, translation and intent open data
source: OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-config:ovos_config/utils.py, OpenVoiceOS/ovos-config:ovos_config/recommends/, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-workshop:ovos_workshop/resource_files.py, OpenVoiceOS/ovos-localize:FAQ.md, OpenVoiceOS/ovos-number-parser:docs/adding-a-language.md, OpenVoiceOS/ovos-date-parser:docs/adding-a-language.md, TigreGotico/numtag:docs/adding-a-language.md, TigreGotico/chronologia:docs/spoken.md, OpenVoiceOS/ovos-stt-plugin-onnx-asr:README.md, OpenVoiceOS/ovos-opendata-server:app/security.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: lang-support-tables.md
-->

!!! abstract "In a nutshell"
    Making OVOS truly work in a given language takes more than translating menu text. It
    needs translated skill phrases, a speech-to-text engine that understands that language,
    and a text-to-speech voice that can speak it. The sections below cover the state of
    language support, how to get a working setup quickly with the `ovos-config autoconfigure`
    command, and how you can help improve your language by translating phrases or testing
    real speech. For a quick setup, jump to
    [Auto-Configuration](#auto-configuration). See also
    [Customizing Language Resources](lang-customization.md) and the [Glossary](glossary.md).

OpenVoiceOS (OVOS) aims to support multiple languages across its components, including intent
recognition, speech-to-text ([STT](stt-plugins.md)), text-to-speech ([TTS](tts-plugins.md)),
and skill dialogs. However, full language support requires more than translation of interface
text.

**Want a quick setup?** Jump to [Auto-Configuration](#auto-configuration).
`ovos-config autoconfigure -l <lang> ...` sets up recommended STT/TTS plugins in one command.
**Want to make your language work better?** See [How to Improve Language Support](#how-to-improve-language-support).

Related pages:

- [Language Selection](lang-selection.md): how OVOS picks a language per utterance.
- [Customizing Language Resources](lang-customization.md): override or translate skill text.
- [Bidirectional Translation](bidirectional-translation.md): use a single-language skill in other languages.

!!! note "How language selection works"
    Setting the global `lang` key in [`mycroft.conf`](config.md) is sufficient on its own to
    switch the assistant's language: STT, TTS, and every other language-aware plugin use
    the global `lang`. A per-plugin `lang` setting exists only to *override*
    that default for one plugin (e.g. running a second voice in another language).
    A plugin section that names a `model` (STT) or a `voice` (TTS) keeps that name when `lang`
    changes. `ovos-config autoconfigure` (below) picks the *recommended* plugins/voices for a
    language (offline/online, gender), and it can write these names. To change the language
    after that, run it again for the other language, or remove these keys. It is not required to
    switch languages when no model or voice is named.

    This describes a single-box install. In a multi-satellite deployment each satellite's
    *own* `lang` / STT config decides the language of what it hears, independent of the
    shared server — see [Satellites: Per-satellite language](satellites.md#per-satellite-language).

Language codes are case-insensitive: OVOS normalizes them internally (e.g. `en-us`, `EN-US`,
and `en_US` all become `en-US`), so it doesn't matter which case you type them in on the
command line or in `mycroft.conf`. This manual writes codes in lower-case (`en-us`) by
convention.

---

The OVOS installer lets users select a preferred language, but **selecting a language does not guarantee full support across all subsystems**. True multilingual support requires dedicated:

- Translations (intents, dialogs, settings, etc.)


- STT ([Speech-to-Text](stt-plugins.md)) plugins trained on the target language


- TTS ([Text-to-Speech](tts-plugins.md)) plugins capable of generating speech in the selected language


- Language-specific intent adaptation and fallback logic

Without these, many core features, such as voice commands, speech output, and skill
interactions, may not work as expected.

---

## Adding a New Language

Adding a new language to OVOS has four steps, in several repositories. Work through them in
this order:

!!! tip "Step 1 needs no Python — the rest do"
    Step 1 is translation: text files, through a web UI, no code and no git. Steps 2 to 4 are
    developer work, and they are written for a developer.

    You do not have to do all four. Translating the files in step 1 and opening an issue that
    links your work is a complete contribution on its own. A developer can pick up the parser
    and plugin steps from there.

1. **Translate dialog and intent files.** Use [OVOS Localize](https://openvoiceos.github.io/ovos-localize/)
   to add and translate the skill-side `.dialog`/`.intent`/`.voc` files for the language. See
   [Contributing Translations](ovos-localize-tutorial.md) for the step-by-step guide.
   **Deliverable:** a translated set of skill resource files, submitted through OVOS Localize.

2. **Add number and date parsing.** Reading a language and speaking it are separate jobs.
   Each parser has a guide for both jobs on its `dev` branch:
   [ovos-number-parser](https://github.com/OpenVoiceOS/ovos-number-parser/blob/dev/docs/adding-a-language.md) and
   [ovos-date-parser](https://github.com/OpenVoiceOS/ovos-date-parser/blob/dev/docs/adding-a-language.md).
   See also [Number Parser](number-parser.md) and [Date Parser](date-parser.md).

    - **Reading** turns words into values. Add the language to the library that reads it:
      [numtag](https://github.com/TigreGotico/numtag/blob/dev/docs/adding-a-language.md) for numbers and
      [chronologia](https://github.com/TigreGotico/chronologia/blob/dev/docs/adding-a-language.md) for dates.
      When that library has a release with the language, add the language code to `NUMTAG_LANGS` in
      `ovos-number-parser` or to `CHRONOLOGIA_LOCALES` in `ovos-date-parser`.
    - **Speaking** turns values into words. Add the writer to the same libraries first.
      `numtag.spell` speaks numbers from the
      [writer block](https://github.com/TigreGotico/numtag/blob/dev/docs/adding-a-language.md#the-writer-block)
      of a lexicon. [`chronologia.spoken`](https://github.com/TigreGotico/chronologia/blob/dev/docs/spoken.md)
      writes dates, times, years and lengths of time. Then add the language code to
      `NUMTAG_WRITERS` in `ovos-number-parser`, or the language and region tag to the `DELEGATED`
      sets in `ovos-date-parser`. A language can also have a writer module in the parser
      repository, for example `numbers_nl.py` or `dates_he.py`. A module file is not always
      required. On `dev`, Portuguese has neither file, and both parsers speak it.

    **Deliverable:** a pull request against `numtag` or `chronologia`, then one that adds the
    language to the parser.

3. **Add STT/TTS coverage.** Configure a working STT and TTS plugin for the language (see
   [STT Plugins](stt-plugins.md) and [TTS Plugins](tts-plugins.md)), then open a pull request
   against [ovos-config](https://github.com/OpenVoiceOS/ovos-config). Add these files under
   `ovos_config/recommends/`, so that `autoconfigure` can use them:

    - `base/<lang>.conf`: units, date format and wake words.
    - `offline_stt/<lang>.conf`: STT.
    - `offline_female/<lang>.conf` or `offline_male/<lang>.conf`: TTS.

    Name each file with the language and region tag, for example `pt-PT.conf`. For a minority
    language, use the ISO 639-3 code, for example `arg.conf`. **Deliverable:** the
    `recommends/*/<lang>.conf` files in `ovos-config`.

4. **Validate with real usage.** Once STT/TTS plugins exist for the language, get it benchmarked
   and human-rated on the [Plugin Arena](plugin-arena.md), and test real speech end-to-end.
   The arena is a work in progress. Its
   [README](https://github.com/OpenVoiceOS/ovos-plugin-arena#readme) says that the ratings
   and votes are placeholder data, so do not use them to judge a language.
   **Deliverable:** the language's plugins entered into the arena's STT/TTS/wake word leagues.

We welcome and encourage community participation to improve language support. Every contribution helps make OVOS more accessible to speakers around the world.

---

## Technical Language Handling

OVOS handles languages dynamically throughout the interaction cycle. To look closer at how the system picks which language to use for an utterance, see **[Language Selection and Disambiguation](lang-selection.md)**.

### STT and TTS Requirements

For a language to function correctly in a voice assistant environment, it must have **dedicated STT and TTS plugins** that support the language reliably.

### STT (Speech-to-Text)

- STT plugins must be able to recognize speech in the target language with high accuracy.


- Some plugins are multilingual (e.g., Whisper, MMS), but accuracy varies across languages.


- For production use, **language-specific tuning or models are recommended**.

### TTS (Text-to-Speech)

- The TTS engine must generate clear, natural-sounding speech in the selected language.


- Not all TTS plugins support all languages.


- Quality varies significantly by model and backend.

---

## Translation Coverage

OVOS uses [**OVOS Localize**](https://openvoiceos.github.io/ovos-localize/), a GitHub-native,
in-browser translation tool built for OVOS, to manage translation files across its
repositories. It replaces the retired third-party *GitLocalize* service. This includes:

- [Skill](skill-design-guidelines.md) dialog files


- Intent files (used by [Padatious](padatious-pipeline.md)/[Adapt](adapt-pipeline.md))


- Configuration metadata

### Translation Progress

OVOS Localize scans skill data and exports a language × skill coverage matrix to
[`data/coverage.json`](https://openvoiceos.github.io/ovos-localize/data/coverage.json),
refreshed alongside the translation app. It is the source of translation progress.

> Warning: the [lang-support-tracker](https://github.com/OpenVoiceOS/lang-support-tracker)
> is a **frozen GitLocalize-era snapshot** (superseded by OVOS Localize). Its percentages
> are not updated. Do not use them.

> Note: if your language is missing from [OVOS Localize](https://openvoiceos.github.io/ovos-localize/), click **Can't find your language? Request it** in the language selection window and submit the GitHub issue that opens. Automation makes a pull request on [ovos-localize](https://github.com/OpenVoiceOS/ovos-localize), and the language appears after a maintainer merges it.

See **[Contribute Translations with OVOS Localize](ovos-localize-tutorial.md)** for the step-by-step translator guide.

### Open-data ML datasets

OVOS Localize also auto-generates **machine-learning-ready JSONL datasets** from the scanned
skill data (hosted statically, refreshed daily), under `data/datasets/`:

- **Intent classification** (`classification/{lang}.jsonl`): `.intent`/`.voc` phrases mapped
  to their skill domain and intent name, for training NLU / small language models.
- **Parallel corpora** (`translation/{lang_pair}.jsonl`): English keys paired with their
  translations from `.dialog`/`.intent` files, for machine translation.

These load directly via HuggingFace `datasets.load_dataset(...)`.

---

## Known Limitations

- Selecting a language during installation only automatically configures a compatible STT/TTS plugin for **some languages**. Manual action might be required for full support


- Many skills contain only partial translations or outdated strings.

!!! warning "Alpha channel only"
    The bundled recommendations of the alpha `ovos-config` are a living registry, not a fixed
    list. They track the best known model per language, drawn from the
    [OpenVoiceOS STT ONNX](https://huggingface.co/collections/OpenVoiceOS/stt-asr-onnx)
    and TTS Hugging Face collections. When a better model exists for a language, the bundled
    recommendation points to it. Low-resource languages start with the best model available
    (often a general-purpose Whisper or wav2vec2 finetune) and move to a dedicated model when
    one is available.


- Skills may be partially translated, with only a subset of intents available for your language


- Skills may have translated intents but missing dialog translations. The assistant typically speaks the dialog filename if it is not translated

- A locale directory should ship the same file set as `en-US`: `.blacklist` files, error-path
  dialogs, `.rx` files, and `skill.json` included, not only the `.intent`/`.dialog` files that
  carry the visible conversation. A locale missing one of these still loads. A skill with an
  error dialog in `en-US` only does not speak English in another language: it speaks the dialog
  name, on a failure path that a translator never saw


- STT/TTS plugin coverage is uneven per language variant. Some regional variants have no file of their own and use the model of a related variant. Some languages have no recommendation (see [Language Support Tables](lang-support-tables.md)). A language can be "installed" without actually being able to hear or speak yet.

---

## Auto-Configuration

The fastest way to get a working setup for your language is `ovos-config autoconfigure`. It writes recommended STT and TTS plugin settings into your user config:

```bash
ovos-config autoconfigure -l en-us --offline --female
ovos-config autoconfigure -l pt-pt --offline --female
ovos-config autoconfigure -l de-de --offline --male
ovos-config autoconfigure -l fr-fr --hybrid --female
ovos-config autoconfigure -l es-es --online --male
```

`autoconfigure` replaces the `stt` and `tts` sections of your user configuration. If you changed
these sections by hand, back up `~/.config/mycroft/mycroft.conf` first. See
[CLI Tools](cli-tools.md) for the command.

!!! note
    These commands show the three *modes* (`--offline`, `--online`, `--hybrid`), not a
    recommendation for each language. Check the [Language Support Tables](lang-support-tables.md)
    for the recommendations of a language before you pick a mode.

The recommendations are data-driven: they come from per-language `*.conf` files bundled in `ovos-config` (`recommends/`), so the exact models depend on your installed version. See [`ovos-config`](config.md) for full options.

The recommended plugins depend on the [release channel](release-channels.md). The stable and
testing channels recommend plugins such as citrinet, fasterwhisper and piper. The testing
channel is the installer default. See
[Language Support Tables](lang-support-tables.md#supported-languages) for each channel.

!!! warning "Alpha channel only"
    The offline STT recommendation is [`ovos-stt-plugin-onnx-asr`](stt-plugins-reference.md#ovos-stt-plugin-onnx-asr)
    for every covered language. `en-US`, `de-DE`, `fr-FR`, `it-IT`, `nl-NL` and `pt-PT` use the
    multilingual `nemo-parakeet-tdt-0.6b-v3` model. Every other covered language except `ga-IE`
    uses a model for that language from OpenVoiceOS on Hugging Face (see the
    [OpenVoiceOS STT ONNX](https://huggingface.co/collections/OpenVoiceOS/stt-asr-onnx) collection).
    The `ga-IE` recommendation names a model for Ga, a language of Ghana. That model does not
    recognize Irish. For Irish, configure a different STT model by hand.
    For many languages the recommendation sets `quantization: "int8"`, which loads quantized
    weights for faster CPU inference with less memory.

    The offline TTS recommendation is
    [`ovos-tts-plugin-phoonnx`](tts-plugins-reference.md#ovos-tts-plugin-phoonnx) with one pinned
    voice for each gender that the language has.

    `--gpu` adds the GPU tier from `recommends/gpu/<lang>.conf`. It keeps
    `ovos-stt-plugin-onnx-asr`, usually with the `quantization` setting of the offline
    recommendation, and sets `use_cuda: true`. For some languages it also selects a
    different model, for example the larger `nemo-canary-1b-v2` for `en-US`. Other languages keep
    the model of the offline recommendation. The GPU tier changes STT only, not TTS. `--gpu` needs
    a CUDA-capable GPU and implies `--offline`.

### Flags

| Flag | Meaning |
|------|---------|
| `-l`, `--lang` | **Required.** Language code (e.g. `en-us`). Standardized internally (e.g. `en-US`). |
| `--offline` / `-off` | Offline STT + TTS. |
| `--online` / `-on` | Online (public-server) STT + TTS. |
| `--hybrid` / `-hy` | Offline TTS with online STT. |
| *(none of the three)* | **Defaults to hybrid.** |
| `--male` / `-m`, `--female` / `-f` | Pick a voice. Pass one, not both. If you pass **neither**, no voice recommendation is applied, and the `tts` section of your user configuration is still reset. |

The `--online` and `--hybrid` modes have an STT recommendation for few languages: the ones with
a file in `ovos_config/recommends/online_stt/`, and their related variants. For another
language, `autoconfigure` prints an error for STT.

!!! warning "Alpha channel only"
    The alpha `ovos-config` has an offline STT recommendation for more languages than the online
    modes have. When `--online` or `--hybrid` prints an STT error for a language, use `--offline`
    in place of that flag. See [Language Support Tables](lang-support-tables.md#alpha-channel)
    for the languages.

`autoconfigure` also lists the installed STT/TTS plugins and warns about any recommended plugin you still need to `pip install`.

!!! warning "Alpha channel only"
    For the offline recommendations of the alpha `ovos-config`, install these packages:

    ```bash
    pip install -U --pre "ovos-stt-plugin-onnx-asr[cpu]" "phoonnx[espeak]"
    ```

    The `ovos-tts-plugin-phoonnx` plugin is part of the `phoonnx` package. No package has the
    plugin name. The `espeak` extra adds the eSpeak phonemizer, which the recommended voices of
    many languages need, for example `en-US`, `de-DE` and `pt-PT`. A voice with another
    phonemizer can need another extra. For example, the `ja-JP` voices need `ja`. See
    [Installation](https://github.com/TigreGotico/phoonnx/blob/dev/docs/installation.md) in the
    phoonnx documentation.

    `--gpu` needs `onnxruntime-gpu`. `phoonnx` installs the CPU `onnxruntime`, and the two
    packages do not work side by side. Follow the
    [GPU section](https://github.com/OpenVoiceOS/ovos-stt-plugin-onnx-asr/blob/dev/docs/configuration.md#gpu)
    of the STT plugin documentation, which removes `onnxruntime` first.

Two more flags tune the result for your hardware. The stable channel (`ovos-config` 1.2.2) has
neither flag. The testing channel (`ovos-config` 2.1.1) has no `termux` preset.

- `--platform` / `-p` picks a hardware preset, one of `rpi3`, `rpi4`, `rpi5`, `linux`, `mac`,
  or `termux`, and optimizes the configuration for it.
- `--gpu` / `-g` selects GPU-accelerated plugins. It implies `--offline`, so it cannot be
  combined with `--online` or `--hybrid`, and it is rejected on the Raspberry Pi platforms.

### Supported Languages

**The full per-language STT/TTS/parser coverage tables live on their own page: see
[Language Support Tables](lang-support-tables.md).** It has the bundled-recommendation
tables for each release channel and the per-language status matrix (STT, TTS, number parser,
date parser, side by side for the original, longest-supported languages).

When a language tag has no file of its own, `autoconfigure` uses the file of a related
variant. For example, `en-GB` uses the `en-US` offline STT file, `pt-BR` uses the `pt-PT`
file, and the `ca-ba`, `ca-nw` and `ca-va` variants use the `ca-ES` file. A language with no
close file gets no recommendation: that is a gap to fill. See
[Language Support Tables](lang-support-tables.md) for the files.

---

## How to Improve Language Support

### 1. **Contribute Translations**

Use [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) to translate dialog and intent files right in your browser:

- [OVOS Localize translation app](https://openvoiceos.github.io/ovos-localize/)


- [Translator Tutorial](ovos-localize-tutorial.md)

Live per-language translation stats are available from OVOS Localize:

- [`data/coverage.json`](https://openvoiceos.github.io/ovos-localize/data/coverage.json): language × skill coverage matrix with display names

---

### 2. **Test in Real-World Usage**

Translation coverage alone does not ensure accuracy. Native speakers are encouraged to test OVOS with real speech input and report issues with:

- Intent matching failures


- Mispronunciations or robotic speech


- Incorrect or unnatural translations

You can help by **enabling open data collection** in your OVOS instance by pointing `intent_urls` at a reporting server:

!!! danger "The intent upload is not anonymized"
    `ovos-core` sends the text of each matched utterance to each URL in the top-level
    `open_data.intent_urls` list.

```jsonc
"open_data": {
  "intent_urls": [
    "https://your-opendata-server.example.com/intents"
  ]
}

```

Set the `open_data` key at the top level of [`mycroft.conf`](config.md). No server is set by
default. Each upload contains the utterance text, the intent, the language and the match data.
See [Privacy & Security](privacy-security.md).

In the stable and testing releases of `ovos-config`, `ovos-config telemetry --enable` writes a
retired server address. With these releases, set the URL by hand.

!!! warning "Alpha channel only"
    With the alpha `ovos-config`, `ovos-config telemetry --enable` adds the community server
    `https://metrics.openvoiceos.pt/intents`. The alpha `ovos-core` also sends the session
    pipeline and the core version in each upload.

> Note: you can self-host the reporting server: [ovos-opendata-server on GitHub](https://github.com/OpenVoiceOS/ovos-opendata-server).
> Leave `API_KEY` unset on a server that receives intent uploads. `ovos-core` sends no API key,
> so a server with a key rejects each upload.

---

## Benchmark Projects (Open Data)

Explore public tools that show the state of each language:

| Project                                                         | Description |
|-----------------------------------------------------------------|-------------|
| [OVOS Localize](https://openvoiceos.github.io/ovos-localize/)   | Browse intent translation coverage per language and skill |


---

## Tips for Contributors

- Translators: Use [OVOS Localize](https://openvoiceos.github.io/ovos-localize/)'s side-by-side editor, which shows the skill code behind each phrase, to keep intent logic intact.


- Developers: Review the uploaded intent matches on the [open data dashboard](https://metrics.openvoiceos.pt) to improve skill performance. `ovos-core` does not upload an utterance that no intent matched.


- Curious users: Explore the translation coverage in [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) to see how much of OVOS is translated into your language.

## Further reading

- [Cloning Voices for Endangered Languages: Asturian & Aragonese](https://blog.openvoiceos.org/posts/2025-12-09-ast): OVOS blog
- [Reflections on Our Collaboration: an Open Arabic Voice](https://blog.openvoiceos.org/posts/2025-10-01-arabic_tts_collaboration): OVOS blog
- [Introducing the First Phonemizer for Barranquenho](https://blog.openvoiceos.org/posts/2025-12-14-barranquenho): OVOS blog

---
**Read next:** [Language Support Tables](lang-support-tables.md) · [Language Selection (internals)](lang-selection.md)
**Related:** [Customizing Language Resources](lang-customization.md) · [Translation Plugins](translation-plugins.md) · [Contributing Translations](ovos-localize-tutorial.md) · [Transformers Overview](transformer-plugins.md)
