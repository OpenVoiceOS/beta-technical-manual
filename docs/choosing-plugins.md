# Choosing Plugins — Comparison & Recommendations

<!-- agent-hint
covers: plugin recommendations per plugin type and per scenario
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-config:ovos_config/recommends/, OpenVoiceOS/ovos-config:ovos_config/__main__.py, OpenVoiceOS/ovos-stt-plugin-onnx-asr:README.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/choosing-plugins.md
see: plugins-index.md
-->

!!! abstract "In a nutshell"
    OVOS ships **dozens** of interchangeable plugins for each job. That's useful, but
    it's easy to feel lost picking one. For the main plugin types, the sections below name a **recommended default**, then a small **comparison table** so you can see at
    a glance which option fits your situation (offline or cloud, hardware budget,
    maturity). Want the full config and every option? Each section links to its detailed
    catalog. For an overview of plugin types, start with the [Plugins Index](plugins-index.md).
    The plugins are on GitHub, most of them in the
    [OpenVoiceOS](https://github.com/OpenVoiceOS) organization. `phoonnx` is
    [TigreGotico/phoonnx](https://github.com/TigreGotico/phoonnx).

!!! tip "Don't want to choose? Use the recommended offline stack"
    The speech and translation plugins with a ⭐ below are **on-device** defaults. Together
    they form a private stack: no cloud, no account. The wake word, STT, TTS, translation and
    language detection plugins download their models the first time they need them. A row marked `online` needs the network. For the network calls of
    a default install, see
    [Privacy & Security](privacy-security.md#network-surface-of-a-default-install).
    The ALSA and fastText plugins need packages that `pip` builds from source. On Debian and
    Ubuntu, first install the build tools and the ALSA headers:
    `sudo apt install build-essential python3-dev libasound2-dev`.

    Then install the stack:

    ```bash
    pip install -U --pre ovos-microphone-plugin-alsa ovos-vad-plugin-silero \
                ovos-ww-plugin-precise-onnx "ovos-stt-plugin-onnx-asr[cpu]" "phoonnx[espeak]" \
                ovos-translate-plugin-nllb ovos-lang-detector-fasttext-plugin "numpy<2"
    ```

    Use Python 3.11 or 3.12. The fastText detector
    [fails with NumPy 2](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin/issues/33),
    so the command pins `numpy<2`. The NLLB translator
    [refuses the fastText tags for ten languages](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb/issues/24),
    Arabic and Swahili among them.

    Then put this into `~/.config/mycroft/mycroft.conf`:

    ```json
    {
      "listener": {
        "microphone": { "module": "ovos-microphone-plugin-alsa" },
        "VAD": { "module": "ovos-vad-plugin-silero" }
      },
      "stt": {
        "module": "ovos-stt-plugin-onnx-asr",
        "ovos-stt-plugin-onnx-asr": { "quantization": "int8" }
      },
      "tts": { "module": "ovos-tts-plugin-phoonnx" },
      "language": {
        "detection_module": "ovos-lang-detector-fasttext-plugin",
        "translation_module": "ovos-translate-plugin-nllb"
      }
    }
    ```

    Without the `language` section, translation and language detection use public servers.

    The wake word is **not** in the snippet because `hey_mycroft` is already configured as a
    chain of engines: **precise-onnx** first on the alpha channel, **precise-lite** first on
    the stable and testing channels. See
    [Change the wake word without training](change-wake-word-without-training.md) to change
    the phrase.

    Prefer one command? `ovos-config autoconfigure -l en-us --offline --female` (or `--male`)
    writes the language, STT and TTS settings. Always pass `--female` or `--male`: without
    one, the command skips TTS, and speech output uses public servers. The command does not
    set translation. It needs `ovos-config` installed, and it configures plugins but does not
    install them.

!!! warning "Alpha channel only"
    The install command of the offline stack needs the prerelease of its packages. The stable
    release of `ovos-stt-plugin-onnx-asr` does not install the model downloader, and it
    ignores `quantization` and `use_cuda`. `ovos-config autoconfigure` writes `onnx-asr` and
    `phoonnx` only from the prerelease of `ovos-config`. The stable and testing releases
    write other STT and TTS plugins.

**In a hurry with a specific constraint** (low-power Pi, GPU accuracy, thin satellite, cloud
OK)? Jump straight to **[Pick by scenario](#pick-by-scenario)**.

**How to read the tables.** ⭐ marks the recommended default. **Maturity** rates
[repository health](maturity.md) (Proof-of-concept → Alpha → Beta → Stable → Mature), *not* how good the
plugin is. A Beta default can be the right pick. **Offline** means it runs on-device with
no network. **Online** calls a cloud service (separate terms). **Hybrid** talks to a server
you can self-host. Pick the row whose *"choose this if"* matches you, then open the catalog
page for its config.

!!! warning "The package name is not always the `module` name"
    Some tables give a package name that differs from the name in the configuration. Use these
    names in the configuration:

    - `ovos-tts-plugin-espeakng` and `ovos-ww-plugin-openwakeword`, in lower case
    - `ovos-translate-plugin-server` and `ovos-lang-detector-plugin-server` for `ovos-translate-server-plugin`
    - `ovos-lang-detector-plugin-voter` for `ovos-lang-detector-classics-plugin`
    - `ovos-google-lang-detector-plugin` as the `detection_module` for `ovos-google-translate-plugin`
    - `ovos-utterance-cancel-plugin` for `ovos-utterance-plugin-cancel`
    - `ovos-utterance-translation-plugin` and `ovos-dialog-translation-plugin` for `ovos-bidirectional-translation-plugin`
    - `ovos-media-audio-plugin-<name>` (audio) and `ovos-media-video-plugin-<name>` (video) for `ovos-media-plugin-<name>` in the `ovos-media` configuration. `ffplay` and `spotify` have the audio name only
    - `ovos-g2p-plugin-mimic` as the `g2p` module

!!! warning "Alpha channel only"
    A persona names its chat engines in the `handlers` key: `ovos-chat-gguf-plugin` for
    `ovos-gguf-plugin`, `ovos-chat-openai-plugin` for `ovos-openai-plugin` and `ovos-messagebus`
    for `ovos-messagebus-chat-plugin`. These names need the prerelease of `ovos-persona` and of
    the engine package, for example `pip install -U --pre ovos-persona ovos-openai-plugin`. The
    stable `ovos-openai-plugin` registers `ovos-solver-openai-plugin`, and the stable
    `ovos-persona` reads only the `solvers` key. `ovos-wikipedia-plugin`,
    `ovos-wolfram-alpha-plugin` and `ovos-ddg-plugin` have prereleases only, and a persona loads
    them only with the prerelease of `ovos-persona`.

---

## Speech input

### Microphone

Captures audio. See the [Microphone catalog](mic-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-microphone-plugin-alsa** | Stable | offline | Linux/ALSA hardware — lowest latency, best performance |
| ovos-microphone-plugin-sounddevice | Stable | offline | Cross-platform (Linux/macOS/Windows) capture |
| ovos-microphone-plugin-pyaudio | Beta | offline | You want PortAudio bindings directly, no `speech_recognition` dep |
| ovos-microphone-plugin-files | Stable | offline | Automated testing — feed audio files instead of a live mic |

!!! warning "Alpha channel only"
    `ovos-microphone-plugin-pyaudio` has prereleases only. Install it with
    `pip install -U --pre ovos-microphone-plugin-pyaudio`.

### VAD (Voice Activity Detection)

Detects when speech starts/stops. See the [VAD catalog](vad-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-vad-plugin-silero** | Stable | offline | Best accuracy, esp. in noise; small neural model ships in the package (16 kHz) |
| ovos-vad-plugin-webrtcvad | Stable | offline | Lighter CPU-only fallback with tunable aggressiveness |
| ovos-vad-plugin-noise | Stable | offline | Lightest possible — energy threshold, no model at all |

### Wake word

Listens for the activation phrase. See the [Wake word catalog](wake-word-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-ww-plugin-precise-onnx** | Beta | offline | The first `hey_mycroft` engine on the alpha channel: accurate, lightweight always-on ONNX |
| ovos-ww-plugin-openWakeWord | Stable | offline | Better accuracy than Vosk from open pre-trained models, no training |
| ovos-ww-plugin-vosk | Stable | offline | Fastest setup for an arbitrary phrase, no model training (good for dev) |
| ovos-ww-plugin-wakewordlab | Alpha | offline | Very compact (~240 KB) models (install from source). **The `wakewordlab` library permits non-commercial use only** |
| ovos-ww-plugin-wakeforge | Alpha | offline | [Ready models](wake-word-plugins.md#ready-wakeforge-models) in English, German, Spanish, Italian and Dutch; a wake word typed as IPA phones; or a custom detector trained from one phrase. The `wakehubert_<word>` ready models and IPA phones need `pip install -U --pre ovos-ww-plugin-wakeforge` |
| ovos-ww-plugin-server | Unpublished | hybrid | Thin satellite offloading detection to a self-hosted ww-server. **Not published**: the repositories are private |

!!! warning "Alpha channel only"
    The `wakehubert_<word>` ready models and the IPA phones of `ovos-ww-plugin-wakeforge` are in
    its prerelease only: `pip install -U --pre ovos-ww-plugin-wakeforge`. For IPA phones, set `module`
    to `ovos-ww-plugin-wakeforge-zeroshot`.

*`ovos-ww-plugin-precise-lite` is **deprecated**. It is the TFLite predecessor of precise-onnx.
The stable and testing channels configure it first for `hey_mycroft`. The alpha channel
does not use it. Do not pick it for a fresh setup.*

### STT (Speech-to-Text)

Transcribes speech to text. See the [STT catalog](stt-plugins.md) (top picks shown).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-stt-plugin-onnx-asr** | Beta | offline | Recommended default: ONNX Runtime, no PyTorch, int8 weights for low-RAM devices |
| ovos-stt-plugin-fasterwhisper | Stable | offline | Whisper accuracy via CTranslate2 int8/float16, CPU or GPU |
| ovos-stt-plugin-whispercpp | Stable | offline | Lightweight Whisper via whisper.cpp (tiny/small models) on modest CPUs |
| ovos-stt-plugin-nemo | Stable | offline | NVIDIA NeMo Conformer models, GPU strongly recommended |
| ovos-stt-plugin-vosk | Stable | offline | Long-established lightweight engine; downloads a default model for the language, or loads your own model folder |
| ovos-stt-plugin-server | Stable | hybrid | Offload STT to an OVOS STT server. **Set `urls`** — unset, it sends audio to public community servers |
| ovos-stt-plugin-azure | Stable | online | No on-device compute budget; accept cloud STT (Microsoft terms) |

!!! warning "Alpha channel only"
    `ovos-stt-plugin-azure` has prereleases only. Install it with
    `pip install -U --pre ovos-stt-plugin-azure`.

---

## Speech output

### TTS (Text-to-Speech)

Turns replies into speech. See the [TTS catalog](tts-plugins.md) (top picks shown).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-tts-plugin-phoonnx** | Stable | offline | Recommended default: small multilingual ONNX voices, auto model fetch |
| ovos-tts-plugin-coqui | Stable | offline | Higher-quality neural synthesis, heavier local compute |
| ovos-tts-plugin-espeakNG | Mature | offline | Very broad language coverage, tiny footprint, robotic voice |
| ovos-tts-plugin-pico | Mature | offline | Lightest possible offline voice on constrained hardware |
| ovos-tts-plugin-server | Mature | hybrid | Offload synthesis to an OVOS/Piper server. **Set `host`** — unset, it uses public community servers |
| ovos-tts-plugin-edge-tts | Stable | online | Free high-quality Microsoft Edge cloud voices, no subscription |
| ovos-tts-plugin-polly | Mature | online | A specific commercial cloud voice (Amazon Polly) |

!!! note "Licence watch"
    Most speech plugins are Apache-2.0, but a few differ. For example, **espeakNG is
    GPL-3.0**, and cloud engines (Azure, Polly, and others) add the vendor's separate terms.
    The catalog pages carry the exact licence per plugin.

### G2P (Grapheme-to-Phoneme)

Converts text to phonemes to drive **mouth-movement / viseme animation** (e.g. a Mark 1
face). This is an **alpha-quality, Mark 1-era** capability. Most TTS voices don't emit phoneme timing,
so a G2P plugin *estimates* it from the text. Only **Mimic 1** provides phoneme timing
natively. For any other voice the G2P plugin simulates the timing. **If you don't drive a
mouth/face, you don't need a G2P plugin at all.** See the [G2P catalog](g2p-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-tts-plugin-mimic** | Mature | offline | The PyPI-published default — ships the `ovos-g2p-plugin-mimic` entry point, ARPA phonemes via the Mimic 1 engine. English only. pip does not install the `mimic` binary: install it separately |

!!! warning "Alpha channel only"
    The stable release of `ovos-tts-plugin-mimic` requires `ovos-plugin-manager<1.0.0`. With
    `ovos-plugin-manager` 2.1.0 or later, install the prerelease:
    `pip install -U --pre ovos-tts-plugin-mimic`.

---

## Language

### Translation & Language Detection

Detect a text's language and translate. See the [Translation catalog](translation-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-translate-plugin-nllb** | Stable | offline | Recommended offline translation (NLLB-200 via CTranslate2) |
| ⭐ **ovos-lang-detector-fasttext-plugin** | Stable | offline | Recommended offline detection, pairs with NLLB |
| ovos-lang-detector-classics-plugin | Stable | offline | Offline detection voting across classic detectors. It needs extra libraries: `pip install -U --pre ovos-lang-detector-classics-plugin pycld2 langdetect fastlang` |
| ovos-translate-server-plugin | Stable | hybrid | Client for an `ovos-translate-server` instance. **Set `host`** — unset, it sends text to public community servers |
| ovos-google-translate-plugin | Stable | online | Free cloud translate+detect when coverage beats keeping text local |

!!! warning "Alpha channel only"
    `ovos-lang-detector-classics-plugin` and `ovos-google-translate-plugin` have prereleases
    only. Install them with `pip install -U --pre <name>`.

---

## Media playback

Backend players for [ovos-media](ovos-media.md). See the [Media catalog](media-plugins.md).
Note: the `ovos-media` service itself is a proof of concept and not officially released. Stock installs
play audio through `ovos-audio` (`enable_old_audioservice: true`, the default). Each backend
below also registers an `ovos-audio` backend. `ovos-audio` loads it when `Audio.backends` has
an entry of its type with `"active": true`. The default configuration has such entries for mpv and
VLC only. The maturity column below rates each backend plugin, not the service.

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-media-plugin-mpv** | Stable | offline | General-purpose local audio+video; works on both media backends |
| ovos-media-plugin-mplayer | Stable | offline | MPlayer as the local audio+video backend |
| ovos-media-plugin-ffplay | Stable | offline | Lightweight ffplay audio-only playback |
| ovos-media-plugin-vlc | Beta | offline | VLC as the local audio+video backend. Audio is headless, and video needs a display |
| ovos-media-plugin-spotify | Stable | online | Spotify Connect streaming |
| ovos-media-plugin-chromecast | Stable | online | Cast audio+video to a Chromecast on the network |

!!! warning "Alpha channel only"
    `ovos-media-plugin-mpv`, `ovos-media-plugin-vlc`, `ovos-media-plugin-mplayer` and
    `ovos-media-plugin-ffplay` have prereleases only. `pip install --pre` selects versions that
    require `ovos-plugin-manager` 3.x, and the stable `ovos-audio` requires a version below 3.0.
    Install them only on an alpha-channel system, for example
    `pip install -U --pre ovos-media-plugin-mpv`. On the stable and testing channels, the mpv backend
    of `ovos-audio` is the package `ovos-audio-plugin-mpv`.

---

## Media & OCP

### OCP Stream Extractors

Turn a URI into a playable stream for [OCP](ocp-plugins.md). See the
[OCP catalog](ocp-plugins.md) for the full descriptions. None of the entries there state a
maturity rating.

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-ocp-youtube-plugin** | not rated | online | Recommended default: extracts the stream from a YouTube or YouTube Music link, or the live stream of a channel |
| ovos-ocp-files-plugin | not rated | offline | Playing local files (`file://` URIs), always available, no network |
| ovos-ocp-rss-plugin | not rated | online | Podcast/RSS feeds given as `rss//<feed-url>`, plays the first entry of the feed |
| ovos-ocp-bandcamp-plugin | not rated | online | Bandcamp pages |
| ovos-ocp-news-plugin | not rated | online | A known spoken-news provider URL |
| ovos-ocp-m3u-plugin | not rated | online | Resolving a `.m3u` playlist URL |
| ovos-media-classifier | not rated | offline | Routes a request to the right [`MediaProvider`](ovos-media.md#mediaprovider-plugins-replace-ocp-skills) by intent |

!!! warning "Alpha channel only"
    The prerelease of `ovos-ocp-pipeline-plugin` installs `ovos-media-classifier` as a
    dependency: `pip install -U --pre ovos-ocp-pipeline-plugin`.

---

## Embeddings stores

Backends for `EmbeddingsDB`, the vector store an [agent engine](agent-plugins.md) uses for
retrieval or memory. See the [Agent Plugins catalog](agent-plugins.md#plugin-catalog).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-chromadb-embeddings-plugin** | Beta | offline | Recommended default: local persistent client, no separate server to run |
| ovos-qdrant-embeddings-plugin | Beta | hybrid | Scaling to a self-hosted Qdrant server for a larger vector store |

!!! warning "Alpha channel only"
    `ovos-qdrant-embeddings-plugin` and `ovos-gguf-plugin` have prereleases only. Install them
    with `pip install -U --pre <name>`.

A vector store holds vectors, and a text embedder makes them.
[ovos-gguf-plugin](gguf-plugin.md) includes a local text embedder, with the plugin name
`ovos-gguf-embeddings-plugin`. Do not install the
[deprecated package](deprecated-repos.md) of the same name.

---

## AI Agents & LLM Chat Backends

The "brain" behind a [persona](personas.md): a chat engine can answer when no skill handles the
utterance. The default pipeline has no persona stage. For fallback answers, add
`ovos-persona-pipeline-plugin-low` to the pipeline and set `handle_fallback`. See
[Persona Pipeline](persona-pipeline.md). See [Agent Plugins](agent-plugins.md),
[OpenAI Plugin](openai-plugin.md), [GGUF Plugin](gguf-plugin.md), and [Personas](personas.md)
for the full catalogs and config.

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-gguf-plugin** | Beta | offline | Recommended default: fully local GGUF model via `llama-cpp-python`, no account, no network, private |
| ovos-openai-plugin | Beta | online | Pointing at OpenAI or any OpenAI-compatible endpoint (cloud, Ollama, vLLM, LocalAI, `ovos-persona-server`) |
| ovos-messagebus-chat-plugin | Alpha | offline | Answering through the existing skills/intent stack instead of an LLM |
| ovos-solver-rivescript-plugin / ovos-solver-aiml-plugin | Alpha | offline | A lightweight scripted chatbot, no model weights at all. The repos put the words in a different order (`ovos-solver-plugin-rivescript`, `ovos-solver-plugin-aiml`), but the package and handler names are the ones shown here |
| ovos-wikipedia-plugin | Alpha | online | Factual questions answered from Wikipedia |
| ovos-wolfram-alpha-plugin | Alpha | online | Computational/factual questions (math, unit conversion, …) |
| ovos-ddg-plugin | Alpha | online | General web-search-style answers via DuckDuckGo |

!!! note "Privacy of the demo persona"
    `ovos-openai-plugin` ships a `Remote Llama` demo persona pointed at a public third-party
    server. For privacy, point `api_url` at your own server, or use `ovos-gguf-plugin` instead.

---

## Text & audio transformers

Hook into the text / audio / dialog / TTS stages. See the [Transformers catalog](transformer-plugins.md).

| Plugin | Maturity | Runs | Choose this if |
|---|---|---|---|
| ⭐ **ovos-utterance-normalizer** | Stable | offline | Standard utterance cleanup before intent parsing (the default) |
| ovos-utterance-corrections-plugin | Stable | offline | Correct STT outputs for better intent matching |
| ovos-utterance-plugin-cancel | Stable | offline | Cancel an utterance ending in "nevermind that" |
| ovos-dialog-normalizer-plugin | Stable | offline | Normalize dialog text before TTS |
| ovos-bidirectional-translation-plugin | Alpha | hybrid | Understand and speak in many languages via paired transformers |
| ovos-audio-transformer-plugin-ggwave | Mature | offline | Data-over-sound receiver: decodes ggwave signals in the microphone audio |

---

## Pick by scenario

- **Fully offline / private (Raspberry Pi or mini-PC):** the ⭐ stack: alsa mic, silero VAD,
  precise-onnx wake word, onnx-asr STT, phoonnx TTS, NLLB translation, fastText language
  detection. Everything runs on-device.
- **Lowest-power / tiny device:** swap TTS to **pico** or **espeakNG**, VAD to **webrtcvad**,
  STT to **vosk** (small model). Accept lower accuracy for a smaller footprint.
- **Best accuracy, GPU available:** run `ovos-config autoconfigure -l en-us --gpu --female`
  (or `--male`). The GPU tier changes only STT. On the alpha channel it configures
  **onnx-asr** with `use_cuda: true`, for each language with a GPU STT model in the
  [Language Support Tables](lang-support-tables.md). On the testing channel it configures
  **fasterwhisper** for 10 languages and **HiTZ** for Basque. The stable channel has no GPU
  tier. On a GPU, onnx-asr needs `onnxruntime-gpu`: run `pip uninstall -y onnxruntime`, then
  `pip install -U --pre "ovos-stt-plugin-onnx-asr[gpu]"`. If both runtimes are installed, STT can
  run on the CPU with no error. For **coqui** TTS, set `tts.module` to
  `ovos-tts-plugin-coqui`. STT and TTS stay on-device.
- **Thin satellite / shared backend:** offload with the `*-server` plugins so the heavy models
  live on one machine. STT and TTS servers are on PyPI (`ovos-stt-plugin-server`,
  `ovos-tts-plugin-server` — set `urls`/`host`, or they use public community servers); the
  wake-word one is not published, so keep wake-word detection on the satellite. See
  [Satellites](satellites.md) and the
  [HiveMind docs](https://jarbashivemind.github.io/HiveMind-community-docs/).
- **Cloud is acceptable (coverage/quality first):** STT **azure**, TTS **edge-tts**/**polly**,
  translation **google**. Each adds the vendor's separate terms.

Maturity here is a **repository-health** signal, not a quality score. See the
[Maturity scale](maturity.md). For discovery/loading internals see the
[Plugin Manager](plugin-manager.md). For head-to-head benchmark data see the
[Plugin Arena](plugin-arena.md). The arena is in development, and every leaderboard, rating and
vote on it is placeholder data.

---
**Read next:** [Plugin Arena](plugin-arena.md) · [Microphone Plugins](mic-plugins.md)
**Related:** [Plugins Index](plugins-index.md) · [Maturity Scale](maturity.md) · [Plugin Manager](plugin-manager.md)
