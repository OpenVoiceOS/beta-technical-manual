# Grapheme-to-Phoneme (G2P) Plugins

<!-- agent-hint
covers: the G2P plugin interface, the viseme path in ovos-audio, the g2p configuration and the known G2P plugins
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/g2p.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/g2p.py, OpenVoiceOS/ovos-audio:ovos_audio/playback.py, OpenVoiceOS/ovos-tts-plugin-mimic:ovos_tts_plugin_mimic/__init__.py, TigreGotico/ovos-scriptconv-g2p-plugin:ovos_scriptconv_g2p_plugin/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: tts-plugins.md
-->

!!! abstract "In a nutshell"
    These plugins work out *how a written word should sound*. A "grapheme" is a letter you see on the page. A "phoneme" is a unit of sound you hear when it's spoken. This is the part that figures out, for example, that "knight" sounds like "nite". A voice does this step inside its own engine. OVOS uses these plugins for on-screen faces and avatars, to move their lips with the speech. For unfamiliar terms, see the [Glossary](glossary.md); to learn about the voices that speak, see [TTS Plugins](tts-plugins.md).

Grapheme-to-Phoneme (G2P) plugins convert written text (graphemes) into phonemes. In practice
this is an **alpha-quality, Mark 1-era capability used for mouth-movement / viseme animation**:
the original consumer was the Mark 1 faceplate, and the [enclosure API](phal-authoring.md) that
carries the mouth frames still exists. Most [TTS](tts-plugins.md) voices don't emit phoneme
timing, so a G2P plugin *estimates* it from the text to drive lip-sync. Only **Mimic 1**
provides phoneme timing natively. For any other voice the G2P plugin estimates the timing.
**If you don't drive an on-screen mouth or face, you don't need a G2P plugin.**

## How it works

A G2P plugin takes a word or an utterance and returns a list of phonemes in a specific alphabet, such as **Arpabet** or **IPA**.

At runtime the viseme path lives in the playback thread of
[`ovos-audio`](https://github.com/OpenVoiceOS/ovos-audio) ([Audio Service](audio-service.md)) and
has two legs:

1. **TTS-provided timing.** A TTS plugin may return phoneme data alongside the audio. The Mimic 1
   TTS plugin returns real per-phoneme timing and maps it to viseme codes in its own `viseme()`
   method. For an engine that returns a string of `phoneme:time` pairs, the TTS base class does
   this mapping. A phoneme without a time gets the constant `0.2`. No shipped neural voice returns
   phoneme timing.
2. **G2P fallback.** When the synthesized audio arrives with **no** phoneme timing and a G2P
   plugin is configured, playback calls the plugin's `utterance2visemes(utterance, lang)`
   instead. The base implementation phonemizes word by word and does not predict the real
   duration of a phoneme. A word the plugin returns no phonemes for falls back to the phoneme
   sequence for *"blah blah"*. A plugin that raises `OutOfVocabulary` instead aborts viseme
   generation for that utterance, and playback shows no mouth movement. The result is not
   lip-sync you could read.

!!! warning "Alpha channel only"
    From `ovos-plugin-manager` 3.1.1a1, the base `utterance2visemes` gives each phoneme a fixed
    `0.1` s step. The end times accumulate from the start of speech. A release before 3.1.1a1,
    which a stable install has, gives every pair the constant `0.4`. A Mark 1 faceplate then
    shows only the first mouth shape.

Either way the `(viseme, end_time)` pairs go out through the enclosure API as an
`enclosure.mouth.viseme_list` bus message (`{"start": <timestamp>, "visemes": [...]}`).
`end_time` is the time in seconds, counted from `start`, at which that mouth shape ends. A
faceplate driver such as
[ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) ([Mark 1](mark1.md))
or an avatar renders the message. The viseme codes are the Mark 1 mouth shapes: `0` (*y*/*aa*),
`1` (*aw*), `2` (*uh*/*r*), `3` (*th*/*sh*), `4` (neutral / no sound), `5` (*f*/*v*),
`6` (*oy*/*ao*).

## Configuration

G2P is **off by default**: the shipped `mycroft.conf` has `"g2p": {"module": ""}`, and
`ovos-audio` only loads a plugin when a module is set. The reserved module name `dummy` loads
the bare base class (useful only for testing), and an optional `fallback_module` names a second
plugin to try when the first fails to load:

```json
{
  "g2p": {
    "module": "ovos-g2p-plugin-mimic"
  }
}
```

To use a second plugin when the first does not load, add `"fallback_module": "<plugin name>"` and
an entry `"<plugin name>": {}` to the `g2p` section. A stable install of `ovos-plugin-manager` uses
the fallback only when the `g2p` section has an entry with the name of that plugin. With
`ovos-scriptconv-g2p-plugin` 0.0.2a4 or an earlier version, do not set the `fallback_module` key,
not even to an empty string, when that plugin is the module, and do not use that plugin as the
fallback. In both cases the plugin
receives the key and passes it to its phonemizer backend, and a backend such as `orthography2ipa`
then raises `TypeError`.

**Recommended module: `ovos-g2p-plugin-mimic`** (English only). It is the one plugin in the table
below that does not use placeholder timing. It overrides `utterance2visemes` to run the text
through the Mimic 1 binary, and it returns the timing that Mimic computes for each phoneme. The
timing is that of Mimic speech, also when the *voice* you hear is a different TTS engine. A plugin
that does not override `utterance2visemes` gets the placeholder timing of the base class.

The `ovos-g2p-plugin-mimic` entry point comes from the package
[ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic).

!!! warning "Alpha channel only"
    The stable release of `ovos-tts-plugin-mimic` requires `ovos-plugin-manager<1.0.0`, so it
    does not work with `ovos-plugin-manager` 2.x or 3.x. Install the prerelease:

    ```bash
    pip install -U --pre ovos-tts-plugin-mimic
    ```

The plugin also needs the [Mimic 1](https://github.com/MycroftAI/mimic1) binary `mimic`, which
`pip` does not install. The plugin looks for `mimic` on the `PATH`. If the binary is in another
place, set `binary`:

```json
{
  "g2p": {
    "module": "ovos-g2p-plugin-mimic",
    "ovos-g2p-plugin-mimic": {"binary": "/usr/local/bin/mimic"}
  }
}
```

A missing binary does not stop the plugin from loading, so `fallback_module` does not apply. The
error appears in the `ovos-audio` log when the plugin generates visemes.

## Available G2P Plugins

| Plugin | Alphabet | Description | Maturity |
|--------|----------|-------------|----------|
| `ovos-g2p-plugin-mimic` | ARPA | Uses the Mimic 1 engine for G2P conversion. Shipped by [ovos-tts-plugin-mimic](https://github.com/OpenVoiceOS/ovos-tts-plugin-mimic) (the TTS plugin also registers an `opm.g2p` entry point). | Mature |
| `ovos-scriptconv-g2p-plugin` | IPA | [The scriptconv phonemizer backends behind one config switch](https://github.com/TigreGotico/ovos-scriptconv-g2p-plugin), built on [`scriptconv`](https://github.com/TigreGotico/scriptconv). | Alpha |

--8<-- "snippets/maturity-disclaimer.md"

`ovos-scriptconv-g2p-plugin` installs no phonemizer engine. Add a scriptconv extra for the engine
that you need. For example, this command installs the plugin with `orthography2ipa`:

```bash
pip install ovos-scriptconv-g2p-plugin "scriptconv[o2i]"
```

The extra `scriptconv[espeak]` installs the eSpeak backend. The plugin reads two config keys of
its own:

- `phonemizer`: the name of a scriptconv backend. When it is not set, scriptconv selects a backend
  for the language.
- `lang`: the language to use when the caller gives none. The default is the global `lang`.

The plugin passes each other key to the backend constructor. This includes each plain value in the
`g2p` section itself.

```json
{
  "g2p": {
    "module": "ovos-scriptconv-g2p-plugin",
    "ovos-scriptconv-g2p-plugin": {"phonemizer": "orthography2ipa"}
  }
}
```

!!! warning "Version limit"
                            `ovos-scriptconv-g2p-plugin` 0.0.1, and its prereleases up to 0.0.2a4, require
    `ovos-plugin-manager<3.0.0`. An install of one of these versions replaces
    `ovos-plugin-manager` 3.x with 2.x, and conflicts with packages that require 3.x, such as the
    `ovos-gui` prereleases. With 2.x, a Mark 1 faceplate shows only the first mouth shape of each
    sentence that this plugin processes.

!!! note "Roster completeness"
    This table lists the G2P plugins known to register an `opm.g2p` entry point. It is
    not guaranteed to be exhaustive. If you know of another OVOS-compatible G2P
    plugin missing here, check its `pyproject.toml`/`setup.py` for an `opm.g2p` entry point before
    you assume it belongs on this list.

!!! note "Some TTS engines phonemize internally, without an `opm.g2p` plugin"
    [`ovos-tts-plugin-espeakNG`](https://github.com/OpenVoiceOS/ovos-tts-plugin-espeakNG) embeds
    espeak-ng's own grapheme-to-phoneme conversion. The
    [`phoonnx`](https://github.com/TigreGotico/phoonnx) TTS backends also run their phonemizer
    inside the engine, instead of through a separate `opm.g2p` plugin. Neither is on the table
    above, because neither is discoverable as a standalone G2P plugin. The phonemization happens
    as an implementation detail of the TTS engine itself.

!!! warning "Alpha channel only"
    From `phoonnx` 1.91.1a1, a prerelease, the engine delegates phonemization to
    [`scriptconv`](https://github.com/TigreGotico/scriptconv). A release before 1.91.1a1, which a
    stable install has, uses phonemizers of its own. To install the prerelease, use
    `pip install -U --pre phoonnx`.

---

## Technical Explanation

All G2P plugins inherit from the `Grapheme2PhonemePlugin` base class in
`ovos_plugin_manager.templates.g2p`, part of
[ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)
([Plugin Manager](plugin-manager.md)).

### The G2P Interface

```python
class Grapheme2PhonemePlugin:
    def __init__(self, config: dict = None):
        self.config = config or {}

    def get_arpa(self, word: str, lang: str, ignore_oov: bool = False):
        """Return phonemes in Arpabet format."""
        # default implementation: converts get_ipa() output via ipa2arpabet,
        # if get_ipa() is implemented. Raises OutOfVocabulary otherwise
        # (or returns None when ignore_oov=True).
        ...

    def get_ipa(self, word: str, lang: str, ignore_oov: bool = False):
        """Return phonemes in IPA format."""
        # default implementation: converts get_arpa() output via arpabet2ipa,
        # if get_arpa() is implemented. Raises OutOfVocabulary otherwise
        # (or returns None when ignore_oov=True).
        ...

    def utterance2arpa(self, utterance: str, lang: str, ignore_oov: bool = False): ...

    def utterance2ipa(self, utterance: str, lang: str, ignore_oov: bool = False): ...

    def utterance2visemes(self, utterance: str, lang: str, default_dur: float = 0.1):
        """Return (viseme, end_time) pairs, end times cumulative from speech start."""
        ...

    @classproperty
    @abc.abstractmethod
    def available_languages(cls) -> Set[str]:
        """Return languages supported by this G2P implementation in this state."""
```

!!! warning "Alpha channel only"
    The `default_dur` value `0.1` and the cumulative end times of `utterance2visemes` need
    `ovos-plugin-manager` 3.1.1a1 or a later release. A stable install has the value `0.4` and
    does not add the values.

Neither `get_arpa` nor `get_ipa` is a plain abstract method: each has a default body that
converts the *other* one's output (Arpabet ↔ IPA, via `ovos_utils.lang.phonemes`). A plugin
implements whichever of the two its engine produces natively, and gets the other one for free
through that conversion. Implement neither and both raise `OutOfVocabulary` for every word. The
only member the base class marks with `@abc.abstractmethod` is `available_languages`, a
`classproperty` (from `ovos_utils`) — every plugin must override it. The base class does not use
`abc.ABCMeta`, so Python does not enforce this rule.

`OutOfVocabulary` (a `ValueError` subclass, also in `ovos_plugin_manager.templates.g2p`) is the
exception both methods raise for a word the engine cannot phonemize, unless the caller passes
`ignore_oov=True`, in which case they return `None` instead. The `utterance2arpa`,
`utterance2ipa`, and `utterance2visemes` helpers split an utterance on whitespace and work word by
word. `utterance2arpa` and `utterance2ipa` call `get_arpa` or `get_ipa`, and put a `"."`
separator between words. `utterance2visemes` calls `get_arpa`, and adds a neutral shape after each
word. `utterance2arpa` and `utterance2ipa` propagate `OutOfVocabulary` the same way, unless
`ignore_oov=True`; `utterance2visemes` has no `ignore_oov` parameter and always propagates.

The conversion between Arpabet and IPA does not pass `ignore_oov` to the method that the plugin
implements. For the converted alphabet, an unknown word can raise `OutOfVocabulary` even with
`ignore_oov=True`. For example, with the plugin in [Minimal complete
example](#1-minimal-complete-example), `get_ipa(word, lang, ignore_oov=True)` raises for an
unknown word.

`PhonemeAlphabet` (a `str` enum with members `ARPA` and `IPA`, same module) is a small
convenience type that a plugin can use to declare which alphabet it emits — it is not required by
the base class, which never inspects it.

Like many OVOS plugin base classes, `Grapheme2PhonemePlugin` also exposes `runtime_requirements`,
a `classproperty` returning a `RuntimeRequirements` instance (from `ovos_utils.process_utils`).
The default declares no network or internet dependency at all. Override it if the plugin needs a
model download or a remote call — see the docstring in the source for the three worked examples
(a LAN device plugin, an online plugin with a local cache, and a fully offline plugin).

## Creating Your Own Plugin

### Abstract methods

| Method | Signature | Required? |
|---|---|---|
| `available_languages` | `classproperty` → `Set[str]` | Yes, the only member marked abstract |
| `get_arpa` | `(self, word: str, lang: str, ignore_oov: bool = False)` | One of `get_arpa`/`get_ipa`, or neither works |
| `get_ipa` | `(self, word: str, lang: str, ignore_oov: bool = False)` | One of `get_arpa`/`get_ipa`, or neither works |

If your engine knows the real timing of each phoneme, also override
`utterance2visemes(utterance, lang, default_dur=0.1)`. Return a list of `(viseme_code, end_time)`
pairs. `viseme_code` is a string from `"0"` to `"6"`. `end_time` is in seconds from the start of
speech, so the values increase.

### 1. Minimal complete example

**Project layout:**

```
ovos-g2p-plugin-example/
├── pyproject.toml
└── ovos_g2p_plugin_example/
    └── __init__.py
```

**`ovos_g2p_plugin_example/__init__.py`:**

```python
from typing import Set
from ovos_utils import classproperty
from ovos_plugin_manager.templates.g2p import Grapheme2PhonemePlugin, OutOfVocabulary

# a toy lexicon, replace with a real G2P model or rule set
_LEXICON = {"hello": ["HH", "EH", "L", "OW"]}


class MyG2P(Grapheme2PhonemePlugin):
    def get_arpa(self, word: str, lang: str, ignore_oov: bool = False):
        phones = _LEXICON.get(word.lower())
        if phones is None:
            if ignore_oov:
                return None
            raise OutOfVocabulary(f"unknown word: {word}")
        return phones

    @classproperty
    def available_languages(cls) -> Set[str]:
        return {"en-us"}


# language -> list of configs that installers and GUIs can offer
MY_G2P_CONFIGS = {"en-us": [{"display_name": "Example G2P", "offline": True, "priority": 60}]}
```

**`pyproject.toml`**. The entry-point group is `opm.g2p`; the entry-point name (left of `=`) is
the string users put in their config:

```toml
[project]
name = "ovos-g2p-plugin-example"
version = "0.1.0"
dependencies = ["ovos-plugin-manager>=2.1.0"]

[project.entry-points."opm.g2p"]
ovos-g2p-plugin-example = "ovos_g2p_plugin_example:MyG2P"

[project.entry-points."opm.g2p.config"]
"ovos-g2p-plugin-example.config" = "ovos_g2p_plugin_example:MY_G2P_CONFIGS"
```

`opm.g2p.config` is the parallel config-metadata group, same convention as every other OPM
plugin family: optional, and only worth adding once the plugin has settings worth advertising to
installers and GUIs.

> **Backward compatibility**: `ovos-plugin-manager` loads legacy `ovos.plugin.g2p` entry
> points, but a plugin you write should register under `opm.g2p`.

### 2. Test it without OVOS

`Grapheme2PhonemePlugin` is a plain class with no messagebus connection, so a unit test needs
nothing but the package itself:

```python
from ovos_g2p_plugin_example import MyG2P

def test_get_arpa_known_word():
    g2p = MyG2P()
    assert g2p.get_arpa("hello", lang="en-us") == ["HH", "EH", "L", "OW"]

def test_get_arpa_oov_raises():
    from ovos_plugin_manager.templates.g2p import OutOfVocabulary
    g2p = MyG2P()
    import pytest
    with pytest.raises(OutOfVocabulary):
        g2p.get_arpa("zzznotaword", lang="en-us")
```

### 3. Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.g2p import find_g2p_plugins

plugins = find_g2p_plugins()
print(plugins)
# {'ovos-g2p-plugin-example': <class 'ovos_g2p_plugin_example.MyG2P'>}

g2p_class = plugins["ovos-g2p-plugin-example"]
g2p = g2p_class()
phonemes = g2p.get_arpa("hello", lang="en-us")
print(f"Phonemes: {phonemes}")
```

`ovos_plugin_manager.g2p` also has `load_g2p_plugin(name)` (returns the uninstantiated class)
and config-inspection helpers (`get_g2p_configs`, `get_g2p_lang_configs`,
`get_g2p_supported_langs`) that read whatever a plugin registered under `opm.g2p.config`.

There is no `G2PValidator` in the template, unlike TTS: `OVOSG2PFactory` instantiates the class
directly with no separate validation pass, so a plugin that needs a startup check (a missing
model file, an unreachable service) should raise from `__init__` or fail loudly the first time
`get_arpa`/`get_ipa` is called.

### Streaming

The G2P template has no streaming variant. `get_arpa`/`get_ipa` are synchronous, word-at-a-time
calls; there is nothing analogous to `StreamingTTS`. Do not add one.

### Package and publish

1. **Pin the dependency version.** Put a floor on `ovos-plugin-manager` in
   `pyproject.toml`, for example `ovos-plugin-manager>=2.1.0`.
2. **Install for local development.** Run `pip install -e .` from the plugin's own repository, then
   confirm `find_g2p_plugins()` sees it, as in [Verify discovery](#3-verify-discovery) above.
3. **Publish to PyPI.** OVOS deployments install plugins from PyPI, not from a git checkout, so a
   plugin needs a PyPI release before it can be installed by `pip install <plugin-name>` on a
   real deployment.
4. **Remember this is alpha, Mark 1-era territory.** As the introduction explains, G2P only
   matters if something consumes its viseme output for lip-sync. Confirm that use case exists
   before investing in a new plugin. Most TTS voices need no G2P plugin at all.

---
**Read next:** [OCP Audio Plugin](ocp-audio-plugin.md)
**Related:** [TTS Plugins](tts-plugins.md) · [Choosing Plugins](choosing-plugins.md) · [Plugin Types Reference](plugin-types-reference.md) · [Maturity Scale](maturity.md) · [The First Phonemizer for Barranquenho](https://blog.openvoiceos.org/posts/2025-12-14-barranquenho)
