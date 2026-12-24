# Common Query Framework
<!-- agent-hint
covers: The common_query decorator, answer confidence, the selection callback, the question gate and answer re-ranking.
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-common-query-pipeline-plugin:ovos_commonqa/opm.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/architecture:common-query.md
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: cq-pipeline.md
-->

!!! abstract "In a nutshell"
    When you ask a general-knowledge question like "how old is John Cleese?", several skills might each think they can answer. The Common Query Framework asks all of them at once. Each skill returns an answer with a confidence score, and the framework speaks only the single best one. This mirrors how the [OCP](ocp-skills.md) framework picks who plays your music. See the [Glossary](glossary.md) for related terms.

??? info "📐 Formal specification"
    The Common Query Framework is specified by **[OVOS-COMMON-QUERY-1 — Common Query Pipeline Plugin](https://github.com/OpenVoiceOS/architecture/blob/dev/common-query.md)** (a formal [architecture spec](architecture-specs.md)).

    The shipped [pipeline plugin](cq-pipeline.md) and the specification use different topics. The shipped plugin sends `ovos.common_query.ping` when it starts. Each loaded common-query skill answers with `ovos.common_query.pong`. A skill that loads later sends a `pong` when it registers its handler. For each question, the plugin broadcasts `question:query` with `data.phrase`. Each skill answers on `question:query.response`, with `answer` and `conf` when it has an answer. The plugin drops each answer below `min_self_confidence` (default **`0.5`**) and selects one of the others. The pipeline then dispatches `question:action.<skill_id>`, and the winning skill speaks its own answer. If no answer is left, `match` returns `None` and the utterance goes to [fallback](fallbacks.md).

    The specification sends a `ping` for each contest, requests the answers on `ovos.common_query.request`, and speaks the winner from the plugin, through the reserved `intent_name` **`common_query`**.

    **The winner may be re-ranked, not just highest-confidence.** If a re-ranker plugin (`ovos-flashrank-reranker-plugin` by default) is installed and `ignore_skill_scores` is `true` (the default), the pipeline does not use the self-reported confidence to pick the winner. It asks the re-ranker to pick the best answer for the phrase, among the answers at or above `0.5`. If `ignore_skill_scores` is `false`, the highest confidence wins, and the re-ranker chooses only between answers with equal confidence. In both cases, confidence decides which answers are eligible. The plugin also drops each answer with a re-ranker score below `min_reranker_score` (default `0.2`). If no answer is left, `match` returns `None` and the utterance goes to [fallback](fallbacks.md). Without a re-ranker installed, the highest-confidence answer wins (ties are broken arbitrarily).

The Common Query Framework handles general information questions, such as "what is X" or "when did Y". Many skills may implement handlers for the same kind of question. The Common Query Framework queries all of them and selects a single best answer to speak. This works like the [OCP](ocp-skills.md) framework, which handles the common case of "playing" music or other media.

The `ovos-common-query-pipeline-plugin` pipeline stage sends an utterance to the skills only if the utterance passes a question gate:

- It has at least three words, separated by spaces.
- It contains a phrase from the plugin file `QuestionWord.voc` for the language, such as `what`, `how`, `who` or `tell me about`.
- It contains no phrase from the plugin files `Play.voc`, `Weather.voc`, `Alerts.voc` or `MiscBlacklist.voc`.

If the plugin has no `QuestionWord.voc` for the language or a close variant of it, no utterance passes the gate. See the [plugin locale files](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin/tree/dev/ovos_commonqa/locale).

**What / why (beginners):** If your skill can answer free-form questions ("how old is X", "what is Y"), you do not register a `.intent` file for every phrasing. Instead, mark one method with the `@common_query` decorator. The Common Query pipeline detects question-shaped utterances and asks every common-query skill in parallel. Only the winner gets to speak. You return an answer plus a confidence score, and the framework handles the arbitration.

!!! warning "Not in the default pipeline"
    The default `intents.pipeline` does not contain `ovos-common-query-pipeline-plugin`. Until you add it, the [intent pipeline](pipelines-overview.md) sends no question to a `@common_query` handler. The plugin is part of the `ovos-core[plugins]` extra. Add its ID before `ovos-fallback-pipeline-plugin-medium`. See [Common Query Pipeline: Quick start](cq-pipeline.md#quick-start).

## The `@common_query` decorator

A common-query handler is a regular method on an `OVOSSkill` decorated with `@common_query`. It receives the question phrase and the language, and returns a `(answer, confidence)` tuple — or `None` if it cannot answer. A skill can have only one `@common_query` method. If there are more, the skill uses only one of them. See [Decorators](decorators.md#common_query) and the [Skill Classes reference](skill-classes-reference.md#commonquery-common_query-on-ovosskill).

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import common_query


class MyQuestionSkill(OVOSSkill):

    @common_query()
    def handle_query(self, phrase: str, lang: str):
        # return None if you can't answer
        # otherwise return (answer_string, confidence)  where 0.0 <= confidence <= 1.0
        return "the answer", 0.8
```

The handler contract:

- **Input:** `phrase` (the question string) and `lang` (a BCP-47 code).
- **Output:** a `(answer: str, confidence: float)` tuple, or `None`.
- **Confidence** is a float between `0.0` and `1.0`. The pipeline ignores answers with confidence below `0.5`. `OVOSSkill` itself does not send an answer below `0.5`. Thus a lower `min_self_confidence` in the pipeline configuration has no effect on `@common_query` skills. The highest-confidence answer across all skills is the one spoken to the user when no re-ranker plugin is installed. With a re-ranker and the default `ignore_skill_scores`, the re-ranker's pick wins. Answers with a re-ranker score below `min_reranker_score` (default `0.2`) are dropped. If no answer is left, the utterance goes to fallback (see the note above).
- **Time limit:** the pipeline ignores an answer that arrives after its deadline. `OVOSSkill` reports that it is searching before it calls your handler. In the stable plugin, each such report sets the deadline to `extension_time` seconds after the report. `extension_time` is `3` in the shipped `mycroft.conf`, and `1` if the key is not set. Set a shorter timeout on each network call in the handler. See [Common Query Pipeline: Configuration](cq-pipeline.md#configuration).

!!! warning "Alpha channel only"
    In `ovos-common-query-pipeline-plugin` 1.1.16a1 and later, a report never moves the deadline earlier, and the pipeline waits at most `max_response_wait` seconds. `max_response_wait` is `6` in the shipped `mycroft.conf`, and `4` if the key is not set. To install it, run `pip install -U --pre ovos-common-query-pipeline-plugin`.

!!! warning "Alpha channel only"
    `ovos-workshop` 8.0.4a3 and later do not have the classic `CommonQuerySkill` / `UniversalCommonQuerySkill` base classes or the `CQS_match_query_phrase()` / `CQSMatchLevel` API. `ovos-workshop` 8.0.0 has them. Use the `@common_query` decorator on a plain `OVOSSkill`, which works on both. See [CommonQuerySkill removal](migration-workshop-7.md#commonqueryskill-removal).

## An Example

This example builds a simple skill that tells the age of various Monty Python members.

The skill needs three [resource files](resource-files.md):

```text
# locale/en-us/age.voc
how old
age

# locale/en-us/age_alive.dialog
{person} is {age} years old

# locale/en-us/age_dead.dialog
{person} died at the age of {age}
```

If `age.voc` is missing, `voc_match` returns `False` and the skill never answers.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import common_query

# Dict mapping python members to their age and whether they're alive or dead
PYTHONS = {
    'eric idle': (77, 'alive'),
    'michael palin': (77, 'alive'),
    'john cleese': (80, 'alive'),
    'graham chapman': (48, 'dead'),
    'terry gilliam': (79, 'alive'),
    'terry jones': (77, 'dead')
}


def python_in_utt(utterance):
    """Find a monty python member in the utterance, or return None."""
    for key in PYTHONS:
        if key in utterance.lower():
            return key
    return None


class PythonAgeSkill(OVOSSkill):
    """A Skill for checking the age of the python crew."""

    def format_answer(self, python):
        """Create the answer string for the specified "python" person."""
        age, status = PYTHONS[python]
        key = 'age_alive' if status == 'alive' else 'age_dead'
        return self.dialog_renderer.render(key, {'person': python, 'age': age})

    @common_query()
    def match_age_query(self, phrase, lang):
        # Check if this is an age query and a python is mentioned
        age_query = self.voc_match(phrase, 'age')
        python = python_in_utt(phrase)

        if age_query and python:
            confidence = 1.0 if 'monty python' in phrase.lower() else 0.7
            return self.format_answer(python), confidence
        # can't answer -> return None
        return None
```

`match_age_query()` checks whether this is an age-related question that also names a Monty Python member. If both are true, it returns the rendered answer plus a confidence. Otherwise it returns `None`, to signal it cannot answer.

This provides answers to queries such as

> "how old is Graham Chapman"
>
> "what is Eric Idle's age"

Several toolkits can parse the question itself, including [Adapt](intents-adapt.md) (package `ovos-adapt-parser`), [little questions](https://pypi.org/project/little-questions/) and [Padacioso](padacioso.md). In most cases, `self.voc_match` against a `.voc` file is enough.

## Match Confidence

Confidence is a single float in `[0.0, 1.0]`. Use a higher value when you are more certain you have the exact answer the user wants. Use a lower value when your skill is a general fallback for a category of questions. In the example above, an explicit "monty python" mention raises the confidence to `1.0`. Without a re-ranker, this makes the skill very likely to be chosen. With a re-ranker and the default `ignore_skill_scores`, a confidence of `0.5` or more only makes the answer eligible.

Only answers with confidence `>= 0.5` are considered. The pipeline collects all qualifying answers. Without a re-ranker plugin, it selects the single highest-confidence one. With a re-ranker and the default `ignore_skill_scores`, the re-ranker's pick wins (see the note above).

## Selection Callback

In some cases the skill should do extra work only when its answer was the one selected and spoken, for example preparing for follow-up questions or showing an image. Pass a callback to the decorator. The skill calls it immediately after it requests speech for your answer. It does not wait for the audio to end.

The callback signature is `(phrase, answer, lang)` for a plain function, or `(self, phrase, answer, lang)` for an instance method. The framework inspects the signature and passes `self` only when the first parameter is named `self`.

```python
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import common_query


def on_selected(self, phrase, answer, lang):
    self.log.info(f"I was selected to answer: {phrase}")
    self.gui.show_text(answer)


class PythonAgeSkill(OVOSSkill):

    @common_query(callback=on_selected)
    def match_age_query(self, phrase, lang):
        ...
        return answer, confidence
```

> The framework speaks the selected answer automatically. Do **not** call `self.speak()` inside the common-query handler. The callback is only for side effects, such as visuals, follow-up state, or logging.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) (decorator), [OpenVoiceOS/ovos-common-query-pipeline-plugin](https://github.com/OpenVoiceOS/ovos-common-query-pipeline-plugin) (pipeline), [OpenVoiceOS/ovos-flashrank-reranker-plugin](https://github.com/OpenVoiceOS/ovos-flashrank-reranker-plugin) (re-ranker).*

---
**Read next:** [OCP Skills](ocp-skills.md)
**Related:** [Fallback Skill](fallbacks.md) · [Common Query Pipeline](cq-pipeline.md) · [Skill Classes](skill-classes.md) · [Persona Pipeline](persona-pipeline.md)
