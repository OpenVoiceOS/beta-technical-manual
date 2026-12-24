# Specification Tooling
<!-- agent-hint
covers: the specification tools ovos-spec-tools and ovos-test-harness, and the bus namespace bridge
source: OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/__init__.py, OpenVoiceOS/ovos-spec-tools:ovos_spec_tools/messages.py, OpenVoiceOS/ovos-test-harness:requirements.txt, OpenVoiceOS/ovos-test-harness:test/meta/clause_ledger.tsv, OpenVoiceOS/ovos-test-harness:.github/workflows/integration.yml, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: spec-tools-lib.md
-->

!!! note "Maturity: Beta ⬤⬤⬤◯◯"
    In real use but still settling. Watch releases for the occasional breaking change. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    The [Formal Specifications](architecture-specs.md) say *what* must happen.
    Two pieces of tooling turn that from prose into something you can build on
    and check:

    - [**ovos-spec-tools**](spec-tools-lib.md): a ready-made, conformant
      implementation of the low-level primitives (template expansion, locale
      loading, sessions, the keyword-intent builder, the topic vocabulary).
    - [**ovos-test-harness**](spec-test-harness.md): an executable test suite
      that checks a running stack against the specs. It does not test every
      normative clause.

    A related, separate mechanism lets the ecosystem adopt the `ovos.*`
    topic names without a flag day: see
    [Bus namespace migration](bus-namespace-migration.md).

??? info "Formal specification"
    These tools serve the **[OpenVoiceOS/architecture](https://github.com/OpenVoiceOS/architecture)** specs. See the [spec index](architecture-specs.md).

---

## ovos-spec-tools: the reference implementation

[ovos-spec-tools](spec-tools-lib.md) is the single conformant implementation of
the low-level primitives the specs describe: the sentence-template expander,
locale resource loader, dialog/prompt renderer, language matching, the message
envelope, `Session`/`SessionManager`, context gating, `IntentBuilder`, the
`SpecMessage` topic vocabulary, and the `ovos-spec-lint` linter for
[locale resource files](resource-files.md). Depend
on it instead of reimplementing these pieces. See
[ovos-spec-tools](spec-tools-lib.md) for the full primitive table and usage.
The source is in the
[OpenVoiceOS/ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools)
repository.

## ovos-test-harness: the conformance suite

[ovos-test-harness](spec-test-harness.md) is the executable counterpart of the
specs. Its `requirements.txt` lists one combination of OVOS repos (`ovos-core`,
`ovos-workshop`,
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client), pipeline
plugins, fixture skills). Most lines follow the `dev` branch of a repo, so two
runs can install different code. The harness runs the conformance suite against
that real, running stack. Most orchestrator suites drive the bus with
[ovoscope](ovoscope-overview.md). Some suites, for example the scheduler, GUI and
transformer suites, drive a component on an in-process `FakeBus`.

Each test ends as a pass, a documented gap (`xfail`), a skip, or a fail. Not
every normative clause has a test. The
[clause ledger](https://github.com/OpenVoiceOS/ovos-test-harness/blob/dev/test/meta/clause_ledger.tsv)
gives the status of each clause.

Maintainers also use the harness to pre-flight an unmerged cross-repo change
before merge. See [ovos-test-harness](spec-test-harness.md) for the coverage
model and how to pre-flight a change. The source is in the
[OpenVoiceOS/ovos-test-harness](https://github.com/OpenVoiceOS/ovos-test-harness)
repository.

## Adopting the spec namespace: without a flag day

The specs rename many bus topics into the `ovos.*` namespace (see the
[legacy to spec table](bus-events.md#legacy-spec-migration)). Migrating an
ecosystem of independently-released repos to different topic names all at once is
impossible, so `ovos-bus-client` bridges legacy and spec names automatically and
incrementally. `ovos-spec-tools` owns the **vocabulary** of that mapping
(`SpecMessage` / `MIGRATION_MAP`). The runtime bridge itself lives in
`ovos-bus-client`. See [Bus namespace migration](bus-namespace-migration.md)
for the full mechanism, the on/off switches, and the pending removal of the
bridge. To move your own code to the spec names, follow the
[migration checklist](migration-bus-dual-emit.md).

!!! warning "Alpha channel only"
    `ovos-spec-tools` has only prereleases on PyPI. The namespace bridge is in
    the `ovos-bus-client` prereleases from 2.3.0a1. The stable and testing channels
    pin `ovos-bus-client` below 2.0.0, and that client does not bridge the two
    namespaces. See [Release Channels](release-channels.md).

---
**Read next:** [ovos-spec-tools](spec-tools-lib.md) · [ovos-test-harness](spec-test-harness.md) · [Bus namespace migration](bus-namespace-migration.md)
**Related:** [Formal Specifications](architecture-specs.md) · [MessageBus Service](bus-service.md) · [Intent Service](intent-service.md) · [Core Libraries](core-libraries.md)
