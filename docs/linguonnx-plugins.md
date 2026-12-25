# linguonnx Language Plugins

<!-- agent-hint
covers: the ovos-plugin-linguonnx language detection and translation plugins, their settings, the model size cap and the memory bounds.
source: OpenVoiceOS/ovos-plugin-linguonnx:ovos_plugin_linguonnx/translate.py, OpenVoiceOS/ovos-plugin-linguonnx:ovos_plugin_linguonnx/detect.py, TigreGotico/linguonnx:linguonnx/translate/graph.py, TigreGotico/linguonnx:linguonnx/translate/__init__.py, OpenVoiceOS/ovos-translate-server:ovos_translate_server/__init__.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: translation-plugins.md
-->

--8<-- "snippets/alpha-only.md"

!!! abstract "In a nutshell"
    One package gives OVOS offline language detection and offline translation. It runs the models on your own machine, so text never leaves the device. It reaches hundreds of languages by routing a translation through one or two models instead of holding a single large one. The sections below show how to install it, how to configure it, and which settings bound the memory it uses. See [Translation Plugins](translation-plugins.md) and the [Glossary](glossary.md).

`ovos-plugin-linguonnx` ships two plugins in one package:

| Plugin id (use this in config) | Entry-point group | Job |
|---|---|---|
| `ovos-lang-detect-plugin-linguonnx` | `opm.lang.detect` | Detect the language of a string |
| `ovos-translate-plugin-linguonnx` | `opm.lang.translate` | Translate a string between languages |

Both run on ONNX Runtime. Neither needs torch. Both work offline after the models are in the local cache.

## Installation

The plugin needs Python 3.11 or newer.

```bash
pip install -U --pre ovos-plugin-linguonnx
```

A `pt-PT` target, and a `pt-PT` to `pt-BR` request, need the `rules` extra of linguonnx. It adds the `desacordo_ortografico` word converter as the last step:

```bash
pip install -U --pre "linguonnx[rules]"
```

Without the extra, the output of the default `en` to `pt-PT` route keeps European nouns, but it has Brazilian grammar and many Brazilian words. A `pt-PT` to `pt-BR` request raises `ValueError`, because the plugin converts the `NoRouteError` of `linguonnx`.

Models download from HuggingFace on first use. Constructing a plugin downloads nothing. The first `detect()` or `translate()` call does the download.

## Configuration

Select both plugins in the `language` section of `mycroft.conf`. Put each plugin's own settings in a sub-section named after the plugin id:

```json
{
  "language": {
    "detection_module": "ovos-lang-detect-plugin-linguonnx",
    "translation_module": "ovos-translate-plugin-linguonnx",
    "ovos-lang-detect-plugin-linguonnx": {
      "collapse_varieties": true
    },
    "ovos-translate-plugin-linguonnx": {
      "precision": "int8",
      "max_model_mb": 500,
      "oversize_fallback": true,
      "count_cached_as_free": false,
      "max_concurrent_translations": 2
    }
  }
}
```

The plugin id appears twice on purpose. `detection_module` and `translation_module` say *which* plugin to load. The sub-section of the same name holds the settings that plugin receives. A plain value placed directly in `language` also reaches both plugins. The sub-section overrides it. Put `linguonnx` settings in the sub-section.

[`ovos-translate-server`](translate-server.md) reads other sections. For the server, put the translator settings in `translation.ovos-translate-plugin-linguonnx`. Put the detector settings in `language_detection.ovos-lang-detect-plugin-linguonnx`. The server does not read the `language` section.

Every setting is optional. The translation plugin does not pass a setting that you leave out, so the `linguonnx` library sets its default. The detection plugin has its own defaults, listed in [Detection Settings](#detection-settings).

## Translation Settings

| Setting | Default | What it does |
|---|---|---|
| `models` | unset | Exact registry ids to route over. Overrides the precision, licence and quality filters. It also lifts the default size cap, unless you set `max_model_mb`, `LINGUONNX_MAX_MODEL_MB` or `LINGUONNX_MAX_DOWNLOAD_MB`. |
| `model` | unset | Pins one model. Shorthand for `models: [<id>]`. |
| `prefer` | `"fewest_hops"` | Route ranking. `"dedicated"` prefers a bilingual model over a multilingual one, even at the cost of an extra hop. |
| `max_hops` | `2` | How many models a route may chain. `1` allows direct models only. `2` allows one pivot language. |
| `pivot_ranking` | `"auto"` | How to order pivot languages. `"auto"` uses phonological distance when `linguonnx[distance]` is installed, and the curated table otherwise. `"phonological"` and `"table"` force one. |
| `pivot_preference` | library list | Ordered pivot languages for a two-hop route. |
| `max_routes` | `10` | Deprecated. It has no effect on translation through the plugin. |
| `include_noncommercial` | `false` | Adds models with a non-commercial licence, such as NLLB-200, to the graph. |
| `precision` | `"int8"` | `"int8"` uses the quantized models. `"fp32"` uses the full ones, at roughly four times the disk and memory. `null` allows both. |
| `max_model_mb` | `2048`, or `LINGUONNX_MAX_DOWNLOAD_MB` when that is lower | Size cap, in MB, on a single model in the routing graph. The environment variable `LINGUONNX_MAX_MODEL_MB` replaces the default. `null` removes the cap. |
| `oversize_fallback` | on, unless you set a cap | Turns `max_model_mb` from a filter into a preference. When unset, it is on under the library default cap, and off under a cap from `max_model_mb` or `LINGUONNX_MAX_MODEL_MB`. |
| `count_cached_as_free` | the opposite of `oversize_fallback` | Whether a model already in the local cache is exempt from `max_model_mb`. |
| `model_cache_size` | `4` | How many loaded models stay in memory, least-recently-used evicted first. |
| `max_loaded_mb` | unset | Byte budget, in MB, for the loaded-model cache. |
| `max_concurrent_translations` | unset | How many translations may run at once. |
| `exclude_flagged` | `false` | Drops any model the `linguonnx` quality sweep flags. |
| `min_chrf` | unset | Drops any model whose recorded chrF score against a reference corpus is below this value. A model with no such score stays. |
| `num_beams` | `4` | Beam width. `1` is greedy decoding, about four times faster. |
| `max_new_tokens` | `128` | Output length cap for each sentence on each hop, in tokens. |
| `length_penalty` | `1.0` | Length term in the beam score. |
| `no_repeat_ngram_size` | `0` | Blocks a repeated n-gram of this size. `0` blocks nothing. |
| `fetch_on_demand` | `true` | Lets a request download a model that is not in the cache. `false` routes over cached models only. |
| `providers` | unset | ONNX Runtime execution providers. |
| `threads` | unset | ONNX Runtime threads for each model session, a non-negative integer. `0` lets ONNX Runtime choose. When unset, `linguonnx` reads the environment variable `LINGUONNX_THREADS`. |
| `generation` | unset | A mapping that can hold `num_beams`, `max_new_tokens`, `length_penalty` and `no_repeat_ngram_size`. A flat key with the same name wins. |

### What the translator does for you

- Long input is translated one sentence at a time. The sentences are joined with the source whitespace, or with no space for a Japanese, Chinese or Thai target. A model given several sentences at once can stop early and lose the rest.
- When the output reaches `max_new_tokens` before the model ends the sentence, `translate()` raises `OutputTruncatedError`. It does not return a cut translation. Raise `max_new_tokens` for long sentences.
- With `no_repeat_ngram_size` at `0`, the translator first decodes such a sentence a second time. That pass blocks repeated groups of three tokens, to stop a loop. The error occurs only when the second pass also reaches the limit.
- A model that needs an optional extra that is not installed is never put on a route.
- A model that the quality sweep flags serves a pair only when no other model does.
- When a route drops the region of the target, for example `es-CO` translated as `es`, `translate()` logs a message the first time that it serves that target. It is a warning when the cap, a filter or a missing extra leaves out a model or converter for that region. The warning names it. Otherwise the message is at `DEBUG` level.

### Source, target and errors

When the caller gives no target, the translator uses `internal`, then `lang`, then `en`. When the caller gives no source, it uses `lang`, then `en`. It does not detect the source language.

A pair with no route raises `ValueError`. A source and a target that resolve to the same model language, such as `en` to `en-US`, have no route. A variety pair that a converter serves, such as `pt-PT` to `pt-BR`, is an exception. Script or region forms that a model keeps apart, such as `zh` and `zh-Hant`, are different model languages and can have a route. When your `max_model_mb` or `LINGUONNX_MAX_MODEL_MB` setting admits a model that is larger than the download budget (`LINGUONNX_MAX_DOWNLOAD_MB`), and the model is not in the cache, `translate()` raises `RuntimeError`. Under the default cap, the router leaves out such a model, and a pair that only it serves raises `ValueError`.

### The size cap prefers small models

The library default already prefers small models. With no cap set, `max_model_mb` is 2048 MB and `oversize_fallback` is on, so a large model serves only the pairs that no smaller unflagged model covers.

A cap that you set, in `max_model_mb` or `LINGUONNX_MAX_MODEL_MB`, is a filter on downloads. A language that lives only inside an oversized model that is not in the cache becomes unroutable. A cached model passes the cap. Set `count_cached_as_free: false` to apply the cap to cached models too. Set `oversize_fallback: true` to make your cap a preference instead. Every pair that an unflagged model under the cap can serve is still served by that small model. A pair escalates to the smallest sufficient model above the cap in two cases. In the first case, nothing under the cap covers it. In the second case, each route under the cap uses a flagged model, and a larger model gives a route without one. The cap then shrinks load latency without deleting the long tail of languages.

The example above sets `max_model_mb: 500`, `oversize_fallback: true` and `count_cached_as_free: false`. With it, `en -> ca` routes through the 157 MB `opus-mt-en-ca-int8` model. The default cap selects the 1.8 GB `aina-translator-en-ca-int8` model instead. A pair that no model under 500 MB covers escalates to the smallest model above the cap that covers it. A language flag stops this. `madlad400-3b-mt` covers Chuvash but is flagged "answers in ru". The router removes that edge, so `en -> cv` raises `ValueError` with or without the cap.

!!! warning "`LINGUONNX_MAX_DOWNLOAD_MB` ceilings the escalation"
    `LINGUONNX_MAX_DOWNLOAD_MB` is an environment variable, not a config key. It defaults to `8192` (MB) and caps how large a model the escalation may fetch. Set it at or near your `max_model_mb` value and the escalation collapses: routable languages drop to the same set as no fallback at all. For the coverage of each budget, see [What a budget costs in coverage](https://github.com/TigreGotico/linguonnx/blob/dev/docs/routing.md#what-a-budget-costs-in-coverage). Keep the default unless you want to bound the fallback.

### Bounding memory

`max_concurrent_translations` is the only setting that bounds peak memory. A model that a thread is decoding with is resident because that thread holds it, not because the cache kept it, so no cache setting can reach it. Translation endpoints are commonly served from a threadpool, so peak memory otherwise scales with whatever that pool admits. Requests over the limit wait for a slot.

`model_cache_size` and `max_loaded_mb` bound what the cache *retains*. Four Marian models are about 1.4 GB. Four MADLAD-400-3B models are about 20 GB, so a count alone is a poor bound on a mixed graph. For the per-model sizes, see the [`linguonnx` model list](https://github.com/TigreGotico/linguonnx/blob/dev/docs/models.md).

## Detection Settings

| Setting | Default | What it does |
|---|---|---|
| `model` | `"glotlid-int8"` | Which model to run, an id from the [`linguonnx` detection models](https://github.com/TigreGotico/linguonnx/blob/dev/docs/detect.md). The licences differ: for example, `openlid` is GPL-3.0 and `lid218e` is CC-BY-NC-4.0. |
| `collapse_varieties` | `true` | Reports the macrolanguage instead of the detected variety. |
| `min_confidence` | `0.0` | Below this score, `detect()` returns the configured `lang` instead of a guess. |

`collapse_varieties` matters because OVOS accepts a detected language only when it is close to an enabled language. `ovos-core` uses `closest_lang` from [`ovos-spec-tools`](spec-tools-lib.md), which measures the [`linguatag`](https://github.com/TigreGotico/linguatag) distance. It accepts a distance of 10 or less. When it rejects a detected tag, OVOS uses the language of the message.

- A region subtag stays inside the bound: `ar-SA` resolves to `ar`.
- An Arabic variety in Arabic script, such as `arz`, is at most 5 from `ar`. It resolves even when it is not collapsed.
- A Chinese variety such as `yue` is a different language from `zh` in Simplified script. With `zh` enabled, OVOS rejects an uncollapsed `yue` tag.
- A collapsed Chinese tag keeps its script, so `yue-Hani` becomes `zh-Hani`. A bare `zh` means Simplified script, and OVOS also rejects `zh-Hani` and `zh-Hant` against it.

Set `collapse_varieties: false` when the caller reads the dialect itself, for example to log it or to route on it.

## Public Instance

A community instance of [`ovos-translate-server`](translate-server.md) runs these plugins at `https://translate.openvoiceos.pt`. Point [`ovos-translate-plugin-server`](translation-plugins.md#configuring-ovos-translate-plugin-server) at that bare base URL with `host` (the server's root path serves no page of its own — check it is up via [`/status`](https://translate.openvoiceos.pt/status)).

--8<-- "snippets/community-servers.md"

## Further Reading

The plugin repository documents detection, translation, routing and error handling in full:

- [`ovos-plugin-linguonnx`](https://github.com/OpenVoiceOS/ovos-plugin-linguonnx) — the plugins.
- [`linguonnx`](https://github.com/TigreGotico/linguonnx) — the engine, the model list, and the routing rules.
- [`linguonnx` documentation index](https://github.com/TigreGotico/linguonnx/blob/dev/docs/index.md) — the list of the documentation pages.

---
**Read next:** [Translation Plugins](translation-plugins.md)
**Related:** [Bidirectional Translation](bidirectional-translation.md) · [Translate Server](translate-server.md) · [Public Server Stack](public-server-stack.md) · [Configuration Management](config.md)
