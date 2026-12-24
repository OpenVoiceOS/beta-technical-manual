# Audio Transformers

<!-- agent-hint
covers: the audio transformer chain, its configuration, the GGWave, SpeechBrain and band-pass plugins, and how to write an audio transformer
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/service.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/voice_loop.py, OpenVoiceOS/ovos-audio-transformer-plugin-ggwave:ovos_audio_transformer_plugin_ggwave/__init__.py, OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect:ovos_audio_transformer_plugin_speechbrain_langdetect/__init__.py, OpenVoiceOS/ovos-audio-transformer-plugin-bandpass:ovos_bandpass_transformer/__init__.py, OpenVoiceOS/ovos-skill-ggwave:ovos_skill_ggwave/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    Audio transformers clean up and inspect the sound from your microphone *before* the assistant tries to turn it into words. Like a sound engineer adjusting a recording, they can do things such as reduce background noise or detect which language is being spoken, which helps the assistant understand you more reliably. See [Transformer Plugins](transformer-plugins.md) for the wider family and the [Glossary](glossary.md) for unfamiliar terms.

??? info "📐 Formal specification"
    Audio transformers are the **`audio` chain** of **[OVOS-TRANSFORM-1 — Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) §3.1** (a formal [architecture spec](architecture-specs.md)). The spec's pre-STT injection point takes a raw audio chunk, an optional `lang`, an audio-format metadata object (sample rate, width, channels) and `Message.context`. It returns the same four parts. This is the natural place to set `session.detected_lang` from acoustic features (§7.1). A transformer that changes the audio's physical format **MUST** update the metadata to match. **Ordering:** the spec runs the chain by **ascending** `priority` (lowest first). The method in `ovos-plugin-manager` is simpler than the spec tuple: `transform(audio_data)` returns `(audio_data, context)`.

**Audio Transformers** in OpenVoiceOS (OVOS) are plugins designed to process raw audio input before it reaches the [Speech-to-Text](stt-plugins.md) ([STT](stt-plugins.md)) engine. They enable functions such as noise reduction, language detection, and data transmission over sound.

---

## Processing Flow

The typical audio processing pipeline in OVOS is as follows:

1. **Audio Capture**: Microphone captures raw audio input.


2. **Audio Transformation**: Audio Transformers preprocess the raw audio.


3. **Speech-to-Text (STT)**: Transformed audio is converted into text.


4. **Intent Recognition**: Text is analyzed to determine user intent.

Audio Transformers operate in step 2, allowing for enhancements and modifications to the audio signal before transcription.

They run inside the [listener](speech-service.md) ([ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener)), driven by the voice loop. As audio is captured, the loop feeds chunks to each loaded transformer (`feed_audio`/`feed_hotword`/`feed_speech` populate internal buffers). Just before STT, the service calls each transformer's `transform(audio_data)`, which returns `(audio_data, context)`. Any returned context is merged into the context of the `ovos.utterance.handle` message (legacy name: `recognizer_loop:utterance`). The `priority` of each transformer sets the order (see [Priority](#priority)). The listener finds the installed plugins through [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

With the stable `ovos-dinkum-listener` 0.5.0, `transform()` receives only the one microphone chunk that follows the end of the command, and the listener discards the changed audio.

!!! warning "Alpha channel only"
    Changed audio reaches STT with `ovos-dinkum-listener` 0.11.4a1 or later:

    ```bash
    pip install -U --pre "ovos-dinkum-listener>=0.11.4a1"
    ```

    Only an STT plugin that does not stream transcribes the changed audio. A plugin built on the `StreamingSTT` class transcribes its own stream and does not read the changed audio. The listener gives the language in `stt_lang` to both types of STT plugin. A streaming plugin gets it only after the end of the command, and its stream starts in the configured language.

!!! warning "Alpha channel only"
    The [STT server](stt-server.md) (`ovos-stt-http-server` 0.25.1a3 or later) and the [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) audio binary protocol (`hivemind-audio-binary-protocol` 2.2.0a1 or later) also run this chain. They call only `feed_speech_utterance()` and `transform()` on complete audio. A plugin that works on microphone chunks, such as GGWave, does nothing there.

---

## Configuration

To enable Audio Transformers, add them to your `mycroft.conf` under the `audio_transformers` section:

```jsonc
"audio_transformers": {
  "plugin_name": {
    // plugin-specific configuration
  }
}

```

Replace `"plugin_name"` with the identifier of the desired plugin and provide any necessary configuration parameters.

The place of the section depends on the listener release. The stable `ovos-dinkum-listener` 0.5.0 loads only the plugins that have a block in `listener.audio_transformers`. The plugins then read their settings from the top-level `audio_transformers` section. With this release, put the plugin block in both sections.

!!! warning "Alpha channel only"
    With `ovos-dinkum-listener` 0.10.1a1 or later, put the section at the top level of the file, as in the example. The listener ignores a `listener.audio_transformers` block without a warning.

---

## Available Audio [Transformer](transformer-plugins.md) Plugins

### **OVOS GGWave Audio Transformer**

* **Purpose**: Enables data transmission over sound using audio QR codes.


* **Features**:


    * Transmit data such as Wi-Fi credentials, URLs, or commands via sound.


    * Integrates with the [ovos-skill-ggwave](https://github.com/OpenVoiceOS/ovos-skill-ggwave) for voice-controlled activation.

The skill enables the listener by voice, but it cannot disable it by voice. The skill waits for `ggwave.enabled`, and the plugin emits `ovos.ggwave.enabled`. To disable the listener, send `ovos.ggwave.disable` on the bus.


* **Installation**:

```bash
  pip install -U --pre ovos-audio-transformer-plugin-ggwave

```

* **Configuration Example**:

```jsonc
  "audio_transformers": {
    "ovos-audio-transformer-plugin-ggwave": {
      "start_enabled": false,
      "listen_timeout": 300
    }
  }

```

!!! danger "An enabled listener obeys any sound"
    While the listener is enabled, a sound that the microphone hears can do these things:

    - inject an utterance (`UTT:`) or make the device speak (`SPEAK:`)
    - send any bus message (`BUS:`, `JSON:`)
    - ask `ovos-core` to install a skill (`GHS:`), or to install or remove a Python package (`PIP:`, `RMPIP:`)
    - join a Wi-Fi network (`SSID:`, `PSWD:`)

    The plugin does not ask for confirmation. `start_enabled: true` enables the listener at start, with no timeout. If no `ovos.ggwave.enable` message follows, it stays enabled until `ovos.ggwave.disable`. `ovos-core` runs the install and remove commands only when `skills.installer.allow_pip` is `true` (see the [security model](security-model.md)). The Wi-Fi commands need [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager).

The plugin uses these bus topics:

| Topic | Direction | Data |
|-------|-----------|------|
| `ovos.ggwave.enable` | to the plugin | none required |
| `ovos.ggwave.disable` | to the plugin | none |
| `ovos.ggwave.enabled` | from the plugin | none |
| `ovos.ggwave.disabled` | from the plugin | none |

!!! warning "Alpha channel only"
    The `listen_timeout` key and the `timeout` field need `ovos-audio-transformer-plugin-ggwave` 1.1.0a1 or later. The stable release 0.0.5 has no timeout. It also requires `ovos-plugin-manager<2.0.0`, which is too old for a prerelease listener.

    A `listen_timeout` key (seconds, default `300`) auto-disables the listener after it has
    been enabled over the bus with `ovos.ggwave.enable`, so a stray or forgotten enable does
    not leave data-over-sound listening on forever. Set it to `0` or negative to listen
    indefinitely once enabled. It has no effect on `start_enabled`: enabling the listener via
    config is an explicit operator decision to run always-on, and does not arm the timer.
    A later `ovos.ggwave.enable` message does arm the timer, also with `start_enabled: true`.
    The plugin then disables the listener at the end of that timeout.

    The `ovos.ggwave.enable` message accepts an optional `timeout` field in seconds. The plugin limits it to `listen_timeout`. After a timeout, the plugin emits `ovos.ggwave.disabled`.

For more information, visit the [GitHub repository](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-ggwave).

### **OVOS SpeechBrain Language Detection Transformer**

* **Purpose**: Automatically detects the language of spoken input, so that the STT plugin transcribes in that language.


* **Features**:


    * Subclasses `AudioLanguageDetector`, so its `transform` attaches `stt_lang` and `lang_probability` to the message context for downstream language routing.


    * Uses SpeechBrain models for language identification.


    * Adds multilingual support: the listener gives the detected language to the STT plugin when its base language matches an entry of `secondary_langs` and differs from the base language of `lang`. In all other cases, the STT plugin gets `lang`.

!!! warning "Configure two or more languages"
    The plugin needs `lang` and at least one different language in `secondary_langs`. `secondary_langs` is empty by default. With one language, the plugin puts a wrong value in `stt_lang` and the listener stops on the first command ([issue #33](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect/issues/33)).


* **Installation**:

```bash
  pip install -U --pre ovos-audio-transformer-plugin-speechbrain-langdetect

```

The stable release 0.0.1 requires `ovos-plugin-manager<3.0.0`, which excludes the 3.x releases of the plugin manager.

* **Configuration Example**:

```jsonc
  "audio_transformers": {
    "ovos-audio-transformer-plugin-speechbrain-langdetect": {}
  }

```

The plugin reads these keys:

| Key | Default | Meaning |
|-----|---------|---------|
| `model` | `speechbrain/lang-id-commonlanguage_ecapa` | SpeechBrain language identification model. It must give the same labels as the default model. |
| `use_cuda` | `false` | Run the model on a CUDA GPU. |

For more information, visit the [GitHub repository](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-speechbrain-langdetect).

### **OVOS Band-pass Audio Transformer**

* **Purpose**: Attenuates energy outside a configurable pass-band on the captured speech audio before STT, removing non-phonetic noise (low-frequency rumble, high-frequency hiss) without touching the speech formants.


* **Features**:


    * Defaults to the 300–3400 Hz telephone speech band.


    * Configurable Butterworth filter order and sample rate. The upper band edge is clamped below Nyquist, so a `high_hz` that is too high for the sample rate does not cause a failure. `low_hz` must be below half the sample rate.

In practice this reduces the STT engine's sensitivity to out-of-band noise (traffic, fans,
hum) that falls outside the speech band, at the cost of also discarding whatever spectral
content of the voice itself sits outside that range.

The audio chain applies this filter two times to each utterance. The roll-off is thus steeper than one pass of the configured `order`.

* **Installation**:

```bash
  pip install -U --pre ovos-audio-transformer-plugin-bandpass

```

The stable release 0.0.1 requires `ovos-plugin-manager<3.0.0`, which excludes the 3.x releases of the plugin manager.

* **Configuration Example**:

```jsonc
  "audio_transformers": {
    "ovos-audio-transformer-plugin-bandpass": {
      "low_hz": 300,
      "high_hz": 3400,
      "order": 4,
      "sample_rate": 16000
    }
  }

```

For more information, visit the [GitHub repository](https://github.com/OpenVoiceOS/ovos-audio-transformer-plugin-bandpass).

---

## Writing your own Audio Transformer

Subclass `AudioTransformer` (`ovos_plugin_manager.templates.transformers`) and
override `transform(audio_data) -> Tuple[bytes, dict]`. Register the class under the
`opm.transformer.audio` entry-point group.

Just before STT, the service calls `feed_speech_utterance()`, which calls
`on_speech_end()`. Then it calls `transform()` on the result. Both methods can change
the audio. With the stable `ovos-dinkum-listener` 0.5.0, this audio is one microphone
chunk, and the listener discards the change.

!!! warning "Alpha channel only"
    With `ovos-dinkum-listener` 0.11.4a1 or later, this audio is the full utterance. An STT plugin that does not stream transcribes the changed audio.

The optional hooks `on_audio`, `on_hotword` and `on_speech` receive single microphone
chunks. The base class writes what they return to the plugin's own buffers. They do not
change the audio that STT receives. Override only the methods that you need.

This class allows you to process raw audio chunks at various stages before the Speech-to-Text (STT) engine processes the audio.

For packaging and tests, see [Writing a Transformer Plugin](transformer-plugin-development.md).

### Base Class Overview

Your custom transformer should subclass:

```python
from ovos_plugin_manager.templates.transformers import AudioTransformer

class MyCustomAudioTransformer(AudioTransformer):
    def __init__(self, name="my-custom-audio-transformer", priority=10, config=None):
        super().__init__(name, priority, config)

    def on_audio(self, audio_data):
        # Process non-speech audio chunks (e.g., noise)
        return audio_data

    def on_hotword(self, audio_data):
        # Process the one chunk in which a hotword or wake word was found
        return audio_data

    def on_speech(self, audio_data):
        # Process speech audio chunks during recording (not full utterance)
        return audio_data

    def on_speech_end(self, audio_data):
        # Process full speech utterance audio chunk
        return audio_data

    def transform(self, audio_data):
        # Optionally perform final transformation before STT stage
        # Return a tuple (audio, context); the context dictionary can be empty
        return audio_data, {}

```

### Lifecycle & Methods

* **Initialization**: Do the setup in `__init__`, after `super().__init__()`. To subscribe to bus topics, override `bind(bus)` and call `super().bind(bus)` first. The service calls `bind()` only when it has a messagebus. The loader does not call `initialize()`.


* **Audio Feed Handlers**:


      * `on_audio`: Handle background or non-speech chunks.


      * `on_hotword`: Handle wakeword/hotword chunks.


      * `on_speech`: Handle speech chunks during recording.


      * `on_speech_end`: Handle full utterance audio.


* **Final Transformation**:


      * `transform`: Return a tuple of the final audio and a dictionary of context. The dictionary can be empty. The listener puts it in the context of the `ovos.utterance.handle` message (legacy name: `recognizer_loop:utterance`).


* **Reset**: `reset()` clears the three audio buffers, but no service calls it. A plugin that reads `noise_feed`, `hotword_feed` or `speech_feed` must call `self.reset()` itself, for example at the end of `transform()`. At 16 kHz, 16-bit mono, the noise and hotword buffers keep the last 3 seconds at most. The speech buffer keeps the last 10 seconds at most.

### Priority

The default priority is 50. The stable `ovos-dinkum-listener` 0.5.0 runs the highest
`priority` first. With this release, pick a high priority for early-stage cleanup
(noise reduction) that later transformers should see.

!!! warning "Alpha channel only"
    With `ovos-dinkum-listener` 0.8.1a1 or later, transformers run in **ascending priority** order (lower `priority` first). Pick a low priority for early-stage cleanup, and a high priority for anything that should run last.

The GGWave, SpeechBrain and band-pass plugins use priority 10. The order of equal
priorities is not specified. To disable one plugin, set `"active": false` in its block.

!!! warning "Alpha channel only"
    To set the order, add an `order` list of plugin names to `audio_transformers`. Only the listed plugins run. See [the config rules](transformer-plugins.md#config-shape-the-six-chained-types).

The stable `ovos-dinkum-listener` 0.5.0 reads no `order` list. See
[Migrating Audio-Transformer Priority Values](migration-audio-transformer-order.md).

### Plugin Registration

A full `pyproject.toml` for a standalone plugin package:

```toml
[project]
name = "ovos-audio-transformer-mycustom"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.transformer.audio"]
"my-custom-audio-transformer" = "my_module:MyCustomAudioTransformer"
```

An `opm.transformer.audio.config` group is also available, for a dict of config
metadata an installer or GUI can read. It is optional. Add it once the plugin has
settings worth advertising. The legacy alias `neon.plugin.audio` is still recognized
for the entry-point group by the plugin loader. Plugins you write must use
`opm.transformer.audio`, as the GGWave and SpeechBrain transformers above do.

### Configuration Example

Add your transformer to `mycroft.conf`:

```jsonc
"audio_transformers": {
  "my-custom-audio-transformer": {
    // plugin-specific config options here
  }
}

```

### Test it without OVOS

`AudioTransformer` subclasses are plain classes, so a unit test needs no bus. Pass an
explicit `config` though: when it is omitted, the base `__init__` reads the plugin's section
from the `Configuration()` singleton, which touches the on-disk config layers:

```python
from my_module import MyCustomAudioTransformer

transformer = MyCustomAudioTransformer(config={"sample_rate": 16000})
audio_data, context = transformer.transform(b"\x00\x01")
assert audio_data == b"\x00\x01"
```

### Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.audio_transformers import find_audio_transformer_plugins

print(find_audio_transformer_plugins())
# {'my-custom-audio-transformer': <class 'my_module.MyCustomAudioTransformer'>}
```

### Checklist before you publish

1. `transform()` accepts `audio_data` and returns `(audio_data, context)`.
2. `__init__` hardcodes the plugin `name` and forwards `name`, `priority`, `config`
   to `super().__init__()`.
3. The entry-point group in `pyproject.toml` is `opm.transformer.audio`.
4. A unit test calls `transform()` directly, with no OVOS services running.
5. `find_audio_transformer_plugins()` discovers the installed plugin under the
   expected name.

---
**Read next:** [TTS Transformers](tts-transformers.md)
**Related:** [Dialog Transformers](dialog-transformers.md) · [TTS Plugins](tts-plugins.md) · [STT Plugins](stt-plugins.md)

