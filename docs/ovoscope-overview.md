# Testing Skills with `ovoscope`

<!-- agent-hint
covers: ovoscope overview, first End2EndTest, pipeline constants, harness index, MiniCroft training timeouts, CI.
source: OpenVoiceOS/ovoscope:ovoscope/__init__.py, OpenVoiceOS/ovoscope:pyproject.toml, OpenVoiceOS/ovoscope:ovoscope/wakeword_probe.py, OpenVoiceOS/gh-automations:.github/workflows/ovoscope.yml, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-utils:ovos_utils/fakebus.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: testing-your-skill.md
-->

!!! abstract "In a nutshell"
    `ovoscope` is the official tool for testing OpenVoiceOS skills and core parts. It runs a small,
    fast, pretend version of the whole assistant in one process. This lets you confirm a request is
    understood and answered correctly without real hardware. "End-to-end" just means it checks the
    whole journey, from what the user said to what the assistant did.
    The **full, always-current reference lives in the [ovoscope repo's `docs/`](https://github.com/OpenVoiceOS/ovoscope/tree/dev/docs)**. See the [Glossary](glossary.md).

!!! info "Guide here, reference in the repo"
    The detailed per-harness reference is kept **in the tool's
    own [`docs/`](https://github.com/OpenVoiceOS/ovoscope/tree/dev/docs)** rather than copied here
    (which would drift out of sync). The sections below give the concept and a working first test, then
    link to the authoritative reference for each harness.

**ovoscope** provides a lightweight, in-process environment for running **End-to-End (E2E) tests**
without a full system installation. Most `ovos-skill-*` repositories in the OpenVoiceOS organization
run their `ovoscope` E2E tests on each pull request that changes more than documentation, through the shared
[`ovoscope.yml`](gh-automations-skill-test-workflows.md#ovoscopeyml) workflow.

---

## Why E2E testing?

Traditional unit tests miss integration issues (for example, a skill that loads fine but fails to match a
Padacioso intent). `ovoscope` solves this by running a **MiniCroft** instance, a real in-process
`SkillManager`:

- **Real intent matching**: uses the actual [Adapt](intents-adapt.md),
  [Padatious](padatious-pipeline.md) and [Padacioso](padacioso.md) engines.
- **Bus-level verification**: asserts that the correct messages, such as `speak`, are emitted.
  `End2EndTest` ignores GUI messages such as `gui.page.show` by default. To assert them, set
  `ignore_gui=False` or use `GUICaptureSession`.
- **No hardware**: uses a `FakeBus` and mocked audio/hardware layers.
- **CI ready**: designed to run in GitHub Actions on every pull request.

!!! note "Padatious boots by default"
    `ovoscope` depends on `ovos-core[plugins]`, which includes `ovos-padatious`. `MiniCroft` boots
    `LEAN_DEFAULT_PIPELINE` by default: Stop, Converse, Adapt, Padatious, Padacioso and Fallback.
    Padatious trains its intents at boot, so set the test timeouts for that
    (see [`MiniCroft` training timeouts](#minicroft-training-timeouts)). For the inputs of the shared
    CI workflow, see [Skill Test Workflows](gh-automations-skill-test-workflows.md#ovoscopeyml).

---

## Your first test

Install `ovoscope` and the skill under test:

```bash
pip install -U --pre ovoscope ovos-skill-hello-world
```

!!! warning "Alpha channel only"
    This page describes the `ovoscope` prerelease, so the install needs `--pre`. The stable
    `ovoscope` release does not have some items on this page, such as `extra_pipelines`,
    `ovoscope generate` and `WakeWordProbe`.

`End2EndTest` is declarative: give it the skill(s) to load, the utterance to send, and the messages
you expect back. The simplest assertion is `assert_spoke()`. It runs the interaction and checks the
skill spoke a given line, without spelling out the full message sequence:

```python
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import End2EndTest

SKILL_ID = "ovos-skill-hello-world.openvoiceos"

def test_hello_world():
    session = Session("test-1")
    session.pipeline = ["ovos-padacioso-pipeline-plugin"]
    utterance = Message(
        "recognizer_loop:utterance",
        {"utterances": ["hello world"], "lang": "en-US"},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )
    test = End2EndTest(
        skill_ids=[SKILL_ID],
        source_message=utterance,
        expected_messages=[],          # we are not checking the full sequence
        test_message_number=False,     # so don't assert on the message count
    )
    test.assert_spoke("Hello world")   # runs execute() internally, then scans for speak
```

`assert_spoke(text, lang="en-US", timeout=30)` runs `execute()` and then raises `AssertionError` if
no `speak` message with that exact utterance (and `lang`) was emitted. Because it still runs the full
`execute()`, leave `expected_messages` empty **and** set `test_message_number=False`. Otherwise
`execute()` first asserts the received-message count equals the (empty) expected list. It then fails before
the speak is ever checked.

For full sequence assertions — message types, ordering, routing, and session state — populate
`expected_messages` and call `test.execute()` directly (see the
[usage guide](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/usage-guide.md)).

`ovoscope` also ships ready-made [pipeline](pipelines-overview.md)-stage lists, so you do not have
to hand-write `session.pipeline = [...]` for common cases: `ADAPT_PIPELINE`, `PADACIOSO_PIPELINE`,
`FALLBACK_PIPELINE`, `PERSONA_PIPELINE`, and `DEFAULT_TEST_PIPELINE` (a deterministic mix that
deliberately excludes persona/Ollama/OCP/m2v plugins). Import them from `ovoscope`.

`MiniCroft` loads only the pipeline plugins that its boot pipeline names. A stage from a different
plugin (persona, Common Query, m2v) is skipped if you set only `session.pipeline`. Name the stage at
boot, and set it on the session too:

```python
from ovoscope import get_minicroft, PERSONA_PIPELINE

minicroft = get_minicroft([SKILL_ID], extra_pipelines=PERSONA_PIPELINE)
# pass minicroft=minicroft to End2EndTest, then call minicroft.stop() after the test
```

See the [pipeline constants](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/usage-guide.md#pipeline-constants)
for the list.

### Testing skills still in development, and non-utterance triggers

Pass `extra_skills={skill_id: SkillClass}` to `MiniCroft` to load a skill class directly, with no
PyPI entry point required. This is useful for testing a skill before it is packaged.

To drive a non-utterance handler — a GUI event, a timer firing, an API call — call
`MiniCroft.inject_message()` instead of sending an utterance through the pipeline.

---

## What `MiniCroft` and `End2EndTest` do not do

`MiniCroft` and `End2EndTest` test at the `recognizer_loop:utterance` level, in one process. They
do not:

- open a real WebSocket bus
- load PHAL plugins or the audio service
- render the GUI
- perform real TTS

For PHAL plugins, audio services, listener services and TTS intelligibility, use the harness for
that subsystem (see the next section).

---

## The harnesses (full reference in the repo)

`ovoscope` ships a harness per subsystem. Each is documented in the tool's
[`docs/`](https://github.com/OpenVoiceOS/ovoscope/tree/dev/docs):

| Harness / topic | What it tests | Reference |
|---|---|---|
| `MiniCroft` | The in-process core that loads your skills | [minicroft.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/minicroft.md) |
| `End2EndTest` | Declarative single/multi-turn interactions | [end2end-test.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/end2end-test.md) · [usage-guide.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/usage-guide.md) |
| `CaptureSession` | Recording bus messages for assertion/replay | [capture-session.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/capture-session.md) |
| Pipeline testing | Intent-pipeline matching | [pipeline.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/pipeline.md) |
| Single pipeline plugin | `E2EPipelineHarness`, one pipeline plugin against raw bus messages | [e2e-pipeline-harness.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/e2e-pipeline-harness.md) |
| Intent cases | Tests generated from `.intent.test` files | [intent-cases.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/intent-cases.md) |
| Golden utterances | A golden corpus scored against several intent engines | [multi-engine-golden.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/multi-engine-golden.md) |
| m2v routing | End-to-end suites on the m2v prototype pipeline | [m2v-routing.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/m2v-routing.md) |
| Media provider testing | `opm.media.provider` search plugins, which replace OCP search skills | [media-provider-testing.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-provider-testing.md) |
| Media player testing | The `ovos-media` player and its backends | [media-testing.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-testing.md) |
| Media backend conformance | The events that a media backend plugin reports | [media-backend-conformance.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-backend-conformance.md) · [media-fakes.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/media-fakes.md) |
| Legacy OCP skill testing | Existing `@ocp_search` skills | [ocp.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/ocp.md) |
| TTS intelligibility | Synthesis, then transcription, scored by word and character error rate | [`ovoscope/tts_intelligibility.py`](https://github.com/OpenVoiceOS/ovoscope/blob/dev/ovoscope/tts_intelligibility.py) |
| Audio service testing | TTS / sound playback lifecycle | [audio-testing.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/audio-testing.md) |
| Listener testing | The speech/listener service | [listener.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/listener.md) · [voice-loop.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/voice-loop.md) |
| `WakeWordProbe` | Streams a single audio clip through a real `HotWordEngine` with listener-style silence priming, for per-clip wake-word accuracy checks | [`ovoscope/wakeword_probe.py`](https://github.com/OpenVoiceOS/ovoscope/blob/dev/ovoscope/wakeword_probe.py) |
| PHAL testing | Hardware-abstraction plugins | [phal.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/phal.md) |
| GUI testing | `gui.page.show` and GUI state | [gui-testing.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/gui-testing.md) |
| Pydantic integration | Typed message assertions | [pydantic-integration.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/pydantic-integration.md) |
| Bus coverage | Which message types your test exercised | [bus-coverage.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/bus-coverage.md) |
| CLI | The `ovoscope` command-line runner | [cli.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/cli.md) |
| `ovoscope generate` | Writes golden rows, or intent-case files, from the `locale/<lang>/*.intent` and `*.entity` files of a skill, so a skill with no golden file can still be tested with `ovoscope golden` | [cli.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/cli.md#ovoscope-generate-golden-rows-drafted-from-a-skills-templates) |
| `ovoscope-setup` | Companion command that installs the ovoscope skill for AI coding assistants (`--claude`, `--gemini`) | [repo docs](https://github.com/OpenVoiceOS/ovoscope/tree/dev/docs) |

Some harnesses need an extra, for example `pip install -U --pre "ovoscope[audio]"`:

- `audio`: the audio service and playback service harnesses
- `media`: the `ovos-media` player harness and backend conformance
- `listener`: the listener harnesses that use `ovos-dinkum-listener`
- `bench`: `WakeWordProbe`
- `tts`: TTS intelligibility
- `pydantic`: typed messages
- `engines`: Nebulento and m2v in the golden utterance runner

The low-level `FakeBus` that `ovoscope` builds on lives in
[`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) (`ovos_utils.fakebus`).

---

## `MiniCroft` training timeouts

`get_minicroft()` waits until each intent trainer reports its containers compiled and
`mycroft.skills.trained` is quiet. If no `mycroft.skills.trained` message arrives within
`OVOSCOPE_TRAINED_TIMEOUT` seconds (default **180s**) after the trainer goes idle, it raises
`RuntimeError`. While a trainer is busy, the deadline moves forward. `OVOSCOPE_TRAINED_MAX`
(default **600s**) limits this extension. Override either default with its environment variable.

Set `pytest-timeout` to at least 900 seconds on a test suite that uses `get_minicroft`. The worst
case of the trained wait is `OVOSCOPE_TRAINED_MAX` plus `OVOSCOPE_TRAINED_TIMEOUT`
(600 s + 180 s = 780 s). For a shorter limit, lower both variables and set `pytest-timeout` above
their sum, with a margin. A limit below the sum can stop setup during the wait, and the failure
looks like a boot failure. This also applies to the global `timeout` in `pytest.ini` or
`pyproject.toml`.

The shared CI workflow passes `--timeout` with the value of its `test_timeout` input (default
600 s). For a suite with slow training, set that input to 900 or more.

The `max_wait` argument of `get_minicroft` (default 60 s) covers only the wait for `READY`, not the
training. For the full detail, see
[minicroft.md](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/minicroft.md#pytest-timeout-convention).

---

## Running in CI

Add the shared `ovoscope` workflow to your skill repo so the tests run on each pull request that changes
more than documentation — see
[CI Integration](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/ci-integration.md) and the
manual's [gh-automations](gh-automations-overview.md) page for the OVOS CI conventions.

---

*Source code & full reference: [OpenVoiceOS/ovoscope](https://github.com/OpenVoiceOS/ovoscope). See its [`docs/`](https://github.com/OpenVoiceOS/ovoscope/tree/dev/docs).*

*Related repositories: [ovos-core](https://github.com/OpenVoiceOS/ovos-core) · [ovos-skill-hello-world](https://github.com/OpenVoiceOS/ovos-skill-hello-world) · [gh-automations](https://github.com/OpenVoiceOS/gh-automations) · [padacioso](https://github.com/OpenVoiceOS/padacioso).*

---
**Read next:** [Skill Development Overview](skills-overview.md)
**Related:** [Test Your Skill](testing-your-skill.md) · [Debugging Intent Matching](debugging-intent-matching.md) · [ovos-test-harness](spec-test-harness.md) · [Fallback Skill](fallbacks.md) · [Common Query Framework](common-query.md) · [Developer FAQ](skill-dev-faq.md)
