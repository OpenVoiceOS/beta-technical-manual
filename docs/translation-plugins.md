# Language Detection and Translation Plugins

<!-- agent-hint
covers: the language detection and translation plugins, their installation, configuration, base classes and factories
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/language.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/language.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-translate-server-plugin:ovos_translate_server_plugin/__init__.py, OpenVoiceOS/ovos-translate-plugin-nllb:ovos_translate_plugin_nllb/__init__.py, OpenVoiceOS/ovos-lang-detector-fasttext-plugin:ovos_lang_detector_fasttext_plugin/__init__.py, OpenVoiceOS/ovos-lang-detector-classics-plugin:ovos_lang_detector_classics_plugin/__init__.py, OpenVoiceOS/ovos-plugin-linguonnx:ovos_plugin_linguonnx/translate.py, OpenVoiceOS/ovos-google-translate-plugin:ovos_google_translate_plugin/__init__.py, TigreGotico/linguonnx:docs/index.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: bidirectional-translation.md
-->

!!! abstract "In a nutshell"
    These add-ons give OVOS two related abilities. They work out *what language* some text is in, and they *rewrite* text from one language into another. They power features like [Bidirectional Translation](bidirectional-translation.md), so your assistant can understand and reply across languages. Some run entirely offline on your device. Others call an online service. You pick which ones to use in the [configuration file](config.md). See the [Glossary](glossary.md) for terms.

!!! tip
    Just want translation to work? See [Bidirectional Translation](bidirectional-translation.md). The plugin internals follow.

Language detection and translation plugins let OVOS identify the language of a piece of text and translate it between languages. They are the building blocks used by features like [Bidirectional Translation](bidirectional-translation.md), and they can also be called directly from your own code.

**New here?** Two separate jobs are involved:

- **Detection** decides *what language* a string is in (e.g. `"Hola"` → `es`).
- **Translation** rewrites a string *into another language* (e.g. `"Hola"` → `"Hello"`).

A single package may ship one or both. In `mycroft.conf` you select them under the `"language"` section with `"detection_module"` (a detect plugin) and `"translation_module"` (a translate plugin).

The default configuration selects `ovos-translate-plugin-server` and `ovos-lang-detector-plugin-server`. Both send text to public servers. If a plugin cannot load, OVOS loads the plugin that the `fallback_module` key in its section names. The default fallbacks are the Google plugins, which also send text off the device.

!!! tip "Recommended: NLLB + fastText (offline)"
    For offline translation, the recommended default is `ovos-translate-plugin-nllb` (NLLB-200)
    paired with `ovos-lang-detector-fasttext-plugin` for offline detection. Both run fully
    on-device once their models are downloaded. The NLLB-200 model weights are
    [CC-BY-NC-4.0](https://creativecommons.org/licenses/by-nc/4.0/), for non-commercial use only.

    The pair has two open defects. The fastText
    plugin [fails with NumPy 2](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin/issues/33),
    so install `"numpy<2"` beside it and use Python 3.11 or 3.12. The NLLB plugin
    [refuses the fastText tags for ten languages](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb/issues/24),
    Arabic and Swahili among them.

    To select the pair, set the two keys:

    ```json
    {
      "language": {
        "detection_module": "ovos-lang-detector-fasttext-plugin",
        "translation_module": "ovos-translate-plugin-nllb",
        "ovos-translate-plugin-nllb": {"model": "nllb-200_600M_int8"}
      }
    }
    ```

    Use `ovos-google-translate-plugin` when translation coverage or quality matters more than
    keeping text off the network. Use `ovos-translate-plugin-server` when the device cannot
    run NLLB: its public servers run NLLB for you.

## Available Language Plugins

| Plugin (entry-point name) | Detect | Translate | Type | License | Notes | Maturity |
|--------|--------|-----------|------|---------|-------|-------|
| `ovos-translate-plugin-server` ([repo](https://github.com/OpenVoiceOS/ovos-translate-server-plugin)) | yes | yes | API (self/community hosted) | Apache-2.0 | Client for [ovos-translate-server](translate-server.md) ([repo](https://github.com/OpenVoiceOS/ovos-translate-server)). Ships a built-in public-server list with failover. Detection is a separate entry-point, `ovos-lang-detector-plugin-server`. | Stable |
| `ovos-translate-plugin-nllb` ([repo](https://github.com/OpenVoiceOS/ovos-translate-plugin-nllb)) | no | yes | FOSS (Offline) | Apache-2.0 | NLLB-200 via CTranslate2. Downloads a model the first time. The code is Apache-2.0. The NLLB-200 model weights are [CC-BY-NC-4.0](https://creativecommons.org/licenses/by-nc/4.0/), for non-commercial use only. | Stable |
| `ovos-lang-detector-fasttext-plugin` ([repo](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin)) | yes | no | FOSS (Offline) | Apache-2.0 | fastText language identification. | Stable |
| `ovos-lang-detector-plugin-voter` ([repo](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin)) | yes | no | FOSS (Offline) | Apache-2.0 | A *voter* that averages classic detectors. By default it uses cld2, langdetect and fastlang. The package does not install these three libraries, and the voter does not load without them (see [Install](#install)). Config keys: `weights` (plugin name to weight) and `use_max` (take the highest weighted score in place of the average). Package name is `ovos-lang-detector-classics-plugin`; the same package also registers `ovos-lang-detector-plugin-cld2`, `-cld3`, `-langdetect` and `-fastlang` as separate plugins. | Stable |
| `ovos-translate-plugin-linguonnx` ([repo](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx)) | no | yes | FOSS (Offline) | Apache-2.0 | ONNX routing over a graph of translation models, no torch. Reaches hundreds of languages ([coverage table](https://github.com/TigreGotico/linguonnx/blob/dev/docs/index.md)). See [linguonnx Language Plugins](linguonnx-plugins.md). | Alpha |
| `ovos-lang-detect-plugin-linguonnx` ([repo](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx)) | yes | no | FOSS (Offline) | Apache-2.0 | GlotLID on ONNX. Same package as `ovos-translate-plugin-linguonnx`. See [linguonnx Language Plugins](linguonnx-plugins.md). | Alpha |
| `ovos-google-translate-plugin` ([repo](https://github.com/OpenVoiceOS/ovos-google-translate-plugin)) | yes | yes | API (free) | Apache-2.0 (cloud service, separate Google terms) | Translate (`ovos-google-translate-plugin`) and detect (`ovos-google-lang-detector-plugin`) are separate entry-points. | Stable |

--8<-- "snippets/maturity-disclaimer.md"

--8<-- "snippets/license-maturity-axes.md"

> **Heads up:** the package repo name, the pip name, and the **entry-point name you put in config** are not always the same. Configure plugins by their *entry-point name* (for example `ovos-translate-plugin-server`, not the repo `ovos-translate-server-plugin`). The names in the table above are entry-point names.

### Install

Install only the plugins that you need. The fastText plugin needs a C++ compiler, because `pip`
builds `fasttext` from source. On Debian and Ubuntu, install the build tools with
`sudo apt install build-essential python3-dev`.

!!! warning "Alpha channel only"
    The commands below take prereleases. The classics, linguonnx and Google packages have only
    prereleases. The stable releases of the other three packages require `ovos-plugin-manager`
    below 3.0.

```bash
pip install -U --pre ovos-translate-server-plugin
pip install -U --pre ovos-translate-plugin-nllb
pip install -U --pre ovos-lang-detector-fasttext-plugin "numpy<2"
pip install -U --pre ovos-lang-detector-classics-plugin pycld2 langdetect fastlang
pip install -U --pre ovos-plugin-linguonnx
pip install -U --pre ovos-google-translate-plugin
```

### Configuring `ovos-translate-plugin-server`

If you don't set anything, the client shuffles through its built-in public-server list. It tries the next server when one cannot be reached or returns a server error.

!!! warning "Alpha channel only"
    The client also tries the next server when a request times out. This behavior needs
    `ovos-translate-server-plugin` 0.0.7a2 or later.

!!! warning "Alpha channel only"
    When a server rejects a request (HTTP 400 or 422), for example for an unsupported language,
    the plugin raises that error at once. It does not try the next server. This behavior needs
    `ovos-translate-server-plugin` 0.0.10a1 or later.

To point it at your own [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) instance(s), set `host`. Use a single URL, or a list of URLs for failover:

```json
{
  "language": {
    "translation_module": "ovos-translate-plugin-server",
    "detection_module": "ovos-lang-detector-plugin-server",
    "ovos-translate-plugin-server": {
        "host": ["https://my-nllb.example", "https://backup-nllb.example"],
        "timeout": 5,
        "skip_detection": false
    },
    "ovos-lang-detector-plugin-server": {
        "host": ["https://my-nllb.example", "https://backup-nllb.example"]
    }
  }
}
```

The two plugins read their own sections. A `host` for the translator alone leaves detection on the public servers.

- **`host`**: a URL string or a list of URLs. When a list, the client tries each in order on failure. Omit it to use the built-in public servers (tried in random order to spread load).

- **`timeout`**: per-request timeout in seconds (default `5`).

    !!! warning "Alpha channel only"
        This key needs `ovos-translate-server-plugin` 0.0.7a2 or later.

- **`skip_detection`** (translator only): when `true`, the plugin skips the pre-translate `/detect/{text}` round-trip. The server then infers the source language directly from the `/translate/{target}/{text}` endpoint. This halves the request count when the server can self-detect. Defaults to `false`.

---

## Choosing a translation / language-ID model

- **NLLB-200** (`ovos-translate-plugin-nllb`): the offline quality pick, from Meta's
  ["No Language Left Behind"](https://arxiv.org/abs/2207.04672) program (200 languages,
  mined low-resource data). Large; the trade-off is RAM and download size.
- **linguonnx** ([TigreGotico/linguonnx](https://github.com/TigreGotico/linguonnx)):
  torch-free ONNX routing across Marian, M2M100, MADLAD and other models. It pivots through
  a third language when no single model covers a pair. NLLB-200 models join the graph only
  with `include_noncommercial`, or when the `models` or `model` key names them.
  It has the broadest coverage, alpha maturity, and a routing graph to reason about. Its detection side runs [GlotLID](https://arxiv.org/abs/2310.16248),
  a language identifier made for low-resource languages. See the
  [model table](https://github.com/TigreGotico/linguonnx/blob/dev/docs/detect.md) for its coverage.
- **fastText detection** (`ovos-lang-detector-fasttext-plugin`): the classic fast CPU
  language ID, built on [fastText](https://arxiv.org/abs/1607.01759). Cheap and quick,
  weaker at separating closely related languages than GlotLID.
- **Cloud plugins** (Google, translate-server): best quality-per-effort when text may
  leave the device; nothing to download, nothing authoritative to cite beyond the service.

For recommendations across all plugin types, see [Choosing Plugins](choosing-plugins.md).

## Technical Explanation

[OVOS Plugin Manager](plugin-manager.md) ([repo](https://github.com/OpenVoiceOS/ovos-plugin-manager)) provides two base classes for language processing, both in `ovos_plugin_manager.templates.language`: `LanguageDetector` and `LanguageTranslator`. Each is constructed with a `config` dict (the plugin's section from `mycroft.conf`), exposed as `self.config`.

### Language Detector Interface

```python
from ovos_plugin_manager.templates.language import LanguageDetector

class LanguageDetector:
    def detect(self, text: str) -> str:
        """Return the single best language code (e.g. 'en')."""

    def detect_probs(self, text: str) -> Dict[str, float]:
        """Return a {language_code: probability} dict."""

    @classproperty
    def available_languages(cls) -> Set[str]:
        """Languages this backend can recognize (may be empty)."""
```

### Language Translator Interface

```python
from ovos_plugin_manager.templates.language import LanguageTranslator

class LanguageTranslator:
    def translate(self, text: str, target: Optional[str] = None,
                  source: Optional[str] = None) -> str:
        """Translate `text` from `source` to `target`. What a missing
        `source` means depends on the plugin."""

    @classproperty
    def available_languages(cls) -> Set[str]:
        """Languages this backend supports (may be empty if unknown/dynamic)."""

    @classmethod
    def supported_translations(cls, source_lang: str) -> Set[str]:
        """Target languages reachable from `source_lang`."""
```

Always give `target`. Without it, `ovos-translate-plugin-server` and `ovos-translate-plugin-nllb` raise an error. When you give no `source`, each plugin acts differently:

- `ovos-translate-plugin-server` and `ovos-google-translate-plugin` detect the source language.
- `ovos-translate-plugin-linguonnx` uses the configured `lang`, or `en`.
- `ovos-translate-plugin-nllb` raises an error.

> **Gotcha (advanced):** `available_languages` is a `classproperty`. Several real plugins return an empty set when the backend's language list is dynamic or unknown (for example `ovos-translate-plugin-server` and `ovos-google-translate-plugin`). Don't assume it is populated.

## Creating Your Own Plugin

### 1. Implementation Template (Translator)

```python
from ovos_plugin_manager.templates.language import LanguageTranslator
from ovos_utils import classproperty

class MyTranslator(LanguageTranslator):
    def translate(self, text, target=None, source=None):
        target = target or self.config.get("lang")
        # Implement your translation logic here
        return self.api.translate(text, target, source)

    @classproperty
    def available_languages(cls):
        return {"en", "es", "fr", "de"}

    @classmethod
    def supported_translations(cls, source_lang):
        return cls.available_languages
```

### 2. Registration

Register your plugin in `pyproject.toml` under the correct entry-point groups. Translators use `opm.lang.translate`. Detectors use `opm.lang.detect`:

```toml
[project.entry-points."opm.lang.translate"]
my-translator = "my_package.module:MyTranslator"

[project.entry-points."opm.lang.detect"]
my-detector = "my_package.module:MyDetector"
```

> The legacy Neon groups `neon.plugin.lang.translate` / `neon.plugin.lang.detect` are honoured as aliases by `ovos-plugin-manager`, but a plugin you write **should** register under the `opm.lang.*` groups.

## Standalone Usage

```python
from ovos_plugin_manager.language import find_tx_plugins, find_lang_detect_plugins

# Translation
tx_plugins = find_tx_plugins()
translator = tx_plugins["ovos-google-translate-plugin"]()
print(translator.translate("Hello", target="es"))

# Detection
detect_plugins = find_lang_detect_plugins()
detector = detect_plugins["ovos-lang-detector-fasttext-plugin"]()
print(detector.detect("Hola, como estas?"))
```

The fastText detector in this example [fails with NumPy 2](https://github.com/OpenVoiceOS/ovos-lang-detector-fasttext-plugin/issues/33), so it needs `"numpy<2"`.

A plugin that you construct this way does not read `mycroft.conf`. To load the configured plugins, use the factories:

```python
from ovos_plugin_manager.language import OVOSLangTranslationFactory, OVOSLangDetectionFactory

translator = OVOSLangTranslationFactory.create()
detector = OVOSLangDetectionFactory.create()
```

---
**Read next:** [Reference Overview](reference-overview.md)
**Related:** [Bidirectional Translation](bidirectional-translation.md) · [Translation Server](translate-server.md) · [Language Support](lang-support.md) · [Contributing Translations](ovos-localize-tutorial.md) · [OpenAI-compatible LLM Backend](openai-plugin.md)
