# Test Your Skill

<!-- agent-hint
covers: the first ovoscope end-to-end test of a skill, fixtures, the ovoscope CLI and CI
source: OpenVoiceOS/ovoscope:ovoscope/__init__.py, OpenVoiceOS/ovoscope:ovoscope/pytest_plugin.py, OpenVoiceOS/ovoscope:ovoscope/cli.py, OpenVoiceOS/ovoscope:ovoscope/diff.py, OpenVoiceOS/ovoscope:pyproject.toml, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-skill-naptime:test/end2end/test_wakeup_context_gate.py, OpenVoiceOS/gh-automations:.github/workflows/ovoscope.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ovoscope-overview.md
-->

!!! abstract "In a nutshell"
    This tutorial continues [Your First Skill](first-skill.md), and picks up right after it: the
    `ovos-skill-my-first` skill you just wrote. Here you'll add an automated test for it. It
    sends the skill the utterance "hello" and checks it replies correctly, without needing a
    microphone, speakers, or a running assistant. By the end you'll have a test you can run
    locally and in CI on every change. Did you land here without doing that tutorial first? See
    [Testing Skills with ovoscope](ovoscope-overview.md) for the broader `ovoscope` reference,
    not tied to this one example skill.

## Why test a skill end-to-end?

A skill can *look* correct: the code imports cleanly, the files are in the right place. It can
still fail the moment a real user talks to it. The intent phrasing might not actually match, the
dialog file might have a typo, or the entry point might not point at the right class.

An **end-to-end (E2E) test** catches these by running a small, in-process copy of OVOS, sending it a
real utterance, and checking what comes back out. This is the same journey a spoken command takes,
minus the microphone. [`ovoscope`](https://github.com/OpenVoiceOS/ovoscope) is the tool the OVOS project itself uses for this. Every skill
accepted into the ecosystem is expected to ship at least one.

## Step 1: Install ovoscope

Activate the same environment you installed the skill into in [Your First Skill](first-skill.md),
the venv or container you ran `pip install -e .` in. `ovoscope` needs to be importable
alongside the skill and OVOS itself, not just present somewhere on the machine.

`ovoscope` is a test dependency. The skill from [Your First Skill](first-skill.md) does not need it
to run, only to be tested.

!!! warning "Alpha channel only"
    This page describes the `ovoscope` prerelease, so the install needs `--pre`. Two packages that it
    needs, `ovos-core` 3.x and `ovos-spec-tools`, have no stable release. The stable `ovoscope`
    release is older. It does not have the `golden`, `generate` and `known-misroutes` subcommands of
    Step 5.

    ```bash
    pip install -U --pre ovoscope
    ```

    `ovoscope` requires `ovos-core[plugins]>=3.0.1a1`. If the environment holds an older
    `ovos-core`, this command upgrades it. To keep the assistant unchanged, make a separate virtual
    environment for the tests. Install your skill and `ovoscope` there.

For a real skill repository, list it under a `[project.optional-dependencies]` "test" extra in
`pyproject.toml` instead of installing it loose, so `pip install -U --pre -e .[test]` pulls in
everything a contributor needs:

```toml
[project.optional-dependencies]
test = ["ovoscope>=1.17.0a1"]
```

`padacioso` is a dependency of `ovos-workshop`, which `ovos-core` depends on, so no separate
package is needed to test against it.

## Step 2: Write the first `End2EndTest`

!!! note "The Padacioso pipeline plugin needs no extra install"
    This test drives `session.pipeline = ["ovos-padacioso-pipeline-plugin"]`. Unlike Adapt or
    Padatious, that plugin comes with `padacioso`, a dependency of `ovos-workshop`, and is always present once `ovos-core` is
    installed — there is nothing extra to `pip install`.

    If the test runs but reports no spoken output at all, the pipeline plugin is not the likely
    cause; look at the intent file or the skill's dispatch handler instead.

Create `test/test_hello.py` next to your skill's `pyproject.toml`:

```python
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import End2EndTest

SKILL_ID = "my-first.youruser"


def test_hello_matches_and_speaks():
    session = Session("test-1")
    session.pipeline = ["ovos-padacioso-pipeline-plugin"]
    utterance = Message(
        "recognizer_loop:utterance",
        {"utterances": ["hello"], "lang": "en-US"},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )
    test = End2EndTest(
        skill_ids=[SKILL_ID],
        source_message=utterance,
        expected_messages=[],
        test_message_number=False,
    )
    # hello.dialog has three possible lines and OVOS picks one at random,
    # so assert the skill spoke one of the real candidates, not one fixed string.
    messages = test.execute()
    spoken = [m.data.get("utterance") for m in messages if m.msg_type == "ovos.utterance.speak"]
    assert spoken, "expected the skill to speak, got nothing"
    assert spoken[0] in {
        "Hello! Nice to meet you.",
        "Hi there!",
        "Hey — how can I help?",
    }
```

!!! warning "Use your own skill id"
    `SKILL_ID` must be the entry-point key in your `pyproject.toml`. If you replaced `youruser` or
    the skill name in [Your First Skill](first-skill.md), change it here, in Step 4 and in Step 5.
    `ovoscope` raises no error for an id that no installed package provides. It loads no skill. This
    test then fails with "expected the skill to speak". The silence test of Step 4 passes, although
    it tests nothing.

!!! note "Why `ovos-padacioso-pipeline-plugin`, not Adapt?"
    `Hello.intent` is a template intent file (one example phrase per line), the format shared
    by Padacioso, Padatious, and m2v. That's a different matcher from Adapt's keyword grammar.
    `session.pipeline` tells OVOS which intent engines to try, and in which order. It has to
    include the engine that actually understands your intent file, or the utterance is never
    matched. See [Pipelines Overview](pipelines-overview.md) for how the stages fit together.

`skill_ids` restricts which skill(s) `ovoscope` loads for the test, so you're only ever testing
your own skill, not every skill installed on the machine.

!!! tip "Skip the boilerplate with the `minicroft` fixture"
    Once `ovoscope` is installed, it auto-registers a class-scoped `minicroft` pytest fixture
    through the `pytest11` entry point. Put your tests in a class carrying a
    `skill_ids = ["your-skill.your-name"]` class attribute; each `test_*(self, minicroft)`
    method then receives a ready `MiniCroft` loaded with exactly those skills, started once
    per class, with no `setUp`/`tearDown` boilerplate. The fixture reads `skill_ids` from the
    test class, so a bare module-level `test_*(minicroft)` function silently gets a MiniCroft
    with **zero** skills loaded.
    Pass the fixture to the test object:
    `End2EndTest(minicroft=minicroft, skill_ids=self.skill_ids, ...)`. Without `minicroft=`,
    `execute()` boots and stops a second `MiniCroft` of its own.
    The example above builds everything by hand so you can see what is actually happening; once
    you understand it, the fixture is the leaner way to write most tests.

## Step 3: Run it

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest test/test_hello.py -v
```

`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` avoids autoloading unrelated pytest plugins that some OVOS
dependencies register. It fits the hand-built examples here, but it also disables
`ovoscope`'s own `pytest11` plugin: with it set, the `minicroft` fixture from the tip above
is not found unless you re-enable the plugin explicitly with `-p ovoscope.pytest_plugin`.
A real run looks like this (trimmed of the framework's own deprecation-warning noise):

```text
test/test_hello.py::test_hello_matches_and_speaks PASSED                [100%]

================== 1 passed, 563 warnings in 70.16s (0:01:10) ==================
```

!!! tip "First run is slow, and that's normal"
    `ovoscope` boots an in-process `SkillManager` and waits for the intent engines to train before
    it sends your utterance. It loads the pipeline plugins of its default set: stop, converse,
    Adapt, Padatious, Padacioso and fallback. It blacklists every other installed pipeline plugin.
    `session.pipeline` in your test does not change what is loaded. To load a different set, pass
    `default_pipeline=` to `get_minicroft()` and give that instance to
    `End2EndTest(minicroft=...)`. Then call `stop()` on the instance yourself. On a shared box where
    several people run tests at once (a classroom, a CI runner), the runs compete for CPU —
    stagger them, or budget a couple of minutes per person.

!!! warning "Intent matched, handler dispatched, but nothing spoken?"
    If the capture times out waiting for `ovos.utterance.handled` even though the log shows
    `ovos.intent.matched` and your `<skill_id>:<IntentName>` dispatch message, the tutorial code
    is usually not the culprit — a crowded Python environment is. A venv with many co-installed
    skills and plugins can carry version skew or broken entry points that stall handler
    execution without a traceback. Scan the startup log for `Failed to load plugin entry point`
    errors, check `pip list | grep ovos` for mismatched `ovos-core`/`ovos-workshop` versions,
    and re-run the test in a fresh venv containing only your skill and its `[test]` extras
    before debugging the skill itself.

## Step 4: Test the failure path

A test that only ever sends utterances your skill *should* match doesn't tell you much. Add a
second test that sends something unrelated and checks the skill stays silent. This is what
catches an intent file matching too eagerly:

```python
# test/test_hello_nomatch.py
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import End2EndTest

SKILL_ID = "my-first.youruser"


def test_unrelated_utterance_is_not_handled():
    """An utterance the intent files never taught the skill must NOT trigger it."""
    session = Session("test-2")
    session.pipeline = ["ovos-padacioso-pipeline-plugin"]
    utterance = Message(
        "recognizer_loop:utterance",
        {"utterances": ["what is the capital of france"], "lang": "en-US"},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )
    test = End2EndTest(
        skill_ids=[SKILL_ID],
        source_message=utterance,
        expected_messages=[],
        test_message_number=False,
    )
    messages = test.execute()
    spoken = [m.data.get("utterance") for m in messages if m.msg_type == "ovos.utterance.speak"]
    assert not spoken, f"skill should stay silent for an unrelated utterance, got: {spoken}"
```

```text
test/test_hello_nomatch.py::test_unrelated_utterance_is_not_handled PASSED [100%]

================== 1 passed, 303 warnings in 72.87s (0:01:12) ==================
```

!!! warning "Testing an *error* dialog"
    If your skill calls `self.speak_dialog("some_error")` on a caught exception (a missing API
    key, a network failure, and so on), test that path the same way. Drive the skill into the
    failing condition and assert it spoke the error dialog's text instead of crashing silently or
    leaking a raw traceback to the user. `ovos-skill-my-first` has no such path. It can't fail, so
    there is nothing further to add here for this particular skill.

## Step 5: Fixtures and the `ovoscope` CLI

`ovoscope` also ships a standalone CLI (`ovoscope --help`). Several subcommands work with fixtures:
recorded bus-message sequences you can replay without writing a pytest file.

| Subcommand | What it does |
|---|---|
| `ovoscope record` | Capture a fixture: send one utterance to a MiniCroft instance and save the resulting messages to a JSON file. |
| `ovoscope run FIXTURE` | Replay a saved fixture and exit 1 if the replay does not match it. |
| `ovoscope diff A B` | Compare two fixture files. |
| `ovoscope validate FILE...` | Schema-validate one or more fixture files. |
| `ovoscope coverage WORKSPACE` | Scan a folder of repositories and report which of the OVOS skill and plugin packages it recognizes have end-to-end tests in `test/end2end/` or `tests/end2end/`. |
| `ovoscope bus-coverage` | Run fixtures and report which bus message types were exercised. |
| `ovoscope golden` | Run golden-utterance rows through a real intent service and exit 1 on any miss. |
| `ovoscope generate` | Draft golden-utterance rows from the `.intent` and `.entity` files of a skill. |
| `ovoscope known-misroutes` | Write the list of requests that m2v routes wrong in an end-to-end suite. |

See the [CLI reference](https://github.com/OpenVoiceOS/ovoscope/blob/dev/docs/cli.md) for the flags
of each subcommand.

A fixture is just the saved output of an `End2EndTest`. `End2EndTest.from_message()` runs the
utterance through a real `MiniCroft`, captures the messages that come back until
`ovos.utterance.handled`, and hands you a test object whose `.save(path)` writes that captured
sequence to JSON. By default the capture drops four GUI topics, `ovos.skills.settings_changed` and
`mycroft.skills.trained`. This is what `ovoscope record` does internally.

Create the fixture folder first, because `save()` and `ovoscope record --output` do not create it:

```bash
mkdir -p test/fixtures
```

```python
# test/record_hello_fixture.py — one-off script, not a pytest file
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import End2EndTest

session = Session("test-1")
session.pipeline = ["ovos-padacioso-pipeline-plugin"]
utterance = Message(
    "recognizer_loop:utterance",
    {"utterances": ["hello"], "lang": "en-US"},
    {"session": session.serialize(), "source": "A", "destination": "B"},
)
test = End2EndTest.from_message(
    utterance,
    ["my-first.youruser"],
    timeout=30,
    default_pipeline=["ovos-padacioso-pipeline-plugin"],
)
test.save("test/fixtures/hello.json")
print("saved OK")
```

Running it produces a fixture with the full 11-message sequence for this interaction:
`recognizer_loop:utterance`, `my-first.youruser.activate`, `ovos.intent.matched`,
`ovos.intent.handler.start`, the matched intent event (`my-first.youruser:Hello`),
`mycroft.skill.handler.start`, `ovos.utterance.speak`, `recognizer_loop:audio_output_start`,
`mycroft.skill.handler.complete`, `ovos.intent.handler.complete`, and `ovos.utterance.handled`.

```text
$ python3 test/record_hello_fixture.py
saved OK
```

Validate its shape, then replay it:

```bash
ovoscope validate test/fixtures/hello.json
```

```text
[validate] OK  test/fixtures/hello.json
```

```bash
ovoscope run test/fixtures/hello.json -v
```

!!! warning "A recorded fixture can be non-deterministic: watch for timestamps"
    A replay of the fixture above with `ovoscope run` reports a mismatch, although nothing is
    broken. `run` compares the data and the context of every message. The session's
    `active_handlers` records a Unix timestamp (*when the skill activated*) at capture time, and
    that timestamp is different every time you re-run it:
    ```text
    [run] FAIL: ❌ message context mismatch for key 'session' - expected
    '...activated_at': 1784823640.9039652...' | got '...activated_at': 1784823715.739504...'
    ```
    The data of `ovos.utterance.speak` can also change. It holds the line of `hello.dialog` that
    OVOS picked at record time.

    To replay without the data and context comparison, add these lines before `test.save(...)`:
    ```python
    test.test_msg_data = False
    test.test_msg_context = False
    ```
    `ovoscope run` reads both switches from the fixture. It still compares the message count, types,
    order and routing. `ovoscope diff` skips the context by default but compares the data. It
    reports a different dialog line as a difference.

    To check selected fields, give `End2EndTest` the same message sequence in `expected_messages`.
    Put in each message only the data and context keys that you want to check. `End2EndTest`
    compares the messages by position and checks only the keys that each expected message holds.

!!! tip "`ovoscope record` from the command line"
    The `ovoscope record` subcommand does the same capture directly from the shell:
    `ovoscope record --skill-id my-first.youruser --utterance "hello" --output test/fixtures/hello.json`,
    without writing any Python. Both routes produce the same fixture format. Use whichever fits
    your workflow. The Python API is handy when you want to tweak the `Session` (language,
    pipeline list) before recording.

## Multi-turn tests with a named session: the test owns the session, not the server

A test's `Session` almost always carries its own id, not the reserved `"default"` id.
Under OVOS-SESSION-2 §2.2/§2.5, the orchestrator holds no state for a named session
between utterances. The registry only ever stores the `"default"` session, so a named
`session_id` never enters it, and there is nothing server-side to fetch back.

The test must act as the client would: build one `Session` object, put its current
snapshot in every message's `context["session"]`, and update that same object itself
between turns from whatever the skill's own reply reported. Do not expect any server-side
store to remember or merge a named session's state for you.

`End2EndTest` does this for you. Give `source_message` a list of utterance messages. Put the
`session` in the context of the first message, and leave `"session"` out of the context of each
later one. Before `ovoscope` sends a later message, it copies the session of the last captured
message into it.

The code below shows the same steps by hand. `bus`, `make_utterance_message` and `wait_for_reply`
stand for your own helpers.

```python
from ovos_bus_client.session import Session, SessionManager

session = Session("test-1")

# turn 1
bus.emit(make_utterance_message("book a table", session=session))
reply = wait_for_reply()  # your test's own capture/wait helper

# read what the skill actually changed off the reply's own session carrier,
# or off SessionManager.get(reply) for the message the skill handled
session = Session.deserialize(reply.context["session"])

# turn 2: reuse the session object you just updated
bus.emit(make_utterance_message("yes", session=session))
```

[ovos-skill-naptime's context-gate test](https://github.com/OpenVoiceOS/ovos-skill-naptime/blob/dev/test/end2end/test_wakeup_context_gate.py)
follows this pattern. It takes the session from the `ovos.utterance.handled` message of the first
turn and sends it with the second utterance.

## An observer on the skill's own FakeBus only hears one spelling

!!! note "Subscribe to the canonical intent topic"
    A `FakeBus` models **one** bus connection, the same as a single real
    `MessageBusClient`. It carries the intent-topic bridge (the `.intent`-suffix
    compatibility described in [Bus Namespace Migration](bus-namespace-migration.md#intent-dispatch-topics-the-intent-suffix-is-gone)),
    so within one connection only one spelling of a dispatch topic is
    delivered, never both. If your test attaches an observer to the same
    `FakeBus` the skill under test uses, that observer is not a second
    connection. It shares the guard with the skill's own subscriptions, so it
    must subscribe to the canonical topic,
    `ovos_spec_tools.intent_topics.canonical_intent_topic(...)`, rather than
    assume it will see the legacy `.intent`-suffixed form as well. A separate
    real bus connection would hear both spellings; a shared `FakeBus` does not.

## Step 6: Wire it into CI

Add a workflow that runs the test suite on every pull request:

```yaml
name: Skill End-to-End Tests (ovoscope)

on:
  pull_request:
    branches: [dev, master, main]
  workflow_dispatch:

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install skill + test deps
        run: pip install -U --pre -e .[test]
      - name: Run ovoscope end-to-end tests
        run: |
          export PYTEST_DISABLE_PLUGIN_AUTOLOAD=1
          pytest test/ -v
```

!!! tip "A shared workflow already exists"
    Rather than maintaining this yaml by hand in every skill repo, official OVOS skills call a
    shared, reusable ovoscope workflow instead.
    ```yaml
    permissions:
      contents: read
      pull-requests: write

    jobs:
      ovoscope:
        uses: OpenVoiceOS/gh-automations/.github/workflows/ovoscope.yml@dev
        secrets: inherit
        with:
          python_version: '3.11'
          install_extras: 'test'
          test_path: 'test'
    ```
    See [`ovoscope.yml`](gh-automations-skill-test-workflows.md#ovoscopeyml) for what each input
    configures, and [GH-Automations Workflows](gh-automations-workflows.md) for the full set of
    shared CI building blocks.

---
**Read next:** [Testing Skills with `ovoscope`](ovoscope-overview.md)
**Related:** [Skill Structure](skill-structure.md) · [Developer FAQ](skill-dev-faq.md) · [Fallback Skill](fallbacks.md) · [Skill Development Overview](skills-overview.md)
