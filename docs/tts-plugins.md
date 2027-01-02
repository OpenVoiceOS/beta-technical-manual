# TTS Plugins

<!-- agent-hint
covers: the TTS plugin catalog, voice selection, the audio format contract of get_tts, and the TTS engine families
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-tts-server-plugin:ovos_tts_plugin_server/__init__.py, TigreGotico/phoonnx:phoonnx/opm.py, TigreGotico/phoonnx:pyproject.toml, TigreGotico/phoonnx:docs/choose_voice.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-plugins-reference.md
-->

!!! abstract "In a nutshell"
    TTS stands for *Text-to-Speech*: this is the part that gives your assistant its voice, turning written replies into spoken audio you can hear. It is the opposite of dictation. Instead of listening to you, it talks back. Different TTS plugins offer different voices and qualities, and some run on your own device while others use a cloud service. See the [Glossary](glossary.md) for related terms.

Writing a plugin instead of choosing one? See [Writing a TTS Plugin](tts-plugin-development.md).

??? info "Formal specification"
    TTS sits inside the audio output service, specified by **[OVOS-AUDIO-1: Audio Output Service](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md)**: an `ovos.utterance.speak` response runs through the dialog-transformer chain → TTS → tts-transformer chain → playback queue. See the [spec index](architecture-specs.md).

TTS plugins are responsible for converting text into audio for playback.

```mermaid
flowchart TD
    A[sentence] --> B["get_tts(sentence,<br/>wav_file)"]
    B --> C["audio file (audio_ext)"]
    C --> D["cache, keyed by<br/>sentence hash"]
    D --> E["play_wav/ogg/mp3_cmdline"]
    B --> F[phonemes]
    F --> G["viseme()"]
    G --> H[mouth animation]
```

*Diagram:* The flow starts at the input sentence and ends at either playback or mouth animation, and get_tts() branches the output into an audio file for the playback commands and a phoneme list for the viseme mouth animation.

!!! note "Audio format contract"
    A TTS plugin is the **producer** end of the audio path, so it picks the format rather than
    receiving one. `get_tts()` writes a complete, self-describing audio file to the path it is
    handed and returns that path. The container format must match the plugin's `audio_ext`
    (default `"wav"`, set via the `TTS.__init__` argument), because `audio_ext` is what names
    the cache file and what playback dispatches on. The base class is `TTS` in
    [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

    Sample rate, bit depth and channel count
    are the plugin's own choice and travel inside the file's header.
    [`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) ([Audio Service](audio-service.md))
    does not change the audio on its own. A [TTS transformer](tts-transformers.md) that you
    configure can change the file after `get_tts()` and before playback. With no TTS
    transformer, the player gets the file that the engine wrote.

    The one constraint is that the deployment must have a
    player for the extension: playback shells out to the command configured as
    `play_wav_cmdline`, `play_ogg_cmdline` or `play_mp3_cmdline` (falling back to a detected
    system player), so `wav`, `ogg` and `mp3` are the extensions a stock deployment can play.
    Plain 16-bit mono WAV is the safe default.

    `get_tts()` returns the tuple `(audio_path, phonemes)`. `phonemes` is optional. Return
    `None` when the engine exposes none. When present it is a space-separated string of
    `phoneme:duration` pairs, which the base class's `viseme()` converts into a list of
    `(viseme_code, duration_seconds)` tuples for mouth animation.

    A pair with no `:duration` is given `0.2` s. Both the audio and the phonemes are cached
    together, keyed by sentence hash.

!!! tip "Recommended: phoonnx"
    For fully offline, on-device synthesis, `ovos-tts-plugin-phoonnx` is the recommended
    starting point. It is OVOS's own ONNX-based multilingual neural TTS engine. Install it with
    `pip install -U --pre "phoonnx[espeak]"`. The `espeak` extra is necessary for eSpeak voices.
    The offline English voices that `ovos-config autoconfigure` selects are eSpeak voices. The plugin
    downloads a voice model the first time it uses the voice, so there is no separate download
    step. Cloud plugins like `ovos-tts-plugin-polly`,
    `ovos-tts-plugin-azure`, `ovos-tts-plugin-edge-tts` or `ovos-tts-plugin-google-tx` are a
    fair choice when you need a specific commercial voice or don't want to spend local compute
    on synthesis.

    **Footprint:** the download size depends on the voice. In the
    [phoonnx voice guide](https://github.com/TigreGotico/phoonnx/blob/dev/docs/choose_voice.md#3-check-the-download-size),
    the example Piper voice is 64 MB. The OmniVoice example is about 3 GB, and the Orpheus
    example is about 13 GB. On a small device, check the size before you select a voice.

    **Licensing:** the phoonnx code is **Apache-2.0**. The `espeak` extra installs
    `scriptconv-copyleft` and `espyak`, which contain GPL-3.0 code. Individual voices carry their
    own model-card terms. For a commercial or redistributed product, check the model card of
    every voice you ship, not just the code license. See [Licensing](license.md).

!!! warning "Alpha channel only"
    The phoonnx voice selection that this page describes is in the phoonnx prereleases, not in
    the stable release `1.3.3`. Keep the `--pre` flag in the install command. If
    `pip show phoonnx` reports `1.3.3`, add `-U` to the command.

    The `ovos-config` prereleases select phoonnx voices for offline use in
    `ovos-config autoconfigure`. The stable releases `1.2.2` and `2.1.1` of `ovos-config` select
    the archived `ovos-tts-plugin-piper` for offline English.

## Change your voice

The default configuration sets `tts.module` to `ovos-tts-plugin-server`. With no `host` setting,
this plugin sends the text to
[public community servers](tts-plugins-reference.md#ovos-tts-server-plugin). To keep the text on
your device, select an offline plugin such as `ovos-tts-plugin-phoonnx`.

1. To list the phoonnx voices for your language, run `phoonnx-voices update-cache` once. Then run
    `phoonnx-voices list-voices --lang <lang>`.
    [voices_demo](https://github.com/OpenVoiceOS/voices_demo) has audio samples of some
    Portuguese Piper voices. For other plugins, see the plugin's entry in the
    [TTS Plugins Reference](tts-plugins-reference.md).
2. Open `~/.config/mycroft/mycroft.conf` (create it if it doesn't exist) and set the `tts`
    section's `module` to the plugin you want, plus any plugin-specific settings (voice name,
    speaker id, etc.):
    ```json
    {
     "tts": {
       "module": "ovos-tts-plugin-phoonnx"
     }
    }
    ```
    Leaving out a `"voice"` key like this is a valid, minimal config. The stable release of
    `phoonnx` then loads the first voice-index entry for the language when the plugin starts.
    A prerelease (`pip install -U --pre phoonnx`) uses the `lang2voice` entry for the language, then the `PHOONNX_DEFAULT_VOICE_<LANG>`
    environment variable, then the bundled `default_voices.json` entry for the language, then the first voice-index entry for the language. It downloads
    that voice on the first synthesis. If no voice matches the language, both raise
    `ValueError`. See the
    [ovos-tts-plugin-phoonnx](tts-plugins-reference.md#ovos-tts-plugin-phoonnx) entry for how to pin a
    specific voice.

    Installing a plugin's package (like `pip install -U --pre "phoonnx[espeak]"`) only makes it available to
    OVOS if it lands in the same Python environment OVOS itself runs in. Activate that venv
    or container first, the same way [Your First Skill](first-skill.md) does before installing
    a skill.

3. Save the file. It's JSONC (comments allowed). `ovos-audio` sees the change and loads the
    new voice, with no restart. On the stable and testing channels, a change of `module` alone, when
    neither plugin has a settings block, needs a restart. See
    [Make It Yours](personalize.md#change-your-voice).

**Fallback voice.** Set `tts.fallback_module` to a second TTS plugin. If the main plugin raises
an error during synthesis, `ovos-audio` speaks the sentence with the fallback plugin. The default
is empty, which means no fallback. `ovos-audio` loads the fallback plugin at startup. With
`"preload_fallback": false` in the `tts` section, it loads the fallback at the first failure.
On the stable and testing channels, `ovos-audio` does not use a preloaded fallback when neither
plugin has a settings block. On those channels, give the fallback plugin a settings block, for
example with a `voice` value.

!!! tip
    To get a recommended configuration for your language, run
    `ovos-config autoconfigure -l <lang> --offline --female`. Use `--male` for a male voice and
    `--online` for online services. These are public community servers for most languages. For
    some voices, such as the female voices for `pt-PT` and `es-MX`, the speech comes from a
    Microsoft or Google service. Without `--male` or `--female`, the command does not set a voice. The command also
    sets the speech-to-text plugin. It replaces the `tts` and `stt` sections of your user
    configuration. It does not install plugins, so install each plugin that it reports as missing. See [Language Support](lang-support.md#auto-configuration).

## Train your own voice

The [ngi0-notebooks](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/README.md) repository holds Jupyter notebooks that train a TTS voice for a language, for
free on Kaggle or Colab. The voice is an `.onnx` file for `ovos-tts-plugin-phoonnx`, the plugin of the `phoonnx`
package. [`tts_dataset_gen`](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/notebooks/tts_dataset_gen.ipynb) or [`asr2tts`](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/notebooks/asr2tts.ipynb) makes the dataset, and [`train_vits`](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/notebooks/train_vits.ipynb) trains the voice.
[Train a TTS voice](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/docs/pipeline.md) explains each step.

## TTS Plugins Reference

Code license is the SPDX license of the plugin's own repository. Where the plugin wraps a
separately-licensed model or a paid cloud service, that is called out under "model".

| Plugin | Description | License | Maturity |
|--------|-------------|---------|----------|
| [ovos-tts-server](tts-plugins-reference.md#ovos-tts-server) | Turn any OVOS TTS plugin into a micro service! | Apache-2.0 | Stable |
| [ovos-tts-plugin-polly](tts-plugins-reference.md#ovos-tts-plugin-polly) | Amazon Polly cloud text-to-speech. | Apache-2.0 (cloud service, separate Amazon terms) | Mature |
| [ovos-tts-plugin-google-tx](tts-plugins-reference.md#ovos-tts-plugin-google-tx) | OVOS TTS plugin for [gTTS](https://github.com/pndurette/gTTS) | Apache-2.0 (cloud service, unofficial Google endpoint, separate Google terms) | Mature |
| [ovos-tts-plugin-edge-tts](tts-plugins-reference.md#ovos-tts-plugin-edge-tts) | TTS plugin for [OVOS](https://openvoiceos.org) based on [Edge-TTS](https://github.com/rany2/edge-tts) | Apache-2.0 | Stable |
| [ovos-tts-plugin-matxa-multispeaker-cat](tts-plugins-reference.md#ovos-tts-plugin-matxa-multispeaker-cat) | [Matxa-TTS](https://huggingface.co/projecte-aina/matxa-tts-cat-multiaccent), the multispeaker, multidialectal neural TTS model. It works together with the vocoder model [alVoCat](https://huggingface.co/projecte-aina/alvocat-vocos-22khz) to generate speech in four Catalan dialects. Warning: archived, deprecated. Use the [phoonnx](tts-plugins-reference.md#ovos-tts-plugin-phoonnx) voice `OpenVoiceOS/matxa-cat-multiaccent-wavenext` with `speaker_id` 0 to 7 (it needs `phoonnx[espeak]`). | Apache-2.0 (model: see model card) | Deprecated |
| [ovos-tts-plugin-marytts](tts-plugins-reference.md#ovos-tts-plugin-marytts) | TTS Plugin for [MaryTTS](https://github.com/marytts/marytts) | Apache-2.0 | Stable |
| [ovos-tts-plugin-piper](tts-plugins-reference.md#ovos-tts-plugin-piper) | Offline neural TTS with the [Piper](https://github.com/rhasspy/piper) engine. Warning: archived, deprecated — [phoonnx](https://github.com/TigreGotico/phoonnx) is the maintained successor. | Apache-2.0 | Deprecated |
| [ovos-tts-plugin-espeakNG](tts-plugins-reference.md#ovos-tts-plugin-espeakng) | eSpeak NG offline text-to-speech (robotic, supports many languages). Install the prerelease: `pip install -U --pre ovos-tts-plugin-espeakng`. Then set `module` to `ovos-tts-plugin-espeakng`, in lower case. The stable `0.0.2` has a different plugin id. | GPL-3.0 | Mature |
| [ovos-tts-plugin-beepspeak](tts-plugins-reference.md#ovos-tts-plugin-beepspeak) | Novelty R2-D2-style beep text-to-speech. | see repo (no license file) | Stable |
| [ovos-tts-plugin-cotovia](tts-plugins-reference.md#ovos-tts-plugin-cotovia) | OVOS TTS plugin for [Cotovia TTS](https://web.archive.org/web/2023/http://gtm.uvigo.es/cotovia) | Apache-2.0 (plugin); GPL-3.0+ (Cotovia program) | Mature |
| [ovos-tts-plugin-mimic](tts-plugins-reference.md#ovos-tts-plugin-mimic) | OVOS TTS plugin for [Mimic](https://github.com/MycroftAI/mimic1) | Apache-2.0 | Mature |
| [ovos-tts-plugin-SAM](tts-plugins-reference.md#ovos-tts-plugin-sam) | S.A.M., Software Automatic Mouth, the classic retro speech synthesizer. | see repo (no license file) | Mature |
| [ovos-tts-plugin-azure](tts-plugins-reference.md#ovos-tts-plugin-azure) | This TTS service for OpenVoiceOS requires a subscription to Microsoft Azure and the creation of a Speech resource (https://docs.microsoft.com/en-us/azure/cognitive-services/speech-service/overview#create-the-azure-resource) | Apache-2.0 (cloud service, separate Microsoft terms) | Stable |
| [ovos-tts-plugin-ahotts](tts-plugins-reference.md#ovos-tts-plugin-ahotts) | OVOS TTS plugin for [AhoTTS](https://github.com/aholab/AhoTTS) | Apache-2.0 (plugin); GPL-3.0+ (engine) | Stable |
| [ovos-tts-plugin-server](tts-plugins-reference.md#ovos-tts-server-plugin) | Companion plugin for an [OVOS TTS Server](https://github.com/OpenVoiceOS/ovos-tts-server). Install name is `ovos-tts-plugin-server`; the repo is `ovos-tts-server-plugin` (words swapped). **Uses public community servers unless you set `host`** | Apache-2.0 | Mature |
| [ovos-tts-plugin-coqui](tts-plugins-reference.md#ovos-tts-plugin-coqui) | OVOS TTS plugin for [Coqui TTS](https://coqui-tts.readthedocs.io/en/latest) | Apache-2.0 | Stable |
| [ovos-tts-plugin-pico](tts-plugins-reference.md#ovos-tts-plugin-pico) | SVOX Pico lightweight offline text-to-speech. | Apache-2.0 | Mature |
| [ovos-tts-plugin-lux](https://github.com/OpenVoiceOS/ovos-tts-plugin-lux) | LuxTTS: zipvoice-based voice-cloning TTS (48 kHz, en-US). Warning: archived, deprecated. *(not on PyPI, no dedicated section, see repo)* | see repo (no license file) | Deprecated |
| [ovos-tts-plugin-phoonnx](tts-plugins-reference.md#ovos-tts-plugin-phoonnx) | Built into [phoonnx](https://pypi.org/project/phoonnx), OVOS's own ONNX-based multilingual neural TTS engine. It is the default choice for fully offline synthesis, with automatic model fetching. | Apache-2.0 (code); models: see model card | Stable |
| [ovos-tts-plugin-omnivoice](https://github.com/OpenVoiceOS/ovos-tts-plugin-omnivoice) | Wraps [OmniVoice](https://github.com/k2-fsa/OmniVoice), a massively multilingual (600+ languages) zero-shot TTS model with `auto`, voice-design (`instruct`), and voice-cloning (`ref_audio`) modes. *(alpha on PyPI, no dedicated section, see repo)* | Apache-2.0 (model: see model card) | Alpha |
| [ovos-tts-plugin-gmicloud](tts-plugins-reference.md#ovos-tts-plugin-gmicloud) | GMI Cloud text-to-speech (Inworld, MiniMax and Chatterbox speech models through one plugin). Requires a GMI Cloud account and API key; text is sent to GMI Cloud for synthesis. | Apache-2.0 (cloud service, separate GMI Cloud terms) | Alpha |

--8<-- "snippets/maturity-disclaimer.md"

--8<-- "snippets/license-maturity-axes.md"

## Choosing a TTS engine family

The engines behind the plugins fall into a few families with clear trade-offs. Links go
to the architecture paper or the upstream project, where the authoritative training-data
and licensing detail lives. **Check the model card of every individual voice**: code
license and voice license routinely differ.

**Piper / VITS voices** (served through phoonnx; the standalone piper plugin is
archived). Small per-voice ONNX models built on the
[VITS architecture](https://arxiv.org/abs/2106.06103): fast on CPU, low RAM, one model
per voice, limited expressiveness. Upstream:
[rhasspy/piper](https://github.com/rhasspy/piper).

**phoonnx** (recommended default). Not one architecture but a multi-format ONNX loader
([TigreGotico/phoonnx](https://github.com/TigreGotico/phoonnx)): native voices plus
Piper, Mimic 3, Coqui, MMS, and zero-shot cloning backbones, spanning 1000+
languages/voices with auto-fetch on first use. Naturalness and latency vary per
underlying voice, and so does the voice license (the code is Apache-2.0; some bundled
models are OpenRAIL-M).

**Coqui** ([docs](https://coqui-tts.readthedocs.io/en/latest)). A multi-architecture
toolkit (VITS, XTTS, YourTTS, Bark, and more) with top naturalness and voice cloning,
but transformer/diffusion-class weights that prefer a GPU for real-time use. MPL-2.0
code, per-model licenses vary.

**Zero-shot cloning engines** (omnivoice). Clone any voice from a few seconds of
reference audio. OmniVoice
([k2-fsa/OmniVoice](https://github.com/k2-fsa/OmniVoice), Apache-2.0) claims 600+
languages and ~40x real-time. It is early-stage: promising, not proven for production.
The ZipVoice-based LuxTTS plugin (English only, GPU-oriented) is archived.

**Pre-neural engines** (mimic, espeak-ng, pico, marytts). [Mimic
1](https://github.com/MycroftAI/mimic1) (Festival/Flite concatenative) and
[espeak-ng](https://github.com/espeak-ng/espeak-ng) (formant synthesis, 100+ languages,
GPL-3.0) run on anything and start instantly, but sound unmistakably robotic. Mimic 1
remains uniquely useful as the only engine returning real phoneme timing for [mouth
animation](g2p-plugins.md), and espeak-ng is the accessibility/fallback pick.
[MaryTTS](https://github.com/marytts/marytts) is a Java server with HMM voices.

**Cloud voices** (polly, azure, edge-tts, google-tx). No local compute, high quality,
but speech text leaves the device, an account or API key is usually needed, and
[gTTS](https://github.com/pndurette/gTTS) and
[edge-tts](https://github.com/rany2/edge-tts) ride *unofficial* endpoints that can break
without notice.

## Learn more

The [TTS Plugins Reference](tts-plugins-reference.md) page gives the repository link and a description of each plugin in it. It gives a configuration example for some of them. For license rules and exceptions, see [Licensing](license.md). Writing a plugin instead of choosing one? See [Writing a TTS Plugin](tts-plugin-development.md).

---
**Read next:** [G2P Plugins](g2p-plugins.md)
**Related:** [TTS Plugins Reference](tts-plugins-reference.md) · [Writing a TTS Plugin](tts-plugin-development.md) · [STT Plugins](stt-plugins.md) · [TTS Server](tts-server.md) · [TTS Transformers](tts-transformers.md) · [Audio Service](audio-service.md) · [SSML](ssml.md) · [Introducing phoonnx: OVOS's next-gen TTS engine](https://blog.openvoiceos.org/posts/2025-10-06-phoonnx)
