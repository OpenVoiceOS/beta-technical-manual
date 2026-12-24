# ovos-test-harness
<!-- agent-hint
covers: the OVOS architecture conformance harness, its stack model, suites, coverage and cross-repo pre-flight
source: OpenVoiceOS/ovos-test-harness:README.md, OpenVoiceOS/ovos-test-harness:requirements.txt, OpenVoiceOS/ovos-test-harness:conftest.py, OpenVoiceOS/ovos-test-harness:docs/coverage.md, OpenVoiceOS/ovos-test-harness:test/meta/clause_ledger.tsv, OpenVoiceOS/ovos-test-harness:test/meta/architecture.sha, OpenVoiceOS/ovos-test-harness:.github/workflows/integration.yml, OpenVoiceOS/ovos-test-harness:.github/workflows/channel_compat.yml, OpenVoiceOS/ovos-test-harness:.github/workflows/skills_fleet.yml
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: spec-tooling.md
-->

!!! note "Maturity: Beta ⬤⬤⬤◯◯"
    In real use but still settling. Watch releases for the occasional breaking change. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    [**ovos-test-harness**](https://github.com/OpenVoiceOS/ovos-test-harness) is the
    executable counterpart of the [Formal Specifications](architecture-specs.md). It
    installs a combination of OVOS repos, runs them, and asserts the behavior that
    spec clauses require. It does not test every normative clause. Use it to
    pre-flight a cross-repo change before merge, not just to check one repo in
    isolation.

??? info "Formal specification"
    This suite tests conformance to the **[OpenVoiceOS/architecture](https://github.com/OpenVoiceOS/architecture)** specs. See the [spec index](architecture-specs.md).

---

[**ovos-test-harness**](https://github.com/OpenVoiceOS/ovos-test-harness) is the
**executable counterpart** of the specs. Most conformance tests assert a behavior
that a spec mandates, against running OVOS components. A few check compatibility
with a legacy interface or an implementation detail that no spec requires.
A clause that has a test gets a verdict: **pass**, **`xfail`** (a documented
gap), skip, or **fail**. A clause with no test gets no verdict. The
[clause ledger](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/test/meta/clause_ledger.tsv)
records the status of each clause: `tested`, `gap`, `not-observable`,
`not-a-clause` or `todo`.

## Why a separate repo

One spec clause can depend on a *combination* of branches in several repos:
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core),
[`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop),
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client), the pipeline
plugins, fixture skills. You cannot prove that from inside any one repo. The CI
of that repo installs only its own package plus whatever pip resolves. pip is
free to downgrade a sibling out of the combination that you want to validate.

## The model

The harness is **not a package**. There is no `pip install .`.
Its [`requirements.txt`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/requirements.txt) is the
**stack under test**. Most lines install a repo from its `dev` branch (`@dev`). A
few lines are floor pins (`>=`) on a published alpha. CI installs this list
as one set, so the resolver cannot downgrade a component out of the
combination. The
[`integration` workflow](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/.github/workflows/integration.yml)
also installs `ovos-media` (`>=2.0.1a1`) and `ovos-messagebus`, which are not in
`requirements.txt`. A `@dev` line follows a moving branch, so two runs can install
different commits. Each run uploads its `pip freeze` output as the `stack-freeze`
artifact. The `test/backcompat/` matrix installs the stack at two vintages
at once, for example an old skill with a new core. Its cells and pruning rules
are in [`docs/matrix-design.md`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/docs/matrix-design.md).

The suites differ in how they drive the code and how they name topics:

- Most orchestrator suites drive and capture the bus through [`ovoscope`](https://github.com/OpenVoiceOS/ovoscope) (see [Testing Skills](ovoscope-overview.md)).
- Some suites, for example the transformer, GUI and scheduler suites, call a component directly or use an in-process `FakeBus`.
- Some suites take topic names from the `SpecMessage` enum of [`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools) (see [the library page](spec-tools-lib.md)). Other suites write the topic strings of the spec in the test.

## Run the suite locally

The `integration` workflow uses Python 3.11. Padatious needs `swig` and
`libfann` to build. Use a virtual environment. Some floor pins, such as the
`ovoscope` pin, need prereleases.

```bash
git clone https://github.com/OpenVoiceOS/ovos-test-harness
cd ovos-test-harness
sudo apt-get install -y swig libfann-dev
pip install -U --pre -r requirements.txt
pip install -U --pre pytest-timeout "ovos-media>=2.0.1a1"
pytest test/ -v --tb=short --ignore=test/skills_fleet --timeout=180
```

Some test cells need more setup, for example a real message bus. They skip
without it. The `integration` workflow shows the setup for the message bus cells.
The `backcompat_matrix` workflow shows the setup for the mixed-version cells.

## Other suites

- **Release channels.** The `channel_compat` workflow installs the versions that the stable, testing and alpha constraints files pin. It then runs the suite against them, without the back-compat and fleet tests. The directory `test/channel_gaps/` lists the known failures of each channel. The workflow runs on each pull request, on each push to `dev` and once a week. See [Release Channels](release-channels.md).
- **Skill fleet routing.** `test/skills_fleet/` loads many skills into one MiniCroft. It checks that golden utterances reach the skill that owns them. It leaves out the utterances that need a person and the quarantined ones, and it marks the known routing failures as `xfail`. The `skills_fleet` workflow runs once a week and on manual start.

## Coverage

The harness tests a pinned revision of the architecture specs. The file
`test/meta/architecture.sha` holds that revision. The architecture `dev` branch
can hold draft specs that are not in the pinned revision. The spec-to-suite
traceability matrix, with the specs that have no suite, is in the repo's
[`docs/coverage.md`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/docs/coverage.md).
Documented conformance gaps are recorded as `xfail` entries and catalogued in
[`docs/known-gaps.md`](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/docs/known-gaps.md).

## Pre-flighting a cross-repo change

To test an unmerged combination,
maintainers pin the candidate branches in `requirements.txt` and open a harness
PR. CI then installs that stack and runs the conformance suite against it. When a
branch merges, set its ref back to `@dev`. One structural limit: two
branches of the *same* repo cannot both be installed, so pick one ref per repo.

A green run shows that the stack passes each conformance test, except the tests
that the run marks `xfail` or skips. It does not show conformance to a clause
that has no test, or to a part of a clause that its tests do not assert.

---
**Read next:** [Specification Tooling](spec-tooling.md) · [ovos-spec-tools](spec-tools-lib.md)
**Related:** [Formal Specifications](architecture-specs.md) · [Testing Skills](ovoscope-overview.md) · [MessageBus Service](bus-service.md) · [Bus namespace migration](bus-namespace-migration.md) · [Contributing](contributing.md)
