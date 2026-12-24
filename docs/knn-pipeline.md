# Hierarchical KNN Intent Pipeline
<!-- agent-hint
covers: The Hierarchical KNN intent pipeline plugin, its match process, stages, configuration and requirements.
source: OpenVoiceOS/ovos-hierarchical-knn-pipeline:ovos_hierarchical_knn_pipeline/__init__.py, OpenVoiceOS/ovos-hierarchical-knn-pipeline:ovos_hierarchical_knn_pipeline/classifier.py, OpenVoiceOS/ovos-hierarchical-knn-pipeline:ovos_hierarchical_knn_pipeline/encoders.py, OpenVoiceOS/ovos-hierarchical-knn-pipeline:train/preprocess_data.py, OpenVoiceOS/ovos-hierarchical-knn-pipeline:train/build_index.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! note "Maturity: Beta ⬤⬤⬤◯◯"
    In real use but still settling. Watch releases for the occasional breaking change. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    This is a *semantic* [intent](glossary.md) matcher: instead of matching keywords or example
    phrases literally, it understands what an utterance **means** by comparing it (via
    [embeddings](glossary.md)) to the labeled examples in a pre-built index. It picks the closest
    intent that is in the index and that your skills registered.
    It's the heavyweight option you reach for when the simpler, deterministic matchers
    ([Adapt](adapt-pipeline.md), [Padatious](padatious-pipeline.md)) can't confidently decide.

Not in the default pipeline. To use it, add its stage IDs to `intents.pipeline`. The three IDs are
`ovos-hierarchical-knn-pipeline-high`, `ovos-hierarchical-knn-pipeline-medium` and
`ovos-hierarchical-knn-pipeline-low`. An `intents.pipeline` list in your configuration replaces
the full default list. Add the stages to a copy of the
[default pipeline](pipelines-overview.md#available-pipeline-components).

!!! note "The plugin loads when it is installed"
    `ovos-core` loads each installed pipeline plugin at startup, also when `intents.pipeline` does
    not name it. At the first load, this plugin downloads its index and encoder, unless `index_dir`
    is set. Later loads use the local Hugging Face cache. Each load reads the index into memory.
    To stop this, uninstall the package.

!!! warning "Alpha channel only"
    With `ovos-core` 2.6.0a1 and later, you can keep the package installed and stop the load. Add
    `ovos-hierarchical-knn-pipeline` to `intents.blacklisted_pipelines`.

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    Hierarchical KNN is a **pipeline plugin** under **[OVOS-PIPELINE-1: Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It is not an intent engine as **[OVOS-INTENT-3 §6.2](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)** defines it, because it consumes no intent definitions. It classifies utterances against the labels of a pre-built index, and it uses the Adapt and Padatious manifests as a filter. See the [spec index](architecture-specs.md).

[`ovos-hierarchical-knn-pipeline`](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline)
is an intent-matching [pipeline plugin](pipelines-overview.md) (entry point `opm.pipeline`,
class `HierarchicalKNNIntentPipeline`) powered by a **two-stage hierarchical k-NN classifier**
backed by **IBM Granite** embeddings and a **[FAISS](https://github.com/facebookresearch/faiss)**
index.

## How it works

```mermaid
flowchart TD
    U[Utterance] --> E[Encode with Granite embedding model]
    E --> D[Stage 1: narrow to the likely domains]
    D --> N[Stage 2: k-NN search in the same FAISS index,\nonly the examples of those domains]
    N --> F{Filter to labels\nregistered by loaded skills}
    F --> B[Best surviving label + probability]
    B --> C{Probability clears\nstage threshold?}
    C -->|yes| I[Intent + confidence]
    C -->|no| X[No match, try next stage]
```

*Diagram: the utterance is embedded, narrowed to the likely domains, compared with the labeled examples of those domains in the k-NN index, filtered to intents the loaded skills actually registered, and accepted only if the winning label's probability clears the current stage's threshold.*

- **Two-stage search**: it first narrows to the likely **domains**, then to the **intent** within
  them, using Wu-Lin pairwise probability estimation. This keeps search fast as the intent set
  grows.
- It classifies utterances into the intent labels of its **pre-built index**, and **ignores** each
  label that no loaded skill registered. The pipeline reads the registered Adapt and
  Padatious intents from the bus at runtime and uses them only as a filter. It does not add them
  to the index, so another stage must match an intent that the index does not contain.
- Search is automatically scoped to the **domains of loaded skills** (domain pre-filtering).

It works well as a **high-recall semantic stage** for cases where the deterministic engines
fail to produce a high-confidence match. It is conceptually similar to
[Model2Vec](m2v-pipeline.md), but uses a pre-built FAISS index and a hierarchical classifier.

!!! warning "Alpha channel only"
    A disabled intent can still match, if the labels of your index have no `.intent` suffix.
    Prerelease Padatious turns an intent off for one session on the `ovos.intent.disable` message
    (OVOS-INTENT-4 §8.5). This plugin does not read that message or `ovos.intent.enable`. The
    intent stays in the Padatious manifest, so the pipeline can still match it from such an index.
    The labels of the published index have the suffix, and release 0.0.1 matches none of them with
    `ovos-padatious` 2.0.1a1 and later. See
    [architecture issue 247](https://github.com/OpenVoiceOS/architecture/issues/247). To keep the
    pipeline from matching an intent, add its label to `ignore_intents`.

---

## Worked example

Suppose a device ships this pipeline config. The `pipeline` list is short for the example:

```json
{
  "intents": {
    "ovos-hierarchical-knn-pipeline": {
      "hf_repo_id": "fdemelo/ovos-hierarchical-knn-granite-97m-multilingual-r2",
      "conf_high": 0.7,
      "conf_medium": 0.5,
      "conf_low": 0.15
    },
    "pipeline": [
      "ovos-padatious-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-hierarchical-knn-pipeline-high",
      "ovos-hierarchical-knn-pipeline-medium",
      "ovos-fallback-pipeline-plugin-low"
    ]
  }
}
```

The device runs the stable releases `ovos-skill-weather` 1.0.6 and `ovos-padatious` 1.4.3. The skill
has registered the Padatious intent `ovos-skill-weather.openvoiceos:is_clear.intent`. The user says
"how's the sky looking today", and neither Padatious nor Adapt matches it. The pipeline reaches
`ovos-hierarchical-knn-pipeline-high`:

1. `_match()` (`ovos_hierarchical_knn_pipeline/__init__.py`) encodes the utterance
   and calls `self.model.predict_proba([utterance])`, the two-stage domain-then-intent
   search in `HierarchicalPairKNNClassifier`. The best label is `is_clear.intent` of the weather
   skill, with a probability of 0.66.
2. The raw prediction is filtered against `self.intents`, the set of labels that the
   pipeline read from the Adapt and Padatious manifests on the bus
   (`intent.service.adapt.manifest`, `intent.service.padatious.manifest`). The label is in the
   index and is registered with the same name, so it stays. The filter drops a label of a skill
   that is not installed, also when that label has the highest probability.
3. 0.66 is less than `conf_high` (`0.7`), so `match_high` returns `None`. The next stage in the
   pipeline is `ovos-hierarchical-knn-pipeline-medium`. There the label clears `conf_medium`
   (`0.5`), and `match_medium` returns an `IntentHandlerMatch` for it.

!!! warning "Alpha channel only"
    With `ovos-padatious` 2.0.1a1 and later, release 0.0.1 of this plugin matches nothing from the
    published index. Release 0.0.1, the latest on PyPI, compares exact names. Each intent label in
    the published index ends in `.intent`, for example
    `ovos-skill-weather.openvoiceos:is_clear.intent`. These Padatious releases report their
    intents without that suffix, so the filter drops each label.

An index that you train with
[`train/preprocess_data.py`](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline/blob/dev/train/preprocess_data.py)
has labels without the `.intent` suffix. Release 0.0.1 compares exact names. From such an index,
it does not match the intents that `ovos-padatious` 1.4.3 reports with the suffix.

The plugin also allows three special labels that no skill registers: `ocp:play`,
`common_query:common_query` and `stop:stop`. Each one needs its own pipeline plugin in
`session.pipeline`: `ovos-ocp-pipeline-plugin`, `ovos-common-query-pipeline-plugin` or
`ovos-stop-pipeline-plugin`. The published index names them with the `.intent` suffix, for example
`stop:stop.intent`, so with that index the plugin drops them on both channels.

---

## When to use it, and when not to

Use the Hierarchical KNN pipeline as a **semantic safety net** behind Adapt and
Padatious, on hardware that can spare roughly 360 MB of storage and an AVX2 CPU. It helps
most when your skills see a lot of paraphrasing you did not anticipate and you
already accept the cost of a heavier matcher.

Do not reach for it first. It is not in the default pipeline, and for good reasons:

* It downloads and holds a ~98 MB embedding model plus a FAISS index in memory,
  a real cost on a Raspberry Pi or similar constrained device.
* It only covers 11 languages. Outside those, it will not match anything useful.
* It needs an AVX2-capable CPU for the quantised encoder, which rules out some
  low-power boards.
* It generalizes, so like [Model2Vec](m2v-pipeline.md) it can claim an utterance
  a more precise deterministic engine would have nailed if placed after it in
  the pipeline. Keep Padatious and Adapt's high-confidence stages ahead of it.

If your hardware cannot afford the footprint, [Model2Vec](m2v-pipeline.md) is a
lighter semantic alternative. If you need literal or fuzzy matching without any
embedding model at all, see [Padacioso](padacioso.md) or [Nebulento](nebulento.md).

## Requirements & footprint

- **Languages**: en, pt, es, fr, it, de, nl, ca, gl, da, eu (11) in the
  [published index](https://huggingface.co/fdemelo/ovos-hierarchical-knn-granite-97m-multilingual-r2).
  The same list is the `--langs` default of
  [`train/build_index.py`](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline/blob/dev/train/build_index.py).
- **Model**: IBM Granite Embedding 97M Multilingual R2 (quantised ONNX, ~98 MB).
- **Index**: FAISS IVF+PQ — fast and memory-efficient for edge devices.
- The quantised encoder (`model_quint8_avx2.onnx`) requires an **AVX2-capable CPU**. The
  index (~233 MB) and the encoder are ~330 MB together. The full download is ~360 MB.

```bash
pip install ovos-hierarchical-knn-pipeline "tokenizers<1"
```

!!! warning "Keep `tokenizers` below 1.0"
    Release 0.0.1, the latest on PyPI, cannot load its encoder with `tokenizers` 1.0, so its match
    calls fail.

!!! warning "Alpha channel only"
    Release 0.0.1 requires `ovos-workshop` below 9 and `ovos-plugin-manager` below 3. On a
    prerelease install, `pip` replaces later releases of these two packages with older ones.

## Configuration

Settings live under `intents.ovos-hierarchical-knn-pipeline` in `mycroft.conf`:

```json
{
  "intents": {
    "ovos-hierarchical-knn-pipeline": {
      "hf_repo_id": "fdemelo/ovos-hierarchical-knn-granite-97m-multilingual-r2",
      "conf_high": 0.7,
      "conf_medium": 0.5,
      "conf_low": 0.15,
      "ignore_intents": [],
      "timeout": 1
    }
  }
}
```

| Key | Default | Meaning |
|-----|---------|---------|
| `index_dir` | *(unset)* | Load a pre-built FAISS index from a local directory instead of downloading one. Takes priority over `hf_repo_id` when set. |
| `hf_repo_id` | `fdemelo/ovos-hierarchical-knn-granite-97m-multilingual-r2` | Hugging Face repo to download the classifier/index from when `index_dir` isn't set. |
| `hf_cache_dir` | *(unset)* | Local cache directory for the downloaded Hugging Face files. |
| `ignore_intents` | `[]` | Intent labels to exclude from matching even if registered. |
| `conf_high` | `0.7` | Minimum confidence for a `match_high` result. |
| `conf_medium` | `0.5` | Minimum confidence for a `match_medium` result. |
| `conf_low` | `0.15` | Minimum confidence for a `match_low` result. |
| `renormalize` | `false` | Re-scale surviving probabilities to sum to 1 before threshold checks. Off by default: the classifier already renormalizes internally, so turning this on re-scales a second time over only the registered intents and loses information about how confident the classifier was overall. |
| `timeout` | `1` | Seconds that the plugin waits for each of the Adapt and Padatious intent manifests on the bus, when the pipeline syncs the list of registered intents. It does not limit the match. |

!!! warning "Alpha channel only"
    `ovos-core` 3.7.0a1 and later also reads `match_timeout` from this section. It is the number of
    seconds that one match call can take before it counts as no match. The default is
    `intents.match_timeout`, else `10`. The intent service reads this key, not the plugin. See
    [Intent pipeline limits](core.md#intent-pipeline-limits).

See [Pipelines Overview](pipelines-overview.md) for how to place it in your pipeline and how
matchers are ordered. For lighter alternatives see [Padacioso](padacioso.md) (literal),
[Nebulento](nebulento.md) (fuzzy), or [Palavreado](palavreado.md) (keyword).

---
**Read next:** [OCP Pipeline](ocp-pipeline.md)
**Related:** [Model2Vec Pipeline](m2v-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [Adapt Pipeline](adapt-pipeline.md) · [Debugging Intent Matching](debugging-intent-matching.md) · [Building Your Pipeline](building-your-pipeline.md)
