# Hierarchical KNN Intent Pipeline

!!! note "Maturity: Beta ⬤⬤⬤◯◯"
    In real use but still settling. Watch releases for the occasional breaking change. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    This is a *semantic* [intent](glossary.md) matcher: instead of matching keywords or example
    phrases literally, it understands what an utterance **means** by comparing it (via
    [embeddings](glossary.md)) to the labeled examples in a pre-built index. It picks the closest
    intent that is in the index and that your skills registered.
    It's the heavyweight option you reach for when the simpler, deterministic matchers
    ([Adapt](adapt-pipeline.md), [Padatious](padatious-pipeline.md)) can't confidently decide.

Not in the default pipeline. Add its stage IDs to `intents.pipeline` explicitly to use it.

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    Hierarchical KNN is a **pipeline plugin** under **[OVOS-PIPELINE-1: Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It fills the **template-intent** engine role of **[OVOS-INTENT-3 §5-§6](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)** over the **[OVOS-INTENT-1 grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)**. Its embedding/k-NN matching is one of the engine-specific strategies INTENT-3 §8 leaves open. See the [spec index](architecture-specs.md).

[`ovos-hierarchical-knn-pipeline`](https://github.com/OpenVoiceOS/ovos-hierarchical-knn-pipeline)
is an intent-matching [pipeline plugin](pipelines-overview.md) (entry point `opm.pipeline`,
class `HierarchicalKNNIntentPipeline`) powered by a **two-stage hierarchical k-NN classifier**
backed by **IBM Granite** embeddings and a **[FAISS](https://github.com/facebookresearch/faiss)**
index.

## How it works

```mermaid
flowchart TD
    U[Utterance] --> E[Encode with Granite embedding model]
    E --> D[Stage 1: narrow to likely domain]
    D --> N[Stage 2: k-NN search\nwithin that domain's FAISS index]
    N --> F{Filter to labels\nregistered by loaded skills}
    F --> B[Best surviving label + probability]
    B --> C{Probability clears\nstage threshold?}
    C -->|yes| I[Intent + confidence]
    C -->|no| X[No match, try next stage]
```

*Diagram: the utterance is embedded, narrowed to a likely domain, searched against that domain's k-NN index for the closest labeled example, filtered to intents the loaded skills actually registered, and accepted only if the winning label's probability clears the current stage's threshold.*

- **Two-stage search**: it first narrows to the likely **domain**, then to the **intent** within
  it, using Wu-Lin pairwise probability estimation. This keeps search fast as the intent set
  grows.
- It classifies utterances into the intent labels of its **pre-built index**, and **ignores** each
  label that no loaded skill registered. The pipeline reads the registered Adapt and
  Padatious intents from the bus at runtime and uses them only as a filter. It does not add them
  to the index, so another stage must match an intent that the index does not contain.
- Search is automatically scoped to the **domains of loaded skills** (domain pre-filtering).

It works well as a **high-recall semantic stage** for cases where the deterministic engines
fail to produce a high-confidence match. It is conceptually similar to
[Model2Vec](m2v-pipeline.md), but uses a pre-built FAISS index and a hierarchical classifier.

---

## Worked example

Suppose a device ships this pipeline config:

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

!!! warning "The published index matches nothing with ovos-padatious 2.0.1a1 and later"
    The filter compares exact names. Each intent label in the published index ends in `.intent`,
    for example `ovos-skill-weather.openvoiceos:is_clear.intent`. `ovos-padatious` 2.0.1a1 and later
    reports its intents without that suffix, so the filter drops every label and the pipeline never
    matches. An index that you train with `train/preprocess_data.py` has the same limit, because the
    script adds the suffix to each label.

The plugin also allows three special labels that no skill registers: `ocp:play`,
`common_query:common_query` and `stop:stop`. Each one needs its own pipeline plugin in
`session.pipeline`: `ovos-ocp-pipeline-plugin`, `ovos-common-query-pipeline-plugin` or
`ovos-stop-pipeline-plugin`. The published index names them with the `.intent` suffix, for example
`stop:stop.intent`, so with that index the plugin drops them on both channels.

---

## When to use it, and when not to

Use the Hierarchical KNN pipeline as a **semantic safety net** behind Adapt and
Padatious, on hardware that can spare roughly 560 MB and an AVX2 CPU. It helps
most when your skills see a lot of paraphrasing you did not anticipate and you
already accept the cost of a heavier matcher.

Do not reach for it first. It is not in the default pipeline, and for good reasons:

* It downloads and holds a ~94 MB embedding model plus a FAISS index in memory,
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

- **Languages**: en, pt, es, fr, it, de, nl, ca, gl, da, eu (11).
- **Model**: IBM Granite Embedding 97M Multilingual R2 (quantised ONNX, ~94 MB).
- **Index**: FAISS IVF+PQ — fast and memory-efficient for edge devices.
- The quantised encoder (`model_quint8_avx2.onnx`) requires an **AVX2-capable CPU**. Total
  footprint is ~560 MB (index + encoder).

```bash
pip install ovos-hierarchical-knn-pipeline
```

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
      "timeout": 1,
      "match_timeout": 10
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
| `match_timeout` | `intents.match_timeout`, else `10` | Seconds that one match call can take before it counts as no match. The intent service reads this key, not the plugin, and only in `ovos-core` 3.7.0a1 and later. See [Intent pipeline limits](core.md#intent-pipeline-limits). |

See [Pipelines Overview](pipelines-overview.md) for how to place it in your pipeline and how
matchers are ordered. For lighter alternatives see [Padacioso](padacioso.md) (literal),
[Nebulento](nebulento.md) (fuzzy), or [Palavreado](palavreado.md) (keyword).

---
**Read next:** [OCP Pipeline](ocp-pipeline.md)
**Related:** [Model2Vec Pipeline](m2v-pipeline.md) · [Padatious Pipeline](padatious-pipeline.md) · [Adapt Pipeline](adapt-pipeline.md)
