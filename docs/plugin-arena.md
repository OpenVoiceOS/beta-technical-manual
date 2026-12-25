# Plugin Arena

<!-- agent-hint
covers: the OVOS Plugin Arena: leagues, registry, adding a fighter, prediction rows, ratings, validation
source: OpenVoiceOS/ovos-plugin-arena:registry/schemas.py, OpenVoiceOS/ovos-plugin-arena:arena/models.py, OpenVoiceOS/ovos-plugin-arena:arena/metrics.py, OpenVoiceOS/ovos-plugin-arena:arena/assembler.py, OpenVoiceOS/ovos-plugin-arena:arena/ww_listing.py, OpenVoiceOS/ovos-plugin-arena:runner/autorun.py, OpenVoiceOS/ovos-plugin-arena:runner/intent_bench.py, OpenVoiceOS/ovos-plugin-arena:docs/rating.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: choosing-plugins.md
-->

!!! abstract "In a nutshell"
    OVOS lets you swap in different plugins for jobs like understanding speech or recognizing commands. Which one is best? The Plugin Arena answers that by comparing them two ways: objective scores measured against test data, and a "which sounds better?" vote where people blindly pick between two plugins' results, scored a bit like chess rankings. The site is purely a scoreboard for comparing plugins. It never runs them: people run the benchmarks offline and publish the results. See the [Glossary](glossary.md) for unfamiliar terms.

The arena runs live at [openvoiceos.github.io/ovos-plugin-arena](https://openvoiceos.github.io/ovos-plugin-arena), with source and battle definitions at [OpenVoiceOS/ovos-plugin-arena](https://github.com/OpenVoiceOS/ovos-plugin-arena). The `stt`, `tts`, `vad` and `wake_word` leagues each have blind A/B battles and an ELO ladder. The four intent leagues share one battle pool and one ladder. Benchmarks seed these ladders. Human votes refine the ratings. The `ww_stream` league has no blind battles, and its benchmark board is its only ranking.

!!! warning "Placeholder data"
    The arena is in development. Its tasks, datasets and fighter configurations are not final.
    Every leaderboard, rating and vote on the site and in the prediction datasets is placeholder
    data. At launch, the results are regenerated and the votes are reset. Do not choose a plugin
    from these numbers. See the warning in the
    [arena README](https://github.com/OpenVoiceOS/ovos-plugin-arena#readme).

**What this is:** a way to answer *"which OVOS plugin should I use?"* It compares plugins on two signals:

1. **Benchmarks**: accuracy/F1 for intent, WER for STT, detection metrics and false wake-ups per hour for wake word,
   a naturalness score (UTMOS) for TTS, and error rate for VAD. These are computed offline against labeled datasets.
   The predictions behind them are published openly as HuggingFace datasets.
2. **Human preference**: chess-style ELO ratings from blind A/B "battles" where people pick the
   better of two plugin outputs. The initial ELO is seeded from the benchmarks. Human votes refine
   it.

The arena is the *rating and voting* venue, **not** an execution venue. No CI workflow of the arena runs predictions. A person runs the benchmark scripts or the fleet runner offline, on a machine that has the plugins installed.

---

## GitHub-Native, Zero Servers

The arena is a **repository**, not a service. There is no backend, no database, and no account system:

- **Data artifacts** are JSON files committed by scheduled GitHub Actions (`assemble.yml` daily, `tally.yml` hourly).
- **The UI** is a static Astro site published to **GitHub Pages**.
- **Votes** are **GitHub issues**.
- **Plugin predictions** are produced *outside* the arena as offline batch jobs and published as HuggingFace datasets.

You can fork the repo and run your own arena without a server. The fork needs GitHub Actions and GitHub Pages enabled, your own prediction datasets, and edits to the JSON registry. See [Run your own arena](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/operations.md#run-your-own-arena).

---

## Design Principles

| Principle | Description |
|-----------|-------------|
| **GitHub-native** | Artifacts are committed JSON, the UI is GitHub Pages, votes are GitHub issues. No backend, no database. |
| **Decentralized predictions** | Plugins run outside the arena as offline jobs anywhere. No CI workflow of the arena runs predictions. |
| **HuggingFace as artifact layer** | Every prediction run is published as a queryable HF dataset, independent of the arena. |
| **Everything declarative** | Every competitor and dataset is a JSON file under `registry/`. Editing JSON is enough to add a fighter for a plugin that the runners can load. |
| **Replayable ratings** | Battle ids are content hashes. The ELO seed is a deterministic function of the published predictions. Human votes replay in **issue-number order**. Standings are reproducible from public data alone. |
| **All predictions kept** | Bad predictions are kept, not deleted. Failure cases guide plugin improvements. |

---

## Leagues (Modalities)

Each league has its own benchmark boards. The leagues are `stt`, `tts`, `vad`, `wake_word`, `ww_stream` and four intent leagues. The [leagues page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/leagues.md) lists each league with its task and primary metric. The four intent leagues share their test sets and one ELO ladder. `ww_stream` gets no blind battles and no auto-battles: every row of it holds the same prediction, and its recordings hold no wake word. Its benchmark board is the ranking to read.

For the plugins themselves, see [STT](stt-plugins.md), [TTS](tts-plugins.md), [VAD](vad-plugins.md), [wake word](wake-word-plugins.md) and [intent pipelines](pipelines-overview.md).

- The four intent leagues (`intent_zero_shot`, `intent_online`, `intent_offline`, `intent_keyword`) share one `intent` battle pool, because a blind vote cannot see how each engine was prepared. `intent` and `intent_template` are dataset namespaces, not leagues: no competitor is filed under them.
- `ww_stream` is the false wake-up league. Its fighters are the `wake_word` fighters that can stream. They listen to hours of audio with no wake word. The board ranks only the fighters of featured phrases (see the next item), on `fa_per_hour`, lower is better.
- The site lists a wake word board only when its test set holds 50 or more positive clips, at least two trained models rank on it, and its phrase is featured. A trained model is a fighter that is not zero-shot, few-shot or keyword-match. A phrase is featured when such a board ranks a trained model other than WakeHuBERT (`ovos-ww-plugin-wakeforge`). The [wake word page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/leagues/wake_word.md#which-boards-the-site-lists) gives the rules.

A "competitor" is a **shippable config**, not only a plugin. A single-stage pipeline benchmarks one engine. A multi-stage pipeline is an ensemble fighter in its own right. The same plugin under a different config is a *different competitor*. `competitor_id` is the stable key for predictions, battles, ELO and leaderboards.

---

## Declarative Registry

- **Competitors**: `registry/competitors/<modality>/<id>.json`. For intent, `config` is a valid `mycroft.conf` fragment (an `intents` section with an ordered `pipeline` of `<plugin>-<tier>` stages).
- **Datasets**: `registry/datasets/<modality>/<id>.json`. One corpus per entry: HF source id + revision, `reference_fields` (the datashape contract), license, `lang` (or `lang: multi` + `langs`), and a `role` (`eval`, `train` or `unrestricted`). Keyword and template training corpora are distinct datasets with distinct datashapes.

## Getting Your Plugin Ranked

A competitor is *a configuration you could ship*. The same plugin under a different config
counts as a different fighter. A merged registry entry makes the fighter eligible. It appears on
a board when prediction rows for it are published.

The fleet runner (`python -m runner.autorun`) runs `stt`, `tts`, `vad` and `wake_word` fighters.
It does not run the intent leagues or `ww_stream`. For those, a person runs
`benchmarks/intent_*.py` or `benchmarks/ww_stream.py` and uploads the rows.

The plugin must be published to PyPI first. The arena itself never installs plugins (see
[GitHub-Native, Zero Servers](#github-native-zero-servers) above). Whoever runs the offline
prediction job that produces the competitor's HuggingFace dataset needs to `pip install` the
plugin by name, which only works once it is on PyPI. See [TTS Plugins: Package and
publish](tts-plugin-development.md#package-and-publish) for the steps to get there. The
[STT](stt-plugin-development.md), [wake word](wake-word-plugin-development.md) and
[pipeline](pipeline-plugin-authoring.md) guides cover those plugin types. The arena has no
transformer league.

1. Add a JSON file at `registry/competitors/<modality>/<competitor-id>.json`, where `<modality>`
   is a league that has a competitor directory. `ww_stream` has none: it reuses the `wake_word`
   fighters whose file sets `"capabilities": ["clip", "stream"]`. The default is `["clip"]`, which
   keeps a fighter off the false wake-up boards. See the
   [leagues page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/leagues.md).

    The registry check requires `competitor_id` and `modality`, and for an intent fighter also
    `config.intents.pipeline` and `training_regime`. For a non-intent fighter, also give `config`
    (a valid `mycroft.conf` fragment) and `plugin`, the OPM entry-point name. The check does not
    require these two, but the runners read the plugin module and its version from them.

    Intent fighters describe an ordered `config.intents.pipeline` of `<plugin>-<tier>` stages. A
    single stage benchmarks one engine, and several stages make an ensemble. `plugin` is derived
    automatically when the pipeline uses a single engine.

    Intent fighters also need `training_regime` (`zero_shot`, `online` or `offline`). It must
    match the heaviest stage of the pipeline, and it decides the league. A fighter built only from
    keyword engines goes in `intent_keyword`. An `offline` fighter also needs `label_set`: the ids
    of the datasets whose labels its model can emit.

    An intent engine that the arena does not know also needs an entry in `ENGINE_REGISTRY`
    (`runner/intent_pipeline.py`) and in `ENGINE_TRAITS` (`registry/schemas.py`), in the same pull
    request. The registry check accepts a fighter with an unknown engine, but a full benchmark
    run leaves it out without a log line. A run that names it with `--competitors` stops with
    the error `Unknown/ineligible competitors`.

2. Validate from the repository root with
   `python -m arena.cli validate-registry --registry registry`. It checks every registry file
   against the schema and checks the references between files. CI runs the same command. The
   [local testing page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/local-testing.md#1-environment)
   gives the environment setup.
3. Open a pull request. After the merge and the upload of prediction rows, the daily `assemble`
   run puts the fighter on a board. A fighter with a rank on an ELO ladder gets an embeddable rank
   badge for its README.

Optional metadata — `display_name`, `species`, `types`, `size`, `description`, `model`, `links` —
populates the fighter's card in the browser. The full field reference, including the `size`
footprint classes, lives in
[add-a-fighter](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/add-a-fighter.md).

---

## Prediction Contract (HuggingFace)

Predictions live in HF dataset repos, one per league and test set, named `OpenVoiceOS/ovos-<league>-bench-<dataset_id>`. An underscore in the league name becomes a hyphen. Intent rows go to one of three repos:

- `ovos-intent-template-bench-<dataset_id>` for template-only fighters.
- `ovos-intent-keyword-bench-<dataset_id>` for keyword-only fighters.
- `ovos-intent-bench-<dataset_id>` for fighters that mix both.

Each fighter has one JSON Lines file per language, `predictions/<lang>/<competitor_id>.jsonl`, with one row per sample. The [predictions page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/predictions.md) gives every row field.

Core `PredictionRow` fields (`arena/models.py`):

| Field | Notes |
|--------|-------|
| `competitor_id` | Stable competitor key |
| `sample_id` | Stable ID within the source dataset |
| `dataset_id` | Source corpus identifier |
| `dataset_revision` | Commit of the source corpus that the run read |
| `lang` | BCP-47 |
| `modality` | League (inferred from fields when absent) |
| `plugin_id`, `plugin_version` | Plugin name + exact installed version |
| `prediction` | Modality-specific payload |
| `runner_version` | Reproducibility anchor |
| `created_at` | Timestamp |

Modality-specific fields (kept inline or in `extras`):

- **Intent**: `utterance`, `reference_intent`, `exact_match`, `confidence`, `bucket`, `reference_slots`, `predicted_slots`, `model_revision`.
- **STT**: `reference_text`, `wer`.
- **TTS**: `input_text`, `audio_url` (the synthesized clip).
- **Wake word, false wake-up and VAD**: `label`, `audio_url`.
- **Shared diagnostics**: `latency_ms`.

---

## ELO Ratings

- The ladder ranks on `bt_rating`, a Bradley-Terry fit over all auto-battles and human votes. Its bootstrap 95% confidence interval resamples the human votes. The sequential ELO below is a second column for display.
- A ladder with fewer than 10 counted human votes is marked provisional.
- A pair of fighters whose confidence intervals on the primary metric overlap gets no auto-battles on that dataset. The auto-battle weight of one pair is capped at 5 human votes.
- Standard ELO formula (`arena/elo.py`): `K_FACTOR = 32` for a fighter with fewer than 30 battles, then `K_FACTOR_VETERAN = 16` (`VETERAN_THRESHOLD = 30`).
- The ELO seed is derived deterministically from the published benchmark predictions. Human votes (GitHub issues) replay in issue-number order on top of it.
- Automatic benchmark-seeded votes are down-weighted relative to human votes: `AUTO_K_DIVISOR = 4.0`, so auto votes carry a quarter of the K-weight of a human vote. `k_factor(battles, auto=True)` divides K by 4. The Bradley-Terry path uses the matching `BT_AUTO_WEIGHT = 1/4`.
- Standings are fully recomputable from public data alone. The leaderboard JSON committed by `tally.yml` is a cache, not the source of truth.
- A vote counts only from a GitHub account that is at least 7 days old. Only your first vote on a battle counts. At most 50 of your votes per battle group count in one UTC day. See the [fraud rules](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/rating.md#fraud-rules).

The [rating page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/rating.md) gives every rule and parameter.

---

## Benchmarks

The [benchmarks page](https://github.com/OpenVoiceOS/ovos-plugin-arena/blob/dev/docs/benchmarks.md) lists the benchmark notebooks and scripts for each league, and tells how to run them.

---

## Registry Validation, Scoring, and Provenance

- **Registry validation**: `python -m arena.cli validate-registry --registry registry` validates every competitor and dataset JSON file under `registry/` against the schema. CI runs it in the `validate_registry` job. This catches a malformed registry entry before it can silently break assembly.
- **WER normalization**: STT scoring passes both sides through `normalize_transcript` (`arena/metrics.py`) before tokenizing. It applies NFKC normalization, casefolding, punctuation stripping and whitespace collapsing. It also spells each ASCII digit as an English number word, so `25` becomes `two five`. The scores ignore casing and punctuation. They do not ignore all numeral differences: `25` does not match `twenty five`, and a digit does not match a number word of another language. Both `row_wer` and `row_wer_components` (the latter used for WER bootstrap CIs) are **recompute-first**: they prefer recomputing from raw `reference_text`/`prediction` so scores stay comparable across runners that may have normalized differently before persisting, and fall back to the stored `wer` only when the raw text is unavailable.
- **Version-blend guard**: if a competitor's rows span more than one `plugin_version`, the board build scores them together. It logs a warning and marks the entry `version_blended`.
- **Reproducible predictions provenance**: `assemble` pins every HuggingFace predictions source to an immutable commit SHA (the dataset registry entry's `predictions_revision` when set, else `--revision`). It records the resolved mapping on each benchmark board (`predictions_revisions`) and in the top-level index. This lets a third party re-fetch the exact predictions that produced any published score.

---
**Read next:** [Choosing Plugins](choosing-plugins.md) · [Microphone Plugins](mic-plugins.md)
**Related:** [Maturity Scale](maturity.md) · [STT Plugins](stt-plugins.md) · [TTS Plugins](tts-plugins.md) · [Wake-word Verifier](ww-verifier.md)
