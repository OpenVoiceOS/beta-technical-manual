# Model2Vec Intent Pipeline

<!-- agent-hint
covers: the Model2Vec intent pipeline plugins, their modes, configuration keys, models, training and embeddings plugin
source: OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/__init__.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/model.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/matching.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/registration.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/intent4.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/strategies.py, OpenVoiceOS/ovos-m2v-pipeline:ovos_m2v_pipeline/embeddings.py, OpenVoiceOS/ovos-m2v-pipeline:pyproject.toml, OpenVoiceOS/ovos-m2v-pipeline:train/sources.yaml, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: pipelines-overview.md
-->

!!! note "Maturity — Beta ⬤⬤⬤◯◯"
    In real use but still settling — watch releases for the occasional breaking change. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    This is another tool that figures out which skill should handle what you said. Instead of matching exact keywords or memorized examples, it compares the *meaning* of your words to the commands it knows. This means it can still understand you when you phrase things differently than expected. Think of it as recognizing that "turn the music down" and "lower the volume" are asking for the same thing. It is meant to work alongside the keyword-based [Adapt](adapt-pipeline.md) and example-based [Padatious](padatious-pipeline.md) tools, not replace them. See the [Glossary](glossary.md) for unfamiliar terms.

Shipped in the [default pipeline](pipelines-overview.md).

The sections below are for people who deploy or customize OVOS.

??? info "📐 Formal specification"
    Model2Vec is a **pipeline plugin** under **[OVOS-PIPELINE-1 — Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. It serves the same **template-intent** role as Padatious in **[OVOS-INTENT-3 — Intent Definition §5](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md)**. It classifies the utterance, but it does not extract slot values from the text (see below). Its matching strategy is static embeddings, and INTENT-3 §8 leaves that strategy unconstrained. Skill resources are written in the **[OVOS-INTENT-1 grammar](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md)**. See the [spec index](architecture-specs.md).

The **[Model2Vec Intent Pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline)** matches utterances to skill intents using
[Model2Vec](https://github.com/MinishLab/model2vec) static embeddings instead of
deterministic parsers. Where Adapt looks for keywords and Padatious learns from
example sentences, this pipeline embeds the utterance as a vector and picks the
closest known intent. That makes it more forgiving of paraphrases and word order,
and it works across languages when a multilingual model is used.

It is meant to **augment** Adapt and Padatious, not replace them. Put a Model2Vec
matcher in your pipeline alongside the others and let confidence ordering decide.
The Padatious plugin is legacy. For a fresh installation, its maintainers recommend
Model2Vec or [Nebulento](nebulento.md).

---

## Quick start

!!! warning "Alpha channel only"
    This page describes the prerelease of `ovos-m2v-pipeline`. The stable release on PyPI
    has no prototype mode and no `models` key. `pip` needs `--pre` to install the prerelease.
    The `plugins` extra of the prerelease `ovos-core` also installs it.

Install the plugin:

```bash
pip install -U --pre ovos-m2v-pipeline
```

The default `intents.pipeline` in `mycroft.conf` already contains `ovos-m2v-pipeline-high`.
After the install, no configuration is necessary. The default list of a prerelease
`ovos-config` is:

--8<-- "snippets/default-pipeline.md"

!!! warning "Alpha channel only"
    The default list of the stable `ovos-config` does not have
    `ovos-padatious-pipeline-plugin-medium`.

`intents.pipeline` replaces the whole list. To add `ovos-m2v-pipeline-medium` or
`ovos-m2v-pipeline-low`, copy the full default list and insert the new entry. Do not write
a list that has only some of the entries. See [Building your pipeline](building-your-pipeline.md).

!!! warning "`ovos-config autoconfigure` sets a model"
    The recommended configurations that `ovos-config autoconfigure` merges can set
    `intents.ovos-m2v-pipeline.model` to an older `Jarbas/ovos-model2vec-intents-*` model.
    To use the default model, delete the `model` key from your user `mycroft.conf`.

The plugin downloads and loads the model at first use, not at startup. A match waits
`model_load_budget` seconds (default `0.5`) for the load. If the load takes longer, the
utterance gets no Model2Vec match and goes to the next pipeline stage. To load the model at
startup, set `"preload_model": true` in `intents.ovos-m2v-pipeline`.

The sections below cover how matching works and how to tune it.

---

## How it works

The plugin (`Model2VecIntentPipeline`) is a `ConfidenceMatcherPipeline`, so it
exposes three confidence tiers, `match_high`, `match_medium`, and `match_low`, that
become the pipeline matcher IDs `ovos-m2v-pipeline-high` / `-medium` / `-low`.

By default, `ovos-m2v-pipeline-high` and `-medium` use the trained classifier.
`ovos-m2v-pipeline-low` uses a prototype stage built from the templates of the loaded
skills, so it can match a skill that the model was not trained on.

For an utterance, the classifier:

1. Embeds the text with the configured Model2Vec model.
2. Scores every label the model knows about.
3. Keeps only labels that belong to **registered** Adapt/Padatious
   intents (the pipeline tracks them over the bus via
   `intent.service.adapt.manifest` / `intent.service.padatious.manifest` and the
   `register_intent` / `padatious:register_intent` / `detach_intent` /
   `detach_skill` events). Three special labels, `ocp:play`,
   `common_query:common_query`, and `stop:stop`, are also allowed, but only when the
   corresponding downstream pipeline (`ovos-ocp-pipeline-plugin`,
   `ovos-common-query-pipeline-plugin`, `ovos-stop-pipeline-plugin`) is present in
   the session's pipeline list.
4. Returns the highest-scoring label as an `IntentHandlerMatch` if its score
   clears the tier threshold (`conf_high` / `conf_medium` / `conf_low`).

The pipeline also reads the OVOS-INTENT-4 topics `ovos.intent.register.template`,
`ovos.entity.register`, `ovos.intent.deregister`, `ovos.entity.deregister`,
`ovos.skill.deregister`, `ovos.intent.enable` and `ovos.intent.disable`. It does not read
`ovos.intent.register.keyword`.

Because matching is restricted to intents that are actually loaded, the model can
ship knowledge of many skills without firing for skills you do not have installed.

`requires_context` and `excludes_context` gate a label: the pipeline checks them before it
accepts the match. The classifier reads them from the `ovos.intent.register.template` message
only. A prototype stage also reads them from `padatious:register_intent`.

!!! warning "Alpha channel only"
    The prerelease `ovos-workshop` sends both messages. The stable `ovos-workshop` sends only
    `padatious:register_intent`, without these two fields.

!!! note "Model2Vec classifies; it does not extract `{slot}` values from the utterance"
    A `.intent` sample can declare `{slot}` placeholders, but Model2Vec does not read slot
    values from the utterance text as Padatious and Padacioso do. A declared slot gets a value
    from two sources only:

    * `session.intent_context` (OVOS-CONTEXT-1 §7)
    * for a typed slot such as `{number:amount}`, the `typed_slots` map of the utterance
      (OVOS-INTENT-1 §5.6)

    A slot without a value is not in the match data. Model2Vec also does not check required
    slots. A skill that needs slot values from free text needs Padatious or Padacioso before
    Model2Vec in the pipeline.

```mermaid
flowchart TD
    U[Utterance] --> E[Embed with Model2Vec model]
    R[Registered Adapt/Padatious\nintent labels] --> F
    E --> SC[Score every known label]
    SC --> F{Filter to\nregistered labels}
    F --> B[Keep best-scoring label]
    B --> C{Score clears\nstage threshold?}
    C -->|yes| I[Intent + confidence]
    C -->|no| N[No match, try next stage]
```

*Diagram: the utterance is embedded, scored against every label the model knows, filtered down to labels that are actually registered by loaded skills, and the best surviving label is accepted only if it clears the current stage's threshold.*

### What removes a match

The pipeline drops an intent before the threshold test when one of these is true:

* The utterance contains a phrase from the intent's `.blacklist` file.
* The intent has a `.required` file, and the utterance contains none of its keywords.
* The session lists the intent in `blacklisted_intents`, or its skill in `blacklisted_skills`.
* `ovos.intent.disable` disabled the intent for the session, or for the `default` session. A disable
  under the `default` session applies to all sessions.
* The context gate of the intent is not satisfied.
* `ignore_intents` lists the intent.

The `.blacklist` and `.required` content comes from the `ovos.intent.register.template`
message. For more help, see [Debugging intent matching](debugging-intent-matching.md).

---

## Two operating modes

The pipeline has a `mode` config key:

* **`classifier`** (default): loads a `StaticModelPipeline` (embedding model plus
  a trained linear classifier head). Scores are softmax probabilities. This is the
  mode that the published `OpenVoiceOS/ovos-m2v-intents-*` models use.
* **`prototype`**: loads a bare `StaticModel` (embeddings only, no trained head)
  and builds a prototype store from the example utterances that skills provide when
  they register template intents (`padatious:register_intent` or
  `ovos.intent.register.template`). Scores are cosine similarities. Adapt intents
  (which have no example sentences) are tracked by name but not matched in this
  mode. An unchanged registration is loaded from an on-disk cache instead of
  re-encoded on every boot; when a skill or intent detaches, the plugin deletes
  only the cache entries of that skill or intent (see `prototype_cache` below).

A second entry point, `ovos-m2v-prototype-pipeline`
(`Model2VecPrototypePipeline`), is the prototype mode exposed as a standalone
plugin so it can run alongside the classifier one. It reads its config from
`intents.ovos-m2v-prototype-pipeline`.

Its pipeline IDs are `ovos-m2v-prototype-pipeline-high`, `-medium` and `-low`. When its
section has no `model` and no `models`, it uses the model of the classifier plugin. Put each
classifier tier before the prototype tier of the same name. The prototype store has only the
labels registered at runtime. Thus a prototype tier that runs first can take an utterance
that the classifier matches correctly. A skill can have exact template lines that the model
does not know. To match those lines, put `ovos-padacioso-pipeline-plugin-high` before the
classifier tiers. See
[pipeline order](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/ovos_pipeline.md).

---

## Configuration

```json
{
  "intents": {
    "ovos-m2v-pipeline": {
      "model": "OpenVoiceOS/ovos-m2v-intents-multilingual",
      "mode": "classifier",
      "conf_high": 0.7,
      "conf_medium": 0.5,
      "conf_low": 0.15,
      "ignore_intents": []
    }
  }
}
```

The `model` value in this example is the default. Set `model` only to load a different model.

| Key | Default | Description |
|-----|---------|-------------|
| `model` | `OpenVoiceOS/ovos-m2v-intents-multilingual` (`DEFAULT_MULTILINGUAL`, used when no `models` entry matches the language) | Local path or Hugging Face repo of the Model2Vec model. When it is set, the plugin loads this model and ignores `models`. |
| `models` | *(unset)* | `{locale_or_lang: repo_id}` map. It is matched against the `lang` of the install: first the full locale (`"pt-BR"`), then the primary subtag (`"pt"`), case-insensitive. A value can also be `{"model": repo_id, "subfolder": folder}`. The plugin loads one model. |
| `subfolder` | `int8` for the two OpenVoiceOS model repos without a `revision`, else unset | Folder of the model repo or local directory to load. `""` loads the root. |
| `revision` | unset | Git revision of the model repo. |
| `mode` | `classifier` | `classifier` (trained head, softmax) or `prototype` (runtime prototypes, cosine). |
| `conf_high` | `0.7` classifier, `0.85` prototype | Threshold for `match_high`. |
| `conf_medium` | `0.5` classifier, `0.7` prototype | Threshold for `match_medium`. |
| `conf_low` | `0.15` classifier, `0.56` prototype | Threshold for `match_low`. In classifier mode, it applies only when `low_tier` is `classifier`. |
| `low_tier` | `prototype` | Classifier mode: the engine behind `ovos-m2v-pipeline-low`. `prototype` uses the templates of the loaded skills. `classifier` uses the trained head. |
| `low_prototype` | `{}` | Keys for the `-low` prototype stage, for example `conf_low` (default `0.56`). This stage always uses the model of the plugin. |
| `ignore_intents` | `[]` | Intent labels to never match. |
| `label_map` | `{}` | Changes a model label into another `skill_id:intent` label. |
| `valid_labels` | from the model `labels.json` | Classifier mode: model labels that can match. |
| `renormalize` | `false` | Classifier mode: renormalize probabilities over the surviving (registered) labels. |
| `timeout` | `1` | Seconds to wait for each Adapt or Padatious manifest response. |
| `preload_model` | `false` | Load the model at startup, not at first use. |
| `model_load_budget` | `0.5` | Seconds that a match waits for the model load before it gives no result. |

The prototype thresholds are set for the default model. Another model needs its own values.

Prototype mode has these additional keys. They control how prototype embeddings are
selected per label and cached on disk:

| Key | Default | Description |
|-----|---------|-------------|
| `prototype_k` | unset | Cap on stored prototype embeddings per label and language. The `top_k_mean` and `softmax_weighted` strategies ignore it. With or without this key, the plugin uses at most 2000 examples for each label and language. |
| `prototype_strategy` | `max_over_all` | How the examples of a label become stored prototypes and a score. See [the strategy list](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/ovos_pipeline.md#prototype-strategies). |
| `prototype_top_k` | `3` | Number of best scores that the `top_k_mean` strategy averages. |
| `prototype_tau` | `0.1` | Softmax temperature of the `softmax_weighted` strategy. |
| `prototype_cache` | `true` | Cache the encoded prototypes of each intent on disk, instead of re-encoding on every boot. |
| `prototype_cache_dir` | `{XDG_DATA_HOME}/mycroft/m2v_prototypes/` | Where the cache files live, in one folder per skill. |
| `prebuilt_prototypes` | unset | Directory or Hugging Face repo with prototypes made by `ovos-m2v-prototypes export`. |

All keys are also in the
[configuration reference of the plugin](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/configuration.md).

> The classifier is **pretrained**. It does not learn new skills at runtime. The
> registered-intent filter only decides which of its labels are eligible. A prototype
> stage (prototype mode and the default `-low` tier) builds its store at runtime, from the
> example utterances of the template intents that skills register.

---

## Models

These two Hugging Face repositories hold trained intent classifiers for the plugin:

* [OpenVoiceOS/ovos-m2v-intents-multilingual](https://huggingface.co/OpenVoiceOS/ovos-m2v-intents-multilingual):
  the default for every language. It supports many languages. A skill registers a template
  intent only if it has the `.intent` file for a language of the install (`lang` or
  `secondary_langs`). Localized dialogs alone are not sufficient. The repository also has
  one smaller folder for each of several languages, for devices with little memory. To load
  one, use a `models` entry that has a `subfolder`.
* [OpenVoiceOS/ovos-m2v-intents-en](https://huggingface.co/OpenVoiceOS/ovos-m2v-intents-en):
  English only, smaller. Select it with `models`.

Without a `revision`, the plugin loads the `int8` copy of both. Set `subfolder` to `""` to
load the full-precision root. The model cards give the sizes and the accuracy. See also
[the models page of the plugin](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/models.md).

Both models are trained on the
[OpenVoiceOS/ovos-intents](https://huggingface.co/datasets/OpenVoiceOS/ovos-intents) dataset.
Its training rows are the expanded `.intent` templates of the skills. Slot values come from
the `.entity` files of each skill and, for typed slots, from the OVOS parsers. An untyped slot
without values stays as `{slot}`. A template that needs a typed slot has no rows in a language
that the parser of that type does not support.

---

## Training your own model

!!! note "A classifier has a fixed label set"
    A classifier can only return the labels that it learned. When a skill renames or merges
    an intent, the next corpus build reads the change. Train the model again before you rely
    on the labels of that skill.

The `ovos-m2v-pipeline` source repository has a `train/` toolchain (it is not part of the
installed pip package). The corpus of the two models above comes from its
`build_from_skills.py` script, which reads only the skill repositories. The steps below use
`build_dataset.py`. It takes its training rows from the other sources in `sources.yaml` and
from the golden utterance files of the skills:

```
train/
├── sources.yaml        # every source: a git branch or a dataset revision
├── build_dataset.py    # resolve, normalise, dedup, split, write the manifest
├── train.py            # fit a classifier on the built corpus
├── distill.py          # distill a Sentence Transformer into a Model2Vec base
└── predict.py           # inference smoke test
```

Clone [ovos-m2v-pipeline](https://github.com/OpenVoiceOS/ovos-m2v-pipeline) and make local
clones of the source repositories. In the plugin clone, install the plugin and the build
packages:

```bash
pip install -e . pandas pyarrow pyyaml huggingface_hub scikit-learn "model2vec[train]"
```

`distill.py` also needs `model2vec[distill]`.

1. **Build the dataset**: `python train/build_dataset.py --workspace <repos> --out train/dataset`
   reads each git source in `sources.yaml` at its branch head. `<repos>` is the folder with
   your local clones. Put each clone at the relative path that `sources.yaml` gives for it,
   for example `<repos>/ovos/skills/ovos-skill-alerts`. The script removes duplicate rows,
   and writes
   `train.parquet`/`test.parquet` (plus JSONL copies), `labels.json` and `manifest.json`.
   Labels are `<skill_id>:<intent_name>`, as the pipeline registers them at runtime. The
   manifest records each commit that the build used. A branch that does not exist stops the
   build. The Hugging Face sources keep a fixed dataset revision.
2. **Train**: `python train/train.py --dataset train/dataset --base-model <model>`
   fits a classifier on the built corpus.
3. **Optional distillation**: `distill.py` turns a Sentence Transformer that
   has no Model2Vec distillate into a usable base model.
4. **Smoke test**: `predict.py` runs one prediction and prints the five best labels. It
   has no command-line options. Change the model path in the file before you run it.

Point the plugin's `model` config key at your own Hugging Face repo or a local
path to the saved pipeline directory once you are happy with it. For the dataset schema, the
label scheme and the script options, see
[training](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/training.md) and
[label scheme](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/labels.md)
in the plugin repository.

A separate, exploratory notebook trio covers the same ground interactively:
benchmarking, monolingual, and multilingual classifier training. It is in
[`m2v/`](https://github.com/TigreGotico/ml-notebooks/tree/dev/m2v) under `TigreGotico/ml-notebooks`.
It is not the canonical `train/` toolchain above. Use it for experimentation, not
for production of the published `OpenVoiceOS/ovos-m2v-intents-*` models.

---

## Gotcha: ordering against the deterministic engines

Model2Vec generalizes well. This also means it can claim an utterance a more
precise parser would have nailed. The usual setup is to place
`ovos-m2v-pipeline-high` after the high tiers of Padatious/Adapt (or interleaved by
confidence) so exact matches win first and Model2Vec catches the paraphrases the
others miss. Tune `conf_high`/`conf_medium`/`conf_low` to control how aggressive it
is. With the default `low_tier`, set the threshold of the `-low` stage in
`low_prototype.conf_low`.

Do not copy Padatious's confidence thresholds over verbatim. The two engines score
completely differently, and the two Model2Vec modes also score differently from each
other. `classifier` mode's scores are softmax probabilities out of a trained head.
`prototype` mode's scores are raw cosine similarities against stored example embeddings.
Retune `conf_high`, `conf_medium`, and `conf_low` for whichever mode you run.

---

## Text embeddings plugin

The package also has the text embeddings plugin `ovos-m2v-embeddings-plugin` (entry point
group `opm.embeddings.text`). It gives one vector for each text. Its keys are `model`
(default `minishlab/potion-multilingual-128M`) and `normalize` (default `true`). See
[text embeddings](https://github.com/OpenVoiceOS/ovos-m2v-pipeline/blob/dev/docs/embeddings.md).

---
**Read next:** [Padacioso](padacioso.md)
**Related:** [Padatious Pipeline](padatious-pipeline.md) · [Adapt Pipeline](adapt-pipeline.md) · [KNN Pipeline](knn-pipeline.md) · [Transformers Overview](transformer-plugins.md)
