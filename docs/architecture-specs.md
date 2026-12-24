# Formal Specifications
<!-- agent-hint
covers: the index of the OpenVoiceOS formal specifications, their manual pages, and how to read and cite a spec
source: OpenVoiceOS/architecture:README.md, OpenVoiceOS/architecture:VERSIONING.md, OpenVoiceOS/architecture:CHANGELOG.md, OpenVoiceOS/architecture:appendix/versioning.md, OpenVoiceOS/architecture:appendix/adoption.md, OpenVoiceOS/architecture:bridge-1.md, OpenVoiceOS/ovos-docs-viewer:ovos_docs_viewer/ovos_docs.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: spec-tooling.md
-->

!!! abstract "In a nutshell"
    OVOS is not only an implementation. Its component contracts are written
    down as a set of **formal, implementation-agnostic specifications**. They
    define *exactly* how the parts talk to each other: the bus messages, the
    session, the intent pipeline, and the pipeline and transformer plugins.
    If you are new, treat them as the authoritative description of how OVOS is
    meant to work. If you are building plugins, skills, or a whole new
    orchestrator, they are the **source of truth**. Where this manual or the
    current code diverges from a spec, the spec wins.

The specifications live in the
[**OpenVoiceOS/architecture**](https://github.com/OpenVoiceOS/architecture)
repository. They are **prescriptive, not descriptive**: they describe the
intended architecture, not a transcript of any one codebase. That is what lets
a skill written against the intent stack run on *any* conformant orchestrator,
in any language, under any pipeline configuration. It is also what lets a
second project adopt the same formats and bus contracts without buying into
OVOS as a whole.

A specification can describe behavior that the released components do not have.
The appendix of that repository gives a
[repository map and an adoption status for most specifications](https://github.com/OpenVoiceOS/architecture/blob/dev/appendix/adoption.md).
OVOS-INSTALL-1 and OVOS-TOOLS-1 have no entry in it.
This table is not normative, and it can be older than the code. Read it, and the
manual page of the subsystem, before you depend on a topic or a field.

Most subsystem pages in this manual have a callout like this one:

??? info "Formal specification"
    This subsystem is specified by **[OVOS-EXAMPLE-1: Example](https://github.com/OpenVoiceOS/architecture)**.

Follow it to the precise wire format, field-by-field, with conformance
requirements.

---

## The voice operating system model

The specifications are organized around one idea: OVOS is a **voice operating
system**, not a voice assistant. A voice assistant is a product that answers
questions. A voice OS is a *platform* that defines the boundary between user
input and computation, arbitrates which application handles each utterance, and
provides a stable ABI that arbitrary third-party applications run against
without knowing anything about each other. The analogy to a general-purpose OS
is direct:

| OS concept | Voice OS equivalent |
|---|---|
| IPC / message passing | The bus and the **[Message](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md)** envelope |
| Shared memory | The **[Session](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md)** carrier |
| Process scheduler | **[Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)** plugin ordering |
| Loadable kernel modules | Pipeline plugins and transformer plugins |
| Process supervision | The handler-lifecycle events |
| System-call ABI | The `match(utterances, lang, session) → Match` contract |

---

## The specifications

### Intent stack: what a skill defines

| Spec | What it covers |
|------|----------------|
| [**OVOS-INTENT-1: Sentence Template Grammar**](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-1.md) | The `(a\|b)` / `[optional]` / `{slot}` / `<vocab>` grammar shared by `.intent`, `.voc`, `.dialog`, `.entity` resource files. |
| [**OVOS-INTENT-2: Locale Resource Formats**](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-2.md) | The `locale/` folder layout and the plain-text resource file formats (`.intent`, `.dialog`, `.voc`, `.entity`, `.prompt`, `.blacklist`, `.required`). |
| [**OVOS-INTENT-3: Intent Definition**](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-3.md) | What an intent *is*: keyword vs template definition, skill/intent identity, and the match-result shape. |
| [**OVOS-INTENT-4: Intent and Entity Registration Bus Contract**](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md) | The broadcast bus messages a skill uses to declare its intents and entities, and the orchestrator's introspection manifest. |

### Bus stack: how components talk

| Spec | What it covers |
|------|----------------|
| [**OVOS-MSG-1: Bus Message**](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md) | The JSON `{type, data, context}` envelope, `source`/`destination` routing, and the `forward` / `reply` / `response` derivations every message obeys. |
| [**OVOS-SESSION-1: Session Specification**](https://github.com/OpenVoiceOS/architecture/blob/dev/session-1.md) | The wire shape of the session (the per-conversation state that rides in every message) and the field registry other specs extend. |
| [**OVOS-SESSION-2: Session Lifecycle and State Ownership**](https://github.com/OpenVoiceOS/architecture/blob/dev/session-2.md) | Who owns session state, when it may be mutated, the reserved `"default"` device session, and how the components converge on the same state without a push topic. |
| [**OVOS-BRIDGE-1: Bus Bridge and Opaque Relay**](https://github.com/OpenVoiceOS/architecture/blob/dev/bridge-1.md) | How a bridge relays messages between the bus and remote participants, and preserves their sessions. A [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) mesh is one system built on this role ([HiveMind specifications](https://github.com/JarbasHiveMind/architecture)). |
| [**OVOS-INSTALL-1: Plugin Installation Bus Contract**](https://github.com/OpenVoiceOS/architecture/blob/dev/install-1.md) | How a client asks for a plugin to be installed, and how it names the environment the install must land in, since a plugin installed into the wrong container is never loaded. |
| [**OVOS-TOOLS-1: Agent Tools Bus Contract**](https://github.com/OpenVoiceOS/architecture/blob/dev/tools-1.md) | How a component offers tools on the bus, and how an agent lists and calls them. |

### Orchestrator stack: what processes utterances

| Spec | What it covers |
|------|----------------|
| [**OVOS-PIPELINE-1: Utterance Lifecycle and Pipeline**](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md) | The foundational input/output spec: the `match(utterances, lang, session) → Match` contract, **first-match-wins** ordering, dispatch, and the handler-lifecycle events. |
| [**OVOS-TRANSFORM-1: Transformer Plugins**](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md) | The six ordered chains (audio / utterance / metadata / intent / dialog / tts) that enrich or rewrite artifacts at fixed points in the lifecycle, plus the typed-slots stage (§3.7), which is not a chain. |
| [**OVOS-CONTEXT-1: Intent Context**](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-context.md) | The decaying, per-session key/value store that **gates** which intents may match across conversational turns. |
| [**OVOS-CONVERSE-1: Active Handlers and Interactive Response**](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md) | How a skill stays "active" to intercept follow-ups, and the response window that collects a single follow-up reply. |
| [**OVOS-STOP-1: Stop Pipeline Plugin**](https://github.com/OpenVoiceOS/architecture/blob/dev/stop-1.md) | How "stop" cascades to the most recently active handler, or triggers a global stop. |
| [**OVOS-PERSONA-1: Persona Pipeline Plugin**](https://github.com/OpenVoiceOS/architecture/blob/dev/persona.md) | A complete conversational agent (e.g. an LLM) as a summonable pipeline stage. |
| [**OVOS-FALLBACK-1: Fallback Pipeline Plugin**](https://github.com/OpenVoiceOS/architecture/blob/dev/fallback.md) | The priority-ordered handlers that catch utterances no earlier stage claimed. |
| [**OVOS-COMMON-QUERY-1: Common Query Pipeline Plugin**](https://github.com/OpenVoiceOS/architecture/blob/dev/common-query.md) | The scatter-gather question-answering contest across every skill that can answer. |

### I/O stack: input and output surfaces

| Spec | What it covers |
|------|----------------|
| [**OVOS-AUDIO-IN-1: Audio Input Service**](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-in.md) | Capture → audio-transformer chain → STT → utterance, plus the listening-lifecycle signals. |
| [**OVOS-AUDIO-1: Audio Output Service**](https://github.com/OpenVoiceOS/architecture/blob/dev/audio-out.md) | Dialog-transformer chain → TTS → tts-transformer chain → playback queue, plus remote-client rendering. |
| [**OVOS-GUI-1: GUI Display Subsystem**](https://github.com/OpenVoiceOS/architecture/blob/dev/gui-1.md) | The closed `SYSTEM_*` template vocabulary, the interchangeable render backends that draw it, the `gui.*` wire protocol, and the `ovos.notification.*` topics shown outside the templates. |

### Media stack: playback and transport

| Spec | What it covers |
|------|----------------|
| [**OVOS-OCP-1: Common Playback: the Virtual Media Player**](https://github.com/OpenVoiceOS/architecture/blob/dev/ocp-1.md) | The per-session **virtual media player** and its MPRIS-style search / play / pause / resume control surface. |

### Scheduling stack: timed and recurring events

| Spec | What it covers |
|------|----------------|
| [**OVOS-SCHEDULER-1: Scheduled Events**](https://github.com/OpenVoiceOS/architecture/blob/dev/scheduler-1.md) | When a scheduled event fires, what happens to a missed occurrence, how a schedule survives a restart, and how time zones and clock changes are handled. |

---

## Manual pages for each specification

| Specification | Manual page |
|---------------|-------------|
| INTENT-1, INTENT-2 | [Resource Files](resource-files.md) |
| INTENT-3, INTENT-4 | [Intent Design](intents.md) |
| MSG-1 | [Bus Service](bus-service.md) |
| SESSION-1, SESSION-2 | [Session Aware Skills](session.md) |
| BRIDGE-1 | [Bus Bridges](bus-bridge.md) |
| INSTALL-1 | [Skill Installer](skill-installer.md) |
| TOOLS-1 | [Agent Tool Plugins](tool-plugins.md), [Share Tools on the OVOS Messagebus](ai-agent-bus-tools.md) |
| PIPELINE-1 | [Intent Pipeline](pipelines-overview.md) |
| TRANSFORM-1 | [Transformer Plugins](transformer-plugins.md) |
| CONTEXT-1 | [Context](context.md) |
| CONVERSE-1 | [Converse](converse.md) |
| STOP-1 | [Stop Pipeline](stop-pipeline.md) |
| PERSONA-1 | [Persona Pipeline](persona-pipeline.md) |
| FALLBACK-1 | [Fallback Pipeline](fallback-pipeline.md) |
| COMMON-QUERY-1 | [Common Query Pipeline](cq-pipeline.md) |
| SCHEDULER-1 | [Scheduled Events](scheduler-service.md) |
| AUDIO-IN-1 | [Speech Service](speech-service.md) |
| AUDIO-1 | [Audio Service](audio-service.md) |
| GUI-1 | [GUI Protocol](gui-protocol.md) |
| OCP-1 | [ovos-media](ovos-media.md) |

---

## How to read a spec

Each spec is a standalone document with a scope statement, the normative wire
format, and a conformance section. The key words **MUST**, **SHOULD**, and
**MAY** are used as in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

Every spec header carries three fields, for example
`**Spec ID:** OVOS-MSG-1 · **Version:** 2 · **Status:** Draft`:

- **Spec ID**: what you cite, always with a section number — `OVOS-MSG-1 §2.1.1`.
- **Version**: the compatibility class of the spec, as the
  [versioning policy](https://github.com/OpenVoiceOS/architecture/blob/dev/VERSIONING.md) defines it.
  `1` means that a component from before the spec continues to work, but it can have fewer
  features. `2` means that adoption needs a coordinated change. The class changes only when an
  edit breaks compatibility with the prior class.
- **Status**: where the document stands. **Every spec has the status `Draft`.** Nothing here is
  ratified, so a requirement can change. That is the reason the specs and the code are
  audited against each other continuously rather than once.

A spec has no revision number. The
[CHANGELOG](https://github.com/OpenVoiceOS/architecture/blob/dev/CHANGELOG.md) records each change
to a requirement or to a wire surface. Editorial changes have no entry. Cite the spec ID and the
section.

- **Newcomers:** read the scope and the worked examples. Skip the conformance
  tables until you need them. Start with
  [OVOS-MSG-1](https://github.com/OpenVoiceOS/architecture/blob/dev/msg-1.md)
  (the message), then
  [OVOS-PIPELINE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)
  (how an utterance is handled).
- **Skill authors:** OVOS-INTENT-1 → INTENT-2 → INTENT-3 cover your intents and
  locale files. Read CONTEXT-1 if an intent depends on context, and FALLBACK-1 if the skill
  has a fallback handler. Add INTENT-4 only if you need the registration wire format.
- **Plugin / orchestrator builders:** the conformance sections are your test
  checklist. The
  [README registry](https://github.com/OpenVoiceOS/architecture/blob/dev/README.md)
  lists every spec and its compatibility class.

The repository also ships a non-normative
[appendix](https://github.com/OpenVoiceOS/architecture/tree/dev/appendix) with
design rationale, comparisons to other voice systems, and the catalog of
deliberate divergences from current OVOS code.

!!! tip "Citing a spec stably"
    Links to `dev` (as used throughout this manual) always show the latest wording, which is
    what you want while reading. If you need to **cite** a specific clause elsewhere, such as in an
    issue, a commit message, or another project's own documentation, link to the file at a
    specific commit hash instead of `dev`, so the cited text cannot shift under the link later.
    On GitHub, press <kbd>y</kbd> while viewing the file to swap the URL's `dev` for the exact
    commit it resolved to.

---

## Building on the specs

You rarely need to implement a spec from scratch. The
[**Specification Tooling**](spec-tooling.md) page covers the reference
implementation ([`ovos-spec-tools`](https://github.com/OpenVoiceOS/ovos-spec-tools)),
the executable conformance suite
([`ovos-test-harness`](https://github.com/OpenVoiceOS/ovos-test-harness)), and the
[bus-client namespace migration](bus-namespace-migration.md#namespace-migration) that lets the
ecosystem adopt the `ovos.*` topics without a flag day.

!!! warning "Alpha channel only"
    `ovos-spec-tools` has only prereleases on PyPI. The namespace migration is in the
    `ovos-bus-client` prereleases from 2.3.0a1. The command `ovos-docs-viewer architecture` needs the
    prerelease of `ovos-docs-viewer`:

    ```bash
    pip install -U --pre ovos-spec-tools ovos-bus-client ovos-docs-viewer
    ```

    Read [Release Channels](release-channels.md) before you mix channels.

---
**Read next:** [Specification Tooling](spec-tooling.md) · [Maturity Scale](maturity.md)
**Related:** [High-level Overview](architecture-overview.md) · [MessageBus Service](bus-service.md) · [Intent Service](intent-service.md) · [Plugin Manager](plugin-manager.md) · [Read the specs in your terminal](docs-viewer.md) (`ovos-docs-viewer architecture`)
