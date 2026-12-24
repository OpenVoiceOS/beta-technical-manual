# Writing a TTS Plugin

<!-- agent-hint
covers: writing a TTS plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/tts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-audio:ovos_audio/service.py, OpenVoiceOS/ovos-tts-plugin-mimic:ovos_tts_plugin_mimic/__init__.py, OpenVoiceOS/ovos-tts-plugin-polly:ovos_tts_plugin_polly/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/tts-plugin-development.md
see: tts-plugins.md
-->

!!! abstract "In a nutshell"
    A tutorial for building your own TTS plugin: the `TTS` base class, the
    `StreamingTTS` variant, the entry point that makes a plugin installable, and how to test
    it. Looking for a plugin to use instead of writing one? Go to [TTS Plugins](tts-plugins.md).

## Writing your own TTS plugin

### TTS

All OVOS TTS plugins define a class based on the `TTS` base class from
[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager).
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) loads the plugin and plays its output.
For the rules on the output file, see the audio format contract on [TTS Plugins](tts-plugins.md).

The base class marks two members abstract: `get_tts()` and `available_languages`. A plugin must
implement both, so the minimal example below includes `available_languages` from the start.

```python
from typing import Set
from ovos_utils import classproperty
from ovos_plugin_manager.templates.tts import TTS

class MyTTSPlugin(TTS):
    def get_tts(self, sentence: str, wav_file: str, lang: str = None,
                voice: str = None):
        # Synthesize `sentence` and write the audio to `wav_file`
        [...]
        # Return the output path and the phonemes: a space-separated string of
        # "phoneme:duration" pairs, or None. viseme() converts them for lip-sync.
        return wav_file, None

    @classproperty
    def available_languages(cls) -> Set[str]:
        # Languages this plugin can synthesize, as a set of language codes
        return {"en-us"}

```

The base class declares `available_languages` as a `classproperty` (from `ovos_utils`), so it
can be read from the class or from an instance. It tells OVOS which languages the plugin supports
in its current state (for example, only the languages whose voice files are installed).
`ovos-audio` sends this set in the response to the `ovos.languages.tts` bus message.
[`ovos-tts-server`](https://github.com/OpenVoiceOS/ovos-tts-server) reports it too.

The language-to-plugin map that user interfaces use to offer plugins does not come from this
property. It comes from the `opm.tts.config` entry point (see below). Register a configuration
for each language that the plugin supports.

Do not skip `available_languages`. The base implementation has a docstring and no `return`, so
it evaluates to `None`, not to an empty set. A test such as `lang in tts.available_languages`
then raises `TypeError`.

### Entry point

To make the class detectable as a TTS plugin, the package needs to provide an entry point under the `opm.tts` namespace. To expose your sample configurations (the `MyTTSConfig` dict below) for UI discovery, register them under `opm.tts.config`:

The smallest package has this layout:

```text
ovos-tts-plugin-example/
├── pyproject.toml
└── my_tts/
    └── __init__.py
```

The `pyproject.toml` declares the package and its two entry-point groups. Put a key that
contains a dot in quotes. Without quotes, TOML reads `example_tts.config` as a nested table
and the build fails:

```toml
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "ovos-tts-plugin-example"
version = "0.1.0"
dependencies = ["ovos-plugin-manager"]

[project.entry-points."opm.tts"]
example_tts = "my_tts:MyTTSPlugin"

[project.entry-points."opm.tts.config"]
"example_tts.config" = "my_tts:MyTTSConfig"
```

> **Backward Compatibility**: `ovos-plugin-manager` still supports legacy `mycroft.plugin.tts` entry points, but new plugins should use the `opm.*` namespace.

### Standalone Usage

You can use TTS plugins independently of the full OVOS stack.

This example uses
[ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic). The plugin needs
the `mimic` binary, which `pip` does not install. The plugin README tells you how to get it. To
use a `mimic` binary that is not on the `PATH`, set the `binary` config key.

!!! warning "Alpha channel only"
    Install a prerelease: `pip install -U --pre ovos-tts-plugin-mimic`. The stable `0.3.0` requires
    `ovos-plugin-manager<1.0.0`.

```python
from ovos_plugin_manager.tts import find_tts_plugins

# Find and load the plugin
plugins = find_tts_plugins()
tts_class = plugins["ovos-tts-plugin-mimic"]

# Initialize (config only — lang is passed inside the config dict)
tts = tts_class(config={"lang": "en-US"})

# Generate audio
wav_file = "hello.wav"
tts.get_tts("Hello world", wav_file)
print(f"Audio saved to {wav_file}")

```

### TTSValidator

`TTSValidator` is the class OVOS uses to check that a TTS engine is installed and usable before
it starts speaking. `TTS.__init__` creates a default `TTSValidator(self)` when a plugin does not
pass one in. `OVOSTTSFactory.create()` calls `tts.validator.validate()` right after building the
plugin instance, which runs, in order:

1. `validate_dependencies()`
2. `validate_instance()`
3. `validate_filename()`
4. `validate_lang()`
5. `validate_connection()`

In the base class every one of those methods is a no-op. A new plugin does not need to write a
`TTSValidator` at all. The default passes automatically. Write one only if the plugin needs a
real startup check, for example confirming a binary is on `PATH` or that a cloud endpoint
answers, and raise inside the relevant `validate_*` method to fail fast with a clear error
instead of failing later on the first `get_tts()` call.

```python
from ovos_plugin_manager.templates.tts import TTS, TTSValidator

class MyTTSValidator(TTSValidator):
    def validate_dependencies(self):
        # Raise if a required binary or library is missing
        pass

    def validate_connection(self):
        # Raise if the backend (local process or remote server) is unreachable
        pass

class MyTTSPlugin(TTS):
    def __init__(self, config=None):
        super().__init__(config=config, validator=MyTTSValidator(self))
```

See [OVOS Plugin Manager: Writing a Plugin](plugin-manager.md#writing-a-plugin) for how
registration and the `opm.tts` entry point fit together at load time: `find_tts_plugins()`
scans the `opm.tts` group and `load_tts_plugin(name)` returns one class from it.

### Config plumbing

The `"tts": {"module": "...", "ovos-tts-plugin-x": {...}}` block in `mycroft.conf` reaches the
plugin instance through `OVOSTTSFactory.create()`:

1. `get_tts_config(config)` calls `get_plugin_config(config, "tts", module)`.
2. `get_plugin_config` reads `config["tts"]["ovos-tts-plugin-x"]` (the module-specific block) and
   fills in the top-level `tts` keys, such as `lang`, that the module block does not already set.
   It skips keys whose value is an object.
3. `OVOSTTSFactory.create()` passes the merged dict to the plugin class as `clazz(config=tts_config)`.
4. `TTS.__init__` stores it as `self.config`.

So a setting reaches the plugin if it is under `tts.<module-name>`, or is a shared key under
`tts` whose value is not an object. The top-level `lang` also reaches the plugin when neither of
these sets `lang`. The plugin reads each value with `self.config.get("my_setting")`. See
[Plugin Types Reference: get_plugin_config](plugin-types-reference.md#get_plugin_config) for the
precedence rules.

### Plugin Template

!!! note
    SSML: experimental, engine-dependent. See [SSML](ssml.md). Most plugins declare no
    `ssml_tags` and OVOS strips all SSML before synthesis.

```python
from ovos_utils import classproperty
from ovos_plugin_manager.templates.tts import TTS

class MyTTSPlugin(TTS):
    def __init__(self, config=None):
        # Output format, and the SSML tags this engine GENUINELY handles.
        # Most engines support none — leave ssml_tags empty/omitted (the
        # default) and OVOS strips all SSML before get_tts() runs. Only list
        # a tag here if your engine actually understands it; listed tags are
        # passed through to get_tts() (optionally rewritten via modify_tag()).
        # Full SSML tag set an engine COULD support, for reference:
        #   ["speak", "s", "w", "voice", "prosody", "say-as", "break", "sub", "phoneme"]
        super().__init__(config=config, audio_ext="wav")
        
        # Read plugin-specific settings from config
        self.voice = self.config.get("voice", "default")

    def get_tts(self, sentence, wav_file, lang=None, voice=None):
        """Generate audio data and save to wav_file."""
        # Implement your synthesis logic here
        # self.my_engine.synthesize(sentence, output_path=wav_file)
        
        # Return the file path and the "phoneme:duration" string for lip-sync, or None
        return wav_file, None

    @classproperty
    def available_languages(cls):
        """Return languages supported by this TTS implementation."""
        return {"en-us", "es-es", "pt-pt"}

# Sample valid configurations for plugin discovery
MyTTSConfig = {
    lang: [{"lang": lang,
            "display_name": f"MyTTS ({lang})",
            "priority": 50,
            "offline": True}]
    for lang in ["en-us", "es-es", "pt-pt"]
}

```

### Reducing time to first audio

Two different mechanisms both get audio to the user faster. They are often both called
"streaming", so the manual names them apart:

```mermaid
flowchart TD
    subgraph Chunking["Sentence chunking (queued playback)"]
        A1[Long reply] --> A2["preprocess_sentence<br/>splits into sentences"]
        A2 --> A3["get_tts() per sentence"]
        A3 --> A4["First sentence plays<br/>while rest synthesizes"]
    end
    subgraph Streaming["Real streaming - pre-alpha"]
        B1[sentence] --> B2["stream_tts() yields<br/>audio chunks"]
        B2 --> B3{"tts.enable_streaming?"}
        B3 -->|true| B4["ovos-audio plays<br/>chunks as they arrive"]
        B3 -->|false| B5["Write full wav_file,<br/>then play: queued path"]
    end
```

*Diagram:* The chunking flow starts at a long reply and ends with the first sentence playing while the rest synthesizes, and the streaming flow starts at a sentence and branches on tts.enable_streaming between chunk playback in ovos-audio and the queued full-wav path.

**Sentence chunking ("fake streaming").** Long replies are split into sentences before
synthesis, so the first sentence plays while the rest still synthesizes. This works with
every TTS plugin on the queued playback path that keeps the base `preprocess_sentence`. The
chunking happens before the engine runs. A `StreamingTTS` plugin with `enable_streaming` set
does not split the reply. Chunking is opt-in:
set `"sentence_tokenize": true` in the plugin's config block (`TTS.preprocess_sentence`
splits with `quebra_frases`). This is the mechanism to reach for in practice.

**Real streaming.** The engine itself emits audio chunks while it synthesizes, through the
`StreamingTTS` base class below.

!!! warning "Maturity: real streaming is pre-alpha"
    `StreamingTTS` is a proof-of-concept. Almost no TTS plugin implements it, and playback
    of streamed chunks is gated behind `tts.enable_streaming`. Use sentence chunking unless
    you are experimenting. See the [Maturity Scale](maturity.md).

Individual plugins may also expose their own latency settings (smaller models, lower
quality modes, caching). Check the plugin's own config table on the [TTS Plugins
Reference](tts-plugins-reference.md) page: anything that shortens synthesis shortens time
to first audio.

### Streaming support

Most engines synthesize the whole sentence before returning, which is what `get_tts()` above
does. A small number of backends can emit audio incrementally, and the template has a second
base class for that case: `StreamingTTS` (also in `ovos_plugin_manager.templates.tts`).

```python
from typing import AsyncIterable
from ovos_utils import classproperty
from ovos_plugin_manager.templates.tts import StreamingTTS

class MyStreamingTTS(StreamingTTS):
    async def stream_tts(self, sentence: str, **kwargs) -> AsyncIterable[bytes]:
        """yield chunks of TTS audio as they become available"""
        async for chunk in self._backend_stream(sentence):
            yield chunk

    @classproperty
    def available_languages(cls):
        return {"en-us"}
```

`StreamingTTS` subclasses `TTS`, so it still needs `available_languages`, and it still answers
`get_tts(sentence, wav_file)` for callers that only want a finished file. The base class wraps
`stream_tts()` in an event loop and writes every chunk to `wav_file` before returning. Besides
`available_languages`, a plugin must implement `stream_tts()`. It is an `async` generator that
yields the audio as bytes, chunk by chunk.

All the chunks together must be one complete audio file in the format that `audio_ext` names
(default `wav`). The base class adds no header. It writes the chunks to the file and sends them
to the player as they are. For raw PCM, yield a WAV header first. For a different format, pass
`audio_ext` to `super().__init__()`, as
[ovos-tts-plugin-edge-tts](https://github.com/OpenVoiceOS/ovos-tts-plugin-edge-tts) does with
`mp3`.

!!! warning "Alpha channel only"
    A prerelease of
    [ovos-tts-plugin-polly](https://github.com/OpenVoiceOS/ovos-tts-plugin-polly) yields a WAV
    header first when its `output_format` is `pcm`, then corrects the length fields of the saved
    file. The stable `0.2.1` is not a `StreamingTTS` plugin.

The base `get_tts()` of `StreamingTTS` has the signature `(sentence, wav_file, **kwargs)`, and
`TTS` passes only the arguments that this signature names. So a request's `lang` and `voice` do
not reach `stream_tts()` through it. The audio cache then uses the configured language, not the
session language. A multilingual or multi-voice plugin names both arguments in both methods:

```python
class MyMultilingualTTS(MyStreamingTTS):
    async def stream_tts(self, sentence, lang=None, voice=None):
        async for chunk in self._backend_stream(sentence, lang, voice):
            yield chunk

    def get_tts(self, sentence, wav_file, lang=None, voice=None):
        return super().get_tts(sentence, wav_file, lang=lang, voice=voice)
```

When the config sets no voice, `TTS` passes `voice` as the string `default`.

Three things apply only to streaming plugins:

- **No phonemes.** `get_tts()` of a `StreamingTTS` plugin returns `(wav_file, None)`, so there
  are no phonemes for lip-sync. The chunks carry audio only.
- **Streaming playback is opt-in at the deployment level**, not the plugin level. Even when a
  plugin implements `stream_tts()`, `ovos-audio` only plays chunks as they arrive when the
  deployment config sets `"tts": {"enable_streaming": true}`. Without that flag `_execute()`
  uses the normal queued playback path (write the file, then play it).
- **The host needs a stream player, also with the flag off.** `init()` of a streaming plugin
  always creates one. The plugin takes the first of `ffplay`, `paplay` and `aplay` on the
  `PATH`, and the player reads audio from stdin. If there is none, `init()` raises
  `RuntimeError` when `ovos-audio` loads the plugin.

!!! warning "Alpha channel only"
    A prerelease of `ovos-plugin-manager` reads the player command from the `play_args` key of
    the plugin config, as a command string or a list of arguments, before it searches the
    `PATH`. The stable `2.2.0` ignores that key.

Do not implement `StreamingTTS` unless the backend genuinely streams. There is no benefit to
wrapping a synchronous, whole-file engine in an async generator that yields one chunk.

### Package and publish

1. **Pin the dependency version.** Put a floor on `ovos-plugin-manager` in
   `pyproject.toml`, for example `ovos-plugin-manager>=2.3.0a1`. The floor stops an old install
   from missing a feature the plugin needs.
2. **Install for local development.** Run `pip install -e .` from the plugin's own repository so
   changes to the source take effect without reinstalling. To confirm that OVOS can see the
   plugin, run this command. It prints `True`:

    ```bash
    python -c "from ovos_plugin_manager.tts import find_tts_plugins; print('example_tts' in find_tts_plugins())"
    ```

3. **Publish to PyPI.** OVOS deployments install plugins from PyPI, not from a git checkout. The
   person who runs a Plugin Arena benchmark also installs the plugin by name from PyPI, because the
   arena installs no plugins. See [Plugin Arena: Getting Your Plugin Ranked](plugin-arena.md#getting-your-plugin-ranked)
   for the other steps that a ranked plugin needs.

### Test your plugin locally

Instantiate the class directly and call `get_tts()` on it, the same way the [Standalone
Usage](#standalone-usage) example does, then check the file it wrote:

```python
from my_tts import MyTTSPlugin

tts = MyTTSPlugin(config={"lang": "en-US"})
wav_file, phonemes = tts.get_tts("Hello world", "hello.wav")
assert wav_file == "hello.wav"
```

Turn that into a pytest test that asserts a real audio file came out:

```python
import os
from my_tts import MyTTSPlugin

def test_get_tts_writes_wav_file(tmp_path):
    tts = MyTTSPlugin(config={"lang": "en-US"})
    out_file = str(tmp_path / "hello.wav")
    wav_file, phonemes = tts.get_tts("Hello world", out_file)
    assert os.path.isfile(wav_file)
    assert os.path.getsize(wav_file) > 0
```

To exercise the plugin inside a full OVOS install, `pip install -e .` it into the same virtual
environment or container `ovos-core`/`ovos-audio` run in. Then set `"tts": {"module":
"<your-plugin-entry-point-name>"}` in `mycroft.conf` and restart `ovos-audio`. For the `tts`
section, see [Change your voice](tts-plugins.md#change-your-voice).

---
**Read next:** [G2P Plugins](g2p-plugins.md)
**Related:** [TTS Plugins](tts-plugins.md) · [TTS Plugins Reference](tts-plugins-reference.md) · [Plugin Manager](plugin-manager.md) · [TTS Server](tts-server.md) · [TTS Transformers](tts-transformers.md)
