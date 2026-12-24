# OVOS Plugin Manager (OPM)

<!-- agent-hint
covers: how OPM discovers and loads plugins, how to write STT, TTS and wake word plugins, config entry points and config priority
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/config.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/stt.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/tts.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/pipeline.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: plugin-types-reference.md
-->

!!! success "Maturity — Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    A plugin is an add-on you can drop in to give OpenVoiceOS a new ability or swap how it
    does something. For example, a different way to turn speech into text. The Plugin
    Manager is the part that finds these add-ons once they're installed, and loads them
    when needed, so you don't have to wire anything up by hand.

    Think of it like the app store and launcher for OVOS's interchangeable pieces. Install
    one, and the system discovers it. See the [Glossary](glossary.md) for unfamiliar terms
    or the [Architecture Overview](architecture-overview.md) for how plugins fit into the
    wider system.

??? info "Formal specification"
    OPM is the *discovery and loading* mechanism. It is not itself a spec, but several plugin **roles** it loads are defined by the architecture specs and carry conformance obligations independent of OPM. In particular, **pipeline plugins** (entry point `opm.pipeline`) implement the match operation and the **first-match-wins** ordering of **[OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. The Python method is `match(utterances, lang, message) -> Optional[IntentHandlerMatch]`, and the plugin reads the session from the message (see [Pipeline Plugin Authoring](pipeline-plugin-authoring.md)). Six **transformer** plugin types (`opm.transformer.*`: text, metadata, audio, dialog, tts, intent) implement the ordered chains of **[OVOS-TRANSFORM-1](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)** (priority **ascending**, lower runs earlier). A seventh type, `opm.transformer.typed_slots`, implements the typed-slots stage of the same specification. That stage runs one plugin only: the first loaded plugin in a configured `order` list, or, without such a list, the loaded plugin with the lowest `priority` number. See the [spec index](architecture-specs.md) for the full set of plugin-role specs.

![OPM's plugin categories grouped by role: listener plugins (microphone, wake word, VAD, audio transformer, STT), audio plugins (dialog transformer, G2P, TTS, TTS transformer), core plugins (utterance transformer, metadata transformer, translation/language detection, skills), PHAL plugins, GUI plugins, and media plugins (video/music playback)](https://github.com/OpenVoiceOS/ovos-plugin-manager/assets/33701864/8c939267-42fc-4377-bcdb-f7df65e73252)

The OVOS Plugin Manager (OPM) is the plugin discovery and loading infrastructure for the
OVOS ecosystem. It standardizes the interface for plugins via Python package entry points,
making plugins portable, independently installable, and reusable across OVOS services and
other projects.

The source is in [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

```bash
pip install -U --pre ovos-plugin-manager
```

!!! warning "Alpha channel only"
    No stable release of `ovos-plugin-manager` has the `opm.transformer.typed_slots` plugin type, and no stable release of `ovos-core` runs the typed-slots stage.

---

## How It Works

Plugins are Python packages that register a class under a specific entry point group in
`setup.py` or `pyproject.toml`. OPM uses `importlib.metadata.entry_points()` to discover
all installed plugins of a given type at runtime. No manual registration is required.

```mermaid
flowchart LR
    A["Entry point<br/>e.g. opm.stt"] --> B["find_*_plugins()<br/>via entry_points()"]
    B --> C["load_*_plugin(name)"]
    C --> D["Factory<br/>e.g. OVOSSTTFactory.create()"]
    D --> E["Configured<br/>plugin instance"]
```

*Diagram:* The flow starts at the entry point declaration and ends at a configured plugin instance, passing through plugin discovery, loading, and the factory that builds it.

```python
from ovos_plugin_manager.stt import find_stt_plugins, load_stt_plugin

# List all installed STT plugins
print(find_stt_plugins())

# {'ovos-stt-plugin-whisper': <class ...>, 'ovos-stt-plugin-server': <class ...>}

# Load a specific plugin class
MySTT = load_stt_plugin("ovos-stt-plugin-whisper")

```

Factories handle the full lifecycle: discovery, instantiation, and configuration:

```python
from ovos_plugin_manager.stt import OVOSSTTFactory

stt = OVOSSTTFactory.create({
    "module": "ovos-stt-plugin-whisper",
    "ovos-stt-plugin-whisper": {"model": "openai/whisper-base"}
})
transcript = stt.execute(audio_data)

```

---

## Plugin Types

All plugin types are defined in the `PluginTypes` enum (`ovos_plugin_manager.utils`),
grouped into core voice-pipeline, system/hardware, transformer, language-processing,
intent-pipeline, media, agent, embeddings/knowledge, and skill/persona plugins, plus a
table of deprecated entry-point groups. The full, exhaustive table of every plugin type,
its entry point group, and its template base class is on its own page:
**[Plugin Types Reference](plugin-types-reference.md)**. The
[Plugins Index](plugins-index.md) maps the plugin types and links to the catalog page of each type
that has one.

---

## Writing a Plugin

For one plugin type in detail, see [STT](stt-plugin-development.md),
[TTS](tts-plugin-development.md), [wake word](wake-word-plugin-development.md),
[transformer](transformer-plugin-development.md) or
[pipeline](pipeline-plugin-authoring.md) plugin development.

### 1. Implement the base class

```python

# my_stt_plugin/__init__.py
from ovos_utils import classproperty
from ovos_plugin_manager.templates.stt import STT
from typing import Optional, Set

class MySTTPlugin(STT):
    """My custom speech-to-text engine."""

    # classproperty, not @property: the base class declares it on the class, so
    # a caller can read it before an instance exists. See the note below.
    @classproperty
    def available_languages(cls) -> Set[str]:
        return {"en-US", "en-GB", "de-DE"}

    def execute(self, audio, language: Optional[str] = None) -> str:
        lang = language or self.lang
        # call your backend here and return transcript
        return "hello world"

```

```python

# my_tts_plugin/__init__.py
from ovos_utils import classproperty
from ovos_plugin_manager.templates.tts import TTS, TTSValidator
from typing import Set

class MyTTSPlugin(TTS):
    """My custom text-to-speech engine."""

    def __init__(self, config=None):
        super().__init__(config=config, audio_ext="wav",
                         validator=MyTTSValidator(self))

    @classproperty
    def available_languages(cls) -> Set[str]:
        return {"en-US"}

    def get_tts(self, sentence: str, wav_file: str, lang=None, voice=None):
        # synthesize `sentence` to `wav_file`; return (wav_file, phonemes_or_None)
        return wav_file, None

class MyTTSValidator(TTSValidator):
    def validate_lang(self):
        assert self.tts.lang in MyTTSPlugin.available_languages

    def get_tts_class(self):
        return MyTTSPlugin

```

```python

# my_ww_plugin/__init__.py
from ovos_plugin_manager.templates.hotwords import HotWordEngine

class MyWakeWord(HotWordEngine):
    """My custom wake word detector."""

    def __init__(self, key_phrase="hey mycroft", config=None):
        super().__init__(key_phrase, config)

    def update(self, chunk: bytes) -> None:
        # feed audio chunk to the model
        pass

    def found_wake_word(self) -> bool:
        # return True when wake word is detected
        return False

```

### 2. Register the entry point

Use `pyproject.toml` (a legacy `setup.py` `entry_points` dict registers the same groups,
but do not use it in a plugin you write). Each plugin package declares the group of its plugin
type:

```toml
# STT plugin package
[project.entry-points."opm.stt"]
my-engine-stt = "my_stt_plugin:MySTTPlugin"

[project.entry-points."opm.stt.config"]
"my-engine-stt.config" = "my_stt_plugin:MY_STT_CONFIGS"

# TTS plugin package
[project.entry-points."opm.tts"]
my-engine-tts = "my_tts_plugin:MyTTSPlugin"

# wake word plugin package
[project.entry-points."opm.wake_word"]
my-engine-ww = "my_ww_plugin:MyWakeWord"

```

!!! warning "`available_languages` is a `classproperty`"
    On both the `STT` and `TTS` base classes, `available_languages` is declared with
    `ovos_utils.classproperty`, so that code can read it from the class, before an instance
    exists. `get_plugin_supported_languages()` does not read it: that function reads the
    `.config` entry points (see step 4).

    Override it with a plain `@property` and the class-level read returns the `property`
    object itself, not your set. The validator above shows the symptom:
    `self.tts.lang in MyTTSPlugin.available_languages` raises
    `TypeError: argument of type 'property' ...` (the rest of the message depends on the Python version).

### 3. Install and verify

```bash
pip install -e .

python -c "
from ovos_plugin_manager.stt import find_stt_plugins
print('my-engine-stt' in find_stt_plugins())  # True
"

```

### 4. Expose language configurations (optional)

Plugins that support multiple voices/models should expose a `.config` entry point pointing at
a plain `{lang: [list_of_config_dicts]}` dict:

```python
MY_STT_CONFIGS = {
    "en-US": [
        {"lang": "en-US", "gender": "female", "priority": 50, "offline": True},
        {"lang": "en-US", "gender": "male",   "priority": 50, "offline": True},
    ],
    "de-DE": [
        {"lang": "de-DE", "gender": "female", "priority": 60, "offline": False},
    ],
}

```

!!! warning "Two things the config entry point is strict about"
    **The entry-point name needs the `.config` suffix.** `load_plugin_configs()` looks up
    `<plugin-name> + ".config"`, so an entry named `my-engine-stt` inside the
    `opm.stt.config` group is never found. The group alone is not enough.

    **The target must be the dict itself, not a class or a function that returns one.**
    `load_plugin_configs()` returns the object that the entry point loads, and the discovery
    helpers call `.items()` on it.

    The two mistakes show in different ways. With a wrong name, OPM logs the warning
    `Could not find the plugin ...`, and
    `get_plugin_supported_languages()` lists nothing for your plugin. In the stable
    `ovos-plugin-manager` 2.2.0, `get_plugin_language_configs()` then raises `AttributeError`.
    In the prerelease channel, it lists nothing for your plugin. With a class or a
    function as the target, these two functions raise `AttributeError`, and they return no
    result for any plugin of that type.

| Config key | Type | Description |
|---|---|---|
| `lang` | `str` | BCP-47 language code |
| `priority` | `int` | Sort key for configuration lists: lower number first (default 60) |
| `gender` | `str` | `"male"` or `"female"` |
| `offline` | `bool` | Whether this variant works without internet |
| `display_name` | `str` | Human-readable name for the voice/model |

### 5. Declare `RuntimeRequirements`

Override the `runtime_requirements` classproperty to declare connectivity needs. The
`ovos-core` skill manager reads `RuntimeRequirements` for skills only (see
[Runtime Requirements](skill-runtime-requirements.md)). No OVOS service reads the value of an
STT, TTS or wake word plugin. The declaration does not delay or block the load of such a
plugin.

```python
from ovos_utils.process_utils import RuntimeRequirements
from ovos_utils import classproperty

class MySTTPlugin(STT):

    @classproperty
    def runtime_requirements(cls):
        return RuntimeRequirements(
            internet_before_load=True,
            network_before_load=True,
            requires_internet=True,
            requires_network=True,
            no_internet_fallback=False,
            no_network_fallback=False,
        )

```

---

## Configuration Utilities

`ovos_plugin_manager.utils.config` provides helpers for resolving plugin configuration
from `mycroft.conf`: `get_plugin_config`, `load_plugin_configs`,
`load_configs_for_plugin_type`, `get_plugin_language_configs`,
`get_plugin_supported_languages`, and `sort_plugin_configs`. Full signatures and behavior
are documented on the **[Plugin Types Reference](plugin-types-reference.md#configuration-utilities)**
page.

---

## Configuration Priority

The `"priority"` key (default `60`, lower number first) only orders the configuration lists
that OPM returns to a caller. `get_stt_lang_configs()`, `get_stt_module_configs()`,
`get_tts_module_configs()` and `sort_plugin_configs()` sort the lists in **ascending** order.
`get_tts_lang_configs()` does not sort them.

The STT and TTS factories do not read `priority`. They load the plugin that `module` names,
with the settings in the block of that name.

---

## Voice Satellites ([HiveMind](hivemind-agents.md))

HiveMind setups allow distributing which plugins run server-side or satellite-side (see the
[HiveMind documentation](https://jarbashivemind.github.io/HiveMind-community-docs/)):

**Skills Server**: HiveMind server runs core services and skills. Satellites handle their
own STT/TTS locally:

![Diagram of the skills-server profile: the HiveMind server box runs ovos-core with its skill, pipeline, and transformer plugins, while each satellite box runs its own microphone, VAD, wake-word, STT, and TTS plugins locally and exchanges only text with the server](https://github.com/OpenVoiceOS/ovos-technical-manual/assets/33701864/55694b82-69c9-4288-9a89-1d9716eb3c57)

**Audio Server**: HiveMind server runs a full OVOS core and handles STT/TTS for all
satellites:

![Diagram of the audio-server profile: the HiveMind server box runs the full OVOS core plus the STT and TTS plugins for everyone, while each satellite box keeps only its microphone, VAD, and wake-word plugins and streams audio to the server](https://github.com/OpenVoiceOS/ovos-technical-manual/assets/33701864/1455a488-af0f-44b4-a5e6-0418a7cd1f96)

The satellite software for each profile is:

- Skills server: [HiveMind-voice-sat](https://github.com/JarbasHiveMind/HiveMind-voice-sat).
- Audio server with a local wake word:
  [HiveMind-voice-relay](https://github.com/JarbasHiveMind/HiveMind-voice-relay).
- Audio server with the wake word on the server:
  [hivemind-mic-satellite](https://github.com/JarbasHiveMind/hivemind-mic-satellite). This
  satellite needs only the microphone and VAD plugins.

Plain `hivemind-core` does no audio processing. For an audio server, install
[hivemind-audio-binary-protocol](https://github.com/JarbasHiveMind/hivemind-audio-binary-protocol)
on the server with `pip install -U --pre hivemind-audio-binary-protocol`, and set
`binary_protocol.module` to `hivemind-audio-binary-protocol-plugin` in
`~/.config/hivemind-core/server.json`. A server for voice relays can run `ovos-dinkum-listener` and
`ovos-audio` beside `hivemind-core` as an alternative. See
[Remote Agents with HiveMind](hivemind-agents.md).

!!! warning "Alpha channel only"
    HiveMind requires prereleases on the server and on the satellites.

---

## Projects Using OPM

- [ovos-core](https://github.com/OpenVoiceOS/ovos-core): intent pipeline, skill loading


- [ovos-audio](https://github.com/OpenVoiceOS/ovos-audio): TTS, audio backends


- [ovos-dinkum-listener](https://github.com/OpenVoiceOS/ovos-dinkum-listener): STT, wake word, VAD, microphone


- [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server): HTTP TTS proxy


- [ovos-stt-http-server](https://github.com/OpenVoiceOS/ovos-stt-http-server): HTTP STT proxy


- [wyoming-ovos-stt / wyoming-ovos-tts / wyoming-ovos-wakeword](wyoming-bridges.md): Wyoming protocol bridges


- [neon-core](https://github.com/NeonGeckoCom/NeonCore): a downstream assistant that uses OPM
  0.x. That OPM version finds STT, TTS and wake word plugins only in the `mycroft.plugin.*`
  entry point groups.


- [HiveMind voice satellite](https://github.com/JarbasHiveMind/HiveMind-voice-sat): distributed voice pipeline

STT, TTS, and Wake-word plugin types retain backward compatibility with Mycroft-Core via
legacy entry point aliases (`mycroft.plugin.*`).

---
**Read next:** [Plugin Types Reference](plugin-types-reference.md) · [Composable Deployments](composable-deployments.md)
**Related:** [Choosing Plugins](choosing-plugins.md) · [Plugin Arena](plugin-arena.md) · [Formal Specifications](architecture-specs.md) · [Transformers Overview](transformer-plugins.md)
