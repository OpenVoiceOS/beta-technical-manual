# Wake-word Plugins

<!-- agent-hint
covers: wake-word plugins, the hotwords configuration, entry types, verifiers and ready WakeForge models
source: OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/opendata.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/wakewords.py, OpenVoiceOS/ovos-ww-plugin-precise-onnx:ovos_ww_plugin_precise_onnx/inference.py, OpenVoiceOS/ovos-ww-plugin-vosk:ovos_ww_plugin_vosk/__init__.py, OpenVoiceOS/ovos-ww-plugin-openWakeWord:ovos_ww_plugin_openwakeword/__init__.py, OpenVoiceOS/ovos-ww-plugin-wakeforge:ovos_ww_plugin_wakeforge/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: speech-service.md
-->

!!! abstract "In a nutshell"
    A *wake word* is the special phrase that gets your assistant's attention, like "Hey Mycroft". It only starts paying attention when you mean to talk to it, instead of listening all the time. Wake-word plugins are the different tools that listen for that phrase. Some are more accurate for a fixed phrase. Others let you pick your own wake word with less setup. See the [Glossary](glossary.md) and the [listener service](speech-service.md) for related details.

Wake-word plugins let Open Voice OS detect specific words or sounds, typically the assistant's name (for example "Hey Mycroft"). You can customize them for other use cases. These plugins let the system listen for and react to activation commands or phrases.

!!! note "Audio format contract"
    Wake-word plugins receive raw PCM from the [microphone plugin](mic-plugin-development.md#the-microphone-interface): **16 kHz sample rate, 16-bit samples, mono, little-endian**, delivered in **4096-byte chunks** by default.

## Change your wake word

1. Open `~/.config/mycroft/mycroft.conf` (create it if it doesn't exist).
2. Add or edit the `listener.wake_word` key and a matching entry under `hotwords`:
   ```json
   {
     "listener": { "wake_word": "hey_computer" },
     "hotwords": {
       "hey_computer": { "module": "ovos-ww-plugin-vosk", "listen": true }
     }
   }
   ```
3. Save the file. It is JSON. A comment must be on its own line and start with `//` or `#`.
   A comment after a value, or a `/* */` block, makes the file fail to load.
4. Restart OVOS for the change to take effect:

--8<-- "snippets/restart-ovos.md"

5. Say the phrase. The assistant wakes on it instead of "hey mycroft".

!!! tip "Pick any phrase, with no training"
    To use your own phrase without recording clips or training a model, see [Change the Wake Word Without Training](change-wake-word-without-training.md). You can try a phrase in the [WakePhoneHuBERT Space](https://huggingface.co/spaces/TigreGotico/wakephonehubert-space) first. To make the assistant answer only the people in your household, see [Make OVOS Answer Only Your Voice](answer-only-your-voice.md).

## Train your own wake word

The notebook [`kaggle_quickstart_ww`](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/notebooks/kaggle_quickstart_ww.ipynb) trains a model for any phrase, for free on Kaggle or Colab. The model is
for `ovos-ww-plugin-wakeforge`. [Train a wake word](https://github.com/OpenVoiceOS/ngi0-notebooks/blob/dev/docs/wake-words.md) explains how to use it on your device.

## Available Plugins

OVOS supports different wake-word detection plugins, each with its own strengths and use cases.
The full roster with descriptions and licenses lives in one place: the
[WW Plugins Reference](#ww-plugins-reference) table below.

The bundled `mycroft.conf` in [`ovos-config`](https://github.com/OpenVoiceOS/ovos-config) defines
the `hey_mycroft` wake word as a chain of engines. If the engine at the top is not installed or
fails to load, the listener uses the next engine in the chain. On the stable and testing
[channels](release-channels.md), the chain starts with `ovos-ww-plugin-precise-lite`. The
fallbacks are `ovos-ww-plugin-precise`, Vosk and PocketSphinx. On these channels, `wake_up` uses
Vosk, with PocketSphinx as the fallback.

!!! warning "Alpha channel only"
    The prerelease channel of `ovos-config` defines a different chain:

    1. `ovos-ww-plugin-precise-onnx` with the `hey_mycroft.onnx` model
    2. `ovos-ww-plugin-wakeforge` with the `wakehubert_hey_mycroft_streaming` ready model
    3. `ovos-ww-plugin-wakeforge` with the `wakehubert_hey_mycroft` ready model
    4. `ovos-ww-plugin-vosk`

    It also uses WakeForge for two more words. `wake_up` uses the `wakehubert_wake_up` ready
    model. `stop_recording` uses the zero-shot engine `ovos-ww-plugin-wakeforge-zeroshot` with
    IPA phones, so it needs no trained model. Both words fall back to `ovos-ww-plugin-vosk`. See
    [Ready WakeForge models](#ready-wakeforge-models).

Everything in the Precise family except `ovos-ww-plugin-precise-onnx` is archived on GitHub.

Vosk offers the fastest setup for an arbitrary wake phrase without model training.

`ovos-ww-plugin-precise-onnx` is rated **Beta**. `ovos-ww-plugin-wakeforge` is rated
**Alpha**. `ovos-ww-plugin-vosk` is Stable, and `ovos-ww-plugin-precise-lite` is Deprecated.
The default is chosen for accuracy. Per the [Maturity Scale](maturity.md), maturity is
separate from the recommendation.

!!! note "Relative footprint"
    The `ovos-ww-plugin-precise-onnx` models are small, purpose-built for a single
    wake phrase, and meant to run continuously on-device. They are much lighter than a general
    STT or TTS model. This is why the listener can run wake-word detection on
    live audio, before any STT.

> Specification: wake-word detection is one of the deployer-defined capture mechanisms that trigger the audio-input service (referenced in [OVOS-AUDIO-IN-1 §5.1](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md) as the source of a `request_lang` hint).

!!! tip "Alternative: openWakeWord"
    `ovos-ww-plugin-openWakeWord` runs open, pre-trained neural wake-word models and is a
    strong alternative when you want better accuracy than Vosk without touching the deprecated
    Precise training path.

## Wake-word Configuration

!!! tip "Too many false alarms, or not hearing you at all? (Precise-family engines)"
    These two knobs apply to the **Precise-family** plugins (`precise-onnx`,
    `precise-lite`, classic `precise`) — the default setup. The stable `precise-onnx`
    plugin ignores both knobs. Other engines tune differently: Vosk ignores
    `sensitivity`/`trigger_level` entirely (it matches words, not model scores), so check
    your plugin's own entry in the [reference table](#ww-plugins-reference) if you switched
    engines.

    !!! warning "Alpha channel only"
        Only the prerelease channel of `ovos-ww-plugin-precise-onnx` uses these two knobs.

    - **It wakes up on its own too often (false alarms)?** Raise `trigger_level`. This gives
      fewer false positives, but needs a longer, more sustained match. Or lower `sensitivity`.
    - **It doesn't hear you when you say the wake word?** Raise `sensitivity`, so each chunk of
      audio is easier to trigger. Or lower `trigger_level`.

    Both live under `hotwords.<name>` in `mycroft.conf`, next to each other. Nudge one at a
    time and test before changing the other. The full technical breakdown of what each number
    actually does is below. If the assistant does not hear you at all, see
    [Prove the microphone and speaker work](troubleshooting.md#prove-the-microphone-and-speaker-work).

The `hotwords` section in your `mycroft.conf` allows you to configure the wake-word detection parameters for each plugin. For instance:

```jsonc
"hotwords": {
  "hey_mycroft": {
    "module": "ovos-ww-plugin-precise-onnx",
    "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx",
    "trigger_level": 3,
    "sensitivity": 0.5,
    "listen": true
  }
}

```

> See the full docs for the [listener service](speech-service.md), which is
> [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener), and the
> [Configuration Reference](config-reference.md).

### Wake-word entry types and keys

Each entry under `hotwords` is one of four types, set by a boolean key. `active: null` (the
default) auto-enables the main wake word (`listener.wake_word`), the stand-up word
(`listener.stand_up_word`) and the stop word (`listener.stop_word`); every other entry stays disabled until you set `active: true`.

!!! warning "Alpha channel only"
    Only the prerelease channel of `ovos-dinkum-listener` enables the stop word automatically and
    reads `bus_event`. On a stable or testing install, set `"active": true` on the stop word.
    There, a stop word detection emits `recognizer_loop:hotword`.

```mermaid
flowchart TD
    A["Wake-word entry in<br/>mycroft.conf"] --> B{"listen: true, or<br/>matches<br/>listener.wake_word?"}
    B -->|yes| C["Listen word: starts<br/>VAD/STT recording"]
    B -->|no| D{"wakeup: true?"}
    D -->|yes| E["Wakeup word: exits<br/>sleep mode"]
    D -->|no| F{"stopword: true?"}
    F -->|yes| G["Stop word: ends free<br/>RECORDING mode"]
    F -->|no| H{"active: true?"}
    H -->|yes| I["Plain wake word: sound/<br/>bus event, no STT"]
```

*Diagram:* The flow starts at the wake-word entry in mycroft.conf and ends at one of four outcomes, and it branches in sequence through the listen, wakeup, stopword, and active checks to pick the matching wake-word type.

| Type | Config key | Effect when detected |
|---|---|---|
| Listen word | `listen: true`, or matches `listener.wake_word` | Starts the VAD/STT recording pipeline |
| Wakeup word | `wakeup: true` | Exits sleep mode |
| Stop word | `stopword: true` | Ends free `RECORDING` mode |
| Plain wake word | none of the above, `active: true` | Plays a sound and/or emits a bus event, without starting STT |

`listener.stand_up_word` only enables the entry with that name. The entry also needs
`"wakeup": true` to take the listener out of sleep mode.

Beyond `module`, `active`, `listen`, `wakeup`, `stopword`, and `sensitivity`/`trigger_level`,
each entry accepts:

| Key | Type | Description |
|---|---|---|
| `sound` | `str` \| `list` | Sound file played on detection. A list gives one file at random. A listen word without `sound` plays `sounds.start_listening` when `confirm_listening` is `true`, which is the default. |
| `bus_event` | `str` | Bus message type that the listener emits on detection. A listen word ignores this key and always emits `recognizer_loop:wakeword`. |
| `utterance` | `str` | A fixed utterance that the listener sends when it detects the entry. The listener then does not play the `sound` and does not emit the `bus_event`. Use it on an entry that is not a listen word: a listen word sends the utterance and also records a command for STT. |
| `stt_lang` | `str` | The language of the hotword and of its `utterance`. The STT language of the command that follows [does not change](https://github.com/OpenVoiceOS/ovos-dinkum-listener/issues/292). |
| `fallback_ww` | `str` | Name of another `hotwords` entry. The listener loads that entry's engine when the engine of this entry is not installed or fails to load. The loaded engine keeps the type and the sound of this entry. |

Each detection emits one [bus message](bus-events.md):

| Entry type | Message |
|---|---|
| Listen word | `recognizer_loop:wakeword` |
| Wakeup word | `recognizer_loop:wakeupword` |
| Stop word | `recognizer_loop:stopword` |
| Plain wake word | `recognizer_loop:hotword` |

An entry that is not a listen word emits its `bus_event` instead, when it has one. An entry with
an `utterance` sends `ovos.utterance.handle` (legacy: `recognizer_loop:utterance`) instead of the
message above. The stable and testing `ovos-dinkum-listener` sends `recognizer_loop:utterance`.

```jsonc
"hotwords": {
  "hey_mycroft": {
    "module": "ovos-ww-plugin-precise-onnx",
    "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx",
    "listen": true,
    "sound": "snd/start_listening.wav",
    "active": null
  },
  "wake_up": {
    "module": "ovos-ww-plugin-wakeforge",
    "model": "wakehubert_wake_up",
    "wakeup": true,
    "active": null
  },
  "stop_recording": {
    "module": "ovos-ww-plugin-vosk",
    "stopword": true,
    "active": true
  },
  "hey_computer": {
    "module": "ovos-ww-plugin-vosk",
    "bus_event": "my.custom.event",
    "sound": "snd/acknowledge.mp3",
    "active": true
  }
}
```

Your entry merges with the shipped entry of the same name, key by key. A shipped key that you do
not set stays. When you change the `module` of `hey_mycroft` or `wake_up`, also set `model`. The
`wake_up` entry uses a [ready WakeForge model](#ready-wakeforge-models). Install the plugin as
that section shows.

### Wake-word verifiers

After the engine of a listen word fires, optional *verifier* plugins can inspect the raw wake
word audio and suppress false detections before any callback runs. Verifiers do not check wakeup
words, stop words or plain wake words. Verifiers implement the `HotWordVerifier` interface (from
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager)) and are configured
under `listener.ww_verifiers`.

!!! warning "Alpha channel only"
    Only the prerelease channel of `ovos-dinkum-listener` loads verifiers.

```mermaid
flowchart LR
    A[Wake-word engine fires] --> B["HotWordVerifier.<br/>verify()"]
    B -->|"False"| C[Detection suppressed]
    B -->|"True, or exception<br/>raised (fail open)"| D["Detection proceeds,<br/>callback runs"]
```

*Diagram:* The flow starts when the wake-word engine fires and ends with the detection either suppressed or proceeding to run the callback, and it branches on the HotWordVerifier.verify() result, failing open on exception.

```jsonc
"listener": {
  "ww_verifiers": {
    "ovos-ww-verifier-speaker": {"threshold": 0.45, "fail_open": false}
  }
}
```

The speaker verifier is set up step by step in [Make OVOS Answer Only Your Voice](answer-only-your-voice.md).

Verifiers fail open: if a verifier plugin raises an unexpected exception, the exception is
logged and the detection is **not** suppressed. A false return value from
`HotWordVerifier.verify()` discards the wake. `None` is a false value. Every installed verifier
plugin runs, also a plugin that has no entry under `listener.ww_verifiers`. Disable a verifier with
`"enabled": false`.

!!! warning "Alpha channel only"
    The `mycroft.conf` of `ovos-config` 2.1.4a2 and later disables `ovos-ww-verifier-silero`.

!!! warning "Double VAD if you use a Silero-based verifier"
    If your verifier plugin runs Silero VAD internally, enabling it together with
    `"vad_pre_wake_enabled": true` applies Silero VAD twice on the same audio. The stable and testing
    `mycroft.conf` does not set the key, and the listener then does not run VAD before the wake word.
    Use one or the other.

!!! warning "Alpha channel only"
    The `mycroft.conf` of `ovos-config` 2.1.4a2 and later sets `listener.vad_pre_wake_enabled` to `true`.

## Choosing a wake-word engine

Where the authoritative detail lives, and the honest trade-offs:

- **Precise family** ([MycroftAI/mycroft-precise](https://github.com/MycroftAI/mycroft-precise)):
  a per-phrase GRU network from an unmaintained upstream. **Do not train Precise
  models.** The ONNX exports of the community models work, and one of them is the
  first `hey_mycroft` engine in the `mycroft.conf` of the prerelease channel, but the
  training tooling is deprecated and unmaintained. For a custom phrase, train openWakeWord,
  microWakeWord or WakeForge. `sensitivity`/`trigger_level` tuning of the existing models remains real work.
- **openWakeWord** ([dscripka/openWakeWord](https://github.com/dscripka/openWakeWord)):
  a frozen speech-embedding backbone plus a small per-phrase classifier, trained entirely
  on synthetic TTS speech. Its self-reported targets are under 0.5 false accepts per hour
  and under 5% false rejects, with many models running concurrently on a Pi 3 core.
- **microWakeWord** ([kahrendt/microWakeWord](https://github.com/kahrendt/microWakeWord)):
  synthetic-sample training aimed at microcontrollers; the smallest-footprint neural
  option.
- **WakeForge** ([TigreGotico/wakeforge](https://github.com/TigreGotico/wakeforge)): the
  ecosystem's own training framework, in prerelease. Train a detector from a single typed
  phrase (synthetic data, no recording campaign) and run the exported two-file model with
  `ovos-ww-plugin-wakeforge` (alpha, on PyPI). Use it in place of the Precise training
  path. The repo's `notebooks/`
  folder has worked Kaggle/Colab notebooks for hyperparameter search, tiered-scale
  training (micro/embedded/GPU), HuBERT distillation, and voice-conversion dataset
  bootstrapping. Dataset generation and augmentation for wake-word training also has a
  dedicated notebook, [`ww/tts2ww.ipynb`](https://github.com/TigreGotico/ml-notebooks) in
  `TigreGotico/ml-notebooks`.
- **Vosk** ([project page](https://alphacephei.com/vosk/)): general ASR repurposed for
  keyword matching. Zero training for an arbitrary phrase, but heavier and worse at
  false-accept suppression than the dedicated nets; it ignores `sensitivity` entirely.
- **pocketsphinx** ([cmusphinx/pocketsphinx](https://github.com/cmusphinx/pocketsphinx)):
  decades-old HMM technology; upstream itself warns results "may not be wonderful". Last
  resort by design.

## Tips and Caveats

- **Vosk Plugin**: The Vosk plugin is useful when you need a simple setup that doesn't require training a wake-word model. It's great for quickly gathering data during the development stage.


- **Precision and Sensitivity**: Adjust the `sensitivity` and `trigger_level` settings carefully. Too high a sensitivity can lead to false positives, while too low may miss detection.

### `sensitivity` vs `trigger_level`: the technical breakdown

These two settings work together in the model-based Precise plugins (`ovos-ww-plugin-precise-lite`, `ovos-ww-plugin-precise-onnx`):

- **`sensitivity`** (float, 0.0-1.0, default `0.5`) sets how close a single audio chunk's model output has to be to "yes" before it counts as a match. A chunk counts as activated when its probability exceeds `1.0 - sensitivity`. Raising `sensitivity` makes each individual chunk easier to trigger: more false positives, more sensitive to the word.
- **`trigger_level`** (int, default `3`) is a debounce counter. Each activated chunk adds one to a counter and each missed chunk takes one away, and the wake word fires when the counter goes above `trigger_level`: with the default, 4 more activated chunks than missed ones. A single lucky chunk is not enough. Raising `trigger_level` requires a longer sustained match: fewer false positives, but slower and stricter detection.

In short, `sensitivity` controls how easily *one* chunk counts as a hit. `trigger_level` controls how many more hits than misses are needed to confirm the wake word.

The stable `ovos-ww-plugin-precise-onnx` plugin ignores these two keys. It always runs with
`sensitivity` `0.5` and `trigger_level` `3`.

!!! warning "Alpha channel only"
    Only the prerelease channel of `ovos-ww-plugin-precise-onnx` uses these two keys. Install the
    prerelease with `pip install -U --pre ovos-ww-plugin-precise-onnx`.

!!! tip "Writing your own wake-word plugin"
    Building a wake-word engine instead of picking one from the roster? The `HotWordEngine`
    interface, its key methods, and a full step-by-step walkthrough live on the
    [Wake-word Plugin Development](wake-word-plugin-development.md) page.


## WW Plugins Reference

Code license is the SPDX license of the plugin's own repository. Where the plugin wraps a
separately-licensed model, that is called out under "model".

| Plugin | Description | License | Maturity |
|--------|-------------|---------|----------|
| [ovos-ww-plugin-precise-lite](#ovos-ww-plugin-precise-lite) | A trained Precise wake-word model exported to TFLite. Warning: archived. `ovos-ww-plugin-precise-onnx` is the maintained successor. | Apache-2.0 | Deprecated |
| [ovos-ww-plugin-precise](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise) | Classic Precise wake-word plugin, the predecessor to the TFLite/ONNX rewrites. Warning: archived. | Apache-2.0 | Deprecated |
| [ovos-ww-plugin-pocketsphinx](https://github.com/OpenVoiceOS/ovos-ww-plugin-pocketsphinx) | Wake-word detection using CMU PocketSphinx. Not archived. | Apache-2.0 | Stable |
| [ovos-ww-plugin-openWakeWord](#ovos-ww-plugin-openwakeword) | Wake-word detection using the open-source openWakeWord neural models. | Apache-2.0 (model: see model card) | Stable |
| [ovos-ww-plugin-vosk](#ovos-ww-plugin-vosk) | Mycroft wake-word plugin for [Vosk](https://alphacephei.com/vosk/) | Apache-2.0 (model: see model card) | Stable |
| [ovos-ww-plugin-precise-onnx](#ovos-ww-plugin-precise-onnx) | The first `hey_mycroft` engine in the `mycroft.conf` of the prerelease channel: a Precise wake-word model exported to ONNX. | Apache-2.0 | Beta |
| [ovos-ww-plugin-wakewordlab](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakewordlab) | Compact (~240 KB) neural wake-word models, selected by name. The plugin does not use the Silero VAD filter of the library. **Not on PyPI**, install from source. It needs Python 3.12 or older. | Apache-2.0 (the `wakewordlab` library it installs allows non-commercial use only) | Alpha |
| [ovos-ww-plugin-efficientword-net](https://github.com/OpenVoiceOS/ovos-ww-plugin-efficientword-net) | Few-shot detection with EfficientWord-Net: give it 4 or more recordings of the wake word, with no training. | Apache-2.0 | Alpha |
| [ovos-ww-plugin-local-wake](https://github.com/OpenVoiceOS/ovos-ww-plugin-local-wake) | Few-shot detection with local-wake: give it 3 or 4 recordings of the wake word, with no training. | MIT | Alpha |
| [ovos-ww-plugin-microwakeword](https://github.com/OpenVoiceOS/ovos-ww-plugin-microwakeword) | Runs [microWakeWord](https://github.com/kahrendt/microWakeWord) streaming TFLite models (the ESPHome wake-word engine), `hey_mycroft` included. On PyPI as an alpha. | Apache-2.0 | Alpha |
| [ovos-ww-plugin-wakeforge](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge) | Runs [ready WakeForge models](#ready-wakeforge-models), zero-shot wake words typed as IPA phones (`ovos-ww-plugin-wakeforge-zeroshot`), and custom models trained with [wakeforge](https://github.com/TigreGotico/wakeforge). A fallback for `hey_mycroft` in the `mycroft.conf` of the prerelease channel. | Apache-2.0 | Alpha |
| ovos-ww-plugin-server | Remote wake-word detection: streams audio to an `ovos-ww-server` instance (offload detection from a thin satellite). **Not available**: not on PyPI, and both repositories are private. | Apache-2.0 | Unpublished |

--8<-- "snippets/maturity-disclaimer.md"

## ovos-ww-plugin-precise-lite

- **GitHub**: [OpenVoiceOS/ovos-ww-plugin-precise-lite](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-lite). Warning: archived.


- **Description**: Trained Precise wake-word model exported to TFLite. The `mycroft.conf` of the prerelease channel does not use it.

### Example Configuration

The `mycroft.conf` of the stable and testing channels names this engine first for `hey_mycroft`.

```jsonc
"hotwords": {
  "hey_mycroft": {
    "module": "ovos-ww-plugin-precise-lite",
    "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.tflite",
    "expected_duration": 3,
    "trigger_level": 3,
    "sensitivity": 0.5,
    "listen": true
  }
}
```

---

## ovos-ww-plugin-openWakeWord

- **GitHub**: [OpenVoiceOS/ovos-ww-plugin-openWakeWord](https://github.com/OpenVoiceOS/ovos-ww-plugin-openWakeWord)


- **Description**: Wake-word detection using the open-source openWakeWord neural models.

The `module` name is all lowercase: `ovos-ww-plugin-openwakeword`.

On Python 3.11 and older, run `pip install ovos-ww-plugin-openwakeword`. On Python 3.12 and
newer, that command does not install `openwakeword`, and the plugin does not load. Run these two
commands:

```bash
pip install --no-deps "openwakeword>=0.5.0,<1"
pip install "ovos-ww-plugin-openwakeword[onnx]"
```

### Example Configuration

```jsonc
"listener": {
  "wake_word": "hey_jarvis"
},
"hotwords": {
  "hey_jarvis": {
    "module": "ovos-ww-plugin-openwakeword",
    "threshold": 0.5,
    "listen": true
  }
}
```

The entry name selects the pre-trained openWakeWord model. If no pre-trained model has that name,
the plugin loads the whole pre-trained set. To use your own model, set `models` to a list of model
file paths. A higher `threshold` gives fewer false activations. The plugin ignores the `model` and
`sensitivity` keys.

---

## ovos-ww-plugin-vosk

- **GitHub**: [OpenVoiceOS/ovos-ww-plugin-vosk](https://github.com/OpenVoiceOS/ovos-ww-plugin-vosk)


- **Description**: Mycroft wake-word plugin for [Vosk](https://alphacephei.com/vosk/)

### Example Configuration

```jsonc
  "listener": {
    "wake_word": "hey_computer"
  },
  "hotwords": {
    "hey_computer": {
        "module": "ovos-ww-plugin-vosk",
        "listen": true
    }
  }

```

`hey_computer` is a custom wake word example. In the shipped configuration, Vosk is a fallback
engine for `hey_mycroft`, not the first one.

The plugin reads these keys from the `hotwords` entry:

| Key | Default | Function |
|---|---|---|
| `samples` | the entry name, with spaces | Phrases that count as the wake word |
| `rule` | `equals` | How the plugin compares the transcript with a sample: `equals`, `contains`, `starts`, `ends`, `fuzzy`, `token_set_ratio`, `token_sort_ratio`, `partial_token_set_ratio` or `partial_token_sort_ratio` |
| `threshold` | `0.75` | Lowest score that fires the wake word. The first four rules give a score of 0 or 1 |
| `lang` | the `lang` of the configuration | Selects the Vosk model |
| `model` | the model that the plugin lists for the language of `lang` | Path or URL of a Vosk model |
| `full_vocab` | `false` | Lets the recognizer use its full vocabulary and not only the samples |
| `time_between_checks` | `1.0` | Seconds of audio between two checks |
| `window_seconds` | `2.0` | Seconds of audio in each check |

!!! warning "Alpha channel only"
    Only the prerelease channel of the plugin reads `window_seconds` and counts
    `time_between_checks` in seconds of audio. The stable plugin counts 0.2 seconds for each audio
    chunk that the listener sends.

---

## ovos-ww-plugin-precise-onnx

- **GitHub**: [OpenVoiceOS/ovos-ww-plugin-precise-onnx](https://github.com/OpenVoiceOS/ovos-ww-plugin-precise-onnx)


- **Description**: Runs Precise wake-word models exported to ONNX. On the alpha channel, the bundled `mycroft.conf` uses it as the first engine for `hey_mycroft`.

### Default Configuration

```jsonc
"listener": {
  "wake_word": "hey_mycroft"
},
"hotwords": {
  "hey_mycroft": {
    "module": "ovos-ww-plugin-precise-onnx",
    "model": "https://github.com/OpenVoiceOS/precise-lite-models/raw/master/wakewords/en/hey_mycroft.onnx",
    "trigger_level": 3,
    "sensitivity": 0.5,
    "listen": true,
    "fallback_ww": "hey_mycroft_wakehubert_streaming"
   }
}

```

!!! tip "Wake word samples"
    The listener can save wake-word audio to local disk (`listener.record_wake_words`, off by
    default). See [Privacy & Security](privacy-security.md#wake-word-and-stt-sample-capture).

!!! warning "Alpha channel only"
    The listener can also send the audio of each detection to a server. It uploads to every URL
    in `open_data.ww_urls`, also when `record_wake_words` is off. The shipped configuration has no
    URL, so no wake-word audio leaves the device until you add one.

---

## Ready WakeForge models

`ovos-ww-plugin-wakeforge` runs ready wake-word models with no training.

!!! warning "Alpha channel only"
    The `wakehubert_<word>` ready models and the zero-shot engine are in the prerelease channel
    of the plugin only. Install it with `pip install -U --pre ovos-ww-plugin-wakeforge`. The plugin
    downloads a model from Hugging Face the first time it uses it.

To use a ready model, set `model` to its name:

```jsonc
"listener": {
  "wake_word": "hey_jarvis"
},
"hotwords": {
  "hey_jarvis": {
    "module": "ovos-ww-plugin-wakeforge",
    "model": "wakehubert_hey_jarvis",
    "listen": true
  }
}
```

The ready models cover English, German, Spanish, Italian and Dutch. A model name has the form
`wakehubert_<word>`, for example `wakehubert_hey_jarvis`.

The [model card](https://huggingface.co/OpenVoiceOS/wakehubert-wakewords) lists every model name.
It gives the default threshold of each model. It also gives the measured recall and the false
activations per hour of each model except `wakehubert_computer`. A model named
`wakehubert_<word>_streaming` runs the featurizer in streaming mode and uses less CPU. The
`models.json` file of the
[model repository](https://huggingface.co/OpenVoiceOS/wakehubert-wakewords), at the revision that
the plugin pins, lists which models have a streaming version.

### Wake words from IPA phones

`ovos-ww-plugin-wakeforge-zeroshot` detects a wake word from its IPA phones. It needs no
recordings and no trained model. Get the phones with eSpeak NG:

```bash
espeak-ng -q --ipa -v en-us "hey jarvis"
```

eSpeak NG prints `hˈeɪ dʒˈɑːɹvɪs`. You can paste that output as it is. The plugin drops the
stress marks, and spaces between phones are optional. Put the phones in the `ipa` key:

```jsonc
"listener": {
  "wake_word": "hey_jarvis"
},
"hotwords": {
  "hey_jarvis": {
    "module": "ovos-ww-plugin-wakeforge-zeroshot",
    "ipa": "h eɪ dʒ ɑːɹ v ɪ s",
    "listen": true
  }
}
```

Use a phrase of six phones or more, ideally two words. Short single words are unreliable.
For a short word, use a ready model or train one with
[wakeforge](https://github.com/TigreGotico/wakeforge). The
[plugin README](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge#readme) lists the main
configuration keys. The
[configuration page](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge/blob/dev/docs/configuration.md)
lists all the keys of the ready-model engine. The
[zero-shot page](https://github.com/OpenVoiceOS/ovos-ww-plugin-wakeforge/blob/dev/docs/zero-shot.md)
lists the keys of the zero-shot engine.

---

---
**Read next:** [STT Plugins](stt-plugins.md)
**Related:** [Wake-word Plugin Development](wake-word-plugin-development.md) · [Wake-word Verifiers](ww-verifier.md) · [Wyoming Wake-word Bridge](wyoming-wakeword-bridge.md) · [Bus Events](bus-events.md) · [VAD Plugins](vad-plugins.md) · [Choosing Plugins](choosing-plugins.md) · [Precise Wake-word Engine Goes ONNX!](https://blog.openvoiceos.org/posts/2025-11-03-precise-onnx)
