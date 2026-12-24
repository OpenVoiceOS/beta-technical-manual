# ovos-core
<!-- agent-hint
covers: the role of ovos-core, its subsystems, pipeline match limits, skill loading, console commands and subsystem enable flags
source: OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/skill_installer.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-manager.md
-->

!!! success "Maturity: Mature ⬤⬤⬤⬤⬤"
    Long-lived and actively maintained. Depend on it freely. Rated by [repository health](maturity.md), not version.

!!! abstract "In a nutshell"
    `ovos-core` is the "brain" of your assistant. It does not listen through the microphone or talk through the speaker. Those are separate helpers. It is the part in the middle that loads your skills, takes the words you said, decides which skill should answer, and hands back the reply.

    Think of it as the dispatcher in a control room, routing each request to the right place without doing the talking or listening itself. Everything it does travels over the [messagebus](bus-service.md). See also the [Glossary](glossary.md).

??? info "📐 Formal specification"
    `ovos-core` is the reference **orchestrator**, the logical role that runs the pipeline, routes matches to handlers, and emits the handler-lifecycle events. That role is specified by **[OVOS-PIPELINE-1: Utterance Lifecycle & Pipeline](https://github.com/OpenVoiceOS/architecture/blob/dev/pipeline-1.md)**. The transformer chains it hosts are specified by **[OVOS-TRANSFORM-1: Transformer Plugins](https://github.com/OpenVoiceOS/architecture/blob/dev/transformer.md)**, and the intent/entity registration it ingests by **[OVOS-INTENT-4: Intent & Entity Registration](https://github.com/OpenVoiceOS/architecture/blob/dev/intent-4.md)**. See also the [spec index](architecture-specs.md). The specs are implementation-agnostic, so any conformant orchestrator can replace `ovos-core` and run the same skills.

`ovos-core` is the central intelligence of OpenVoiceOS. It acts as the orchestrator, managing the lifecycle of skills, coordinating the intent pipeline, and ensuring smooth communication between all parts of the system.

**In plain terms:** `ovos-core` is the "brain" service. It does not capture audio or speak. Those are separate services. Its job is to load your skills, take the transcribed text off the bus, decide which skill handles it, and hand off the reply. Everything it does flows over the [messagebus](bus-service.md).

## Role in the System

Every user utterance, whether captured from a microphone or received via a remote client, flows through `ovos-core`. It handles:

- **Discovering and loading skill plugins.**


- **Routing utterances** through various NLP and intent-matching stages.


- **Managing [sessions](session.md)** and their associated states.


- **Coordinating system-wide events** via the [messagebus](bus-service.md).

For the full path of one request, see [The Life of an Utterance](life-of-an-utterance.md).

## Architecture

The diagram below shows the key components within `ovos-core` and how they interact with other services:

```mermaid
flowchart TD
    BUS(["ovos-messagebus<br/>(WebSocket pub/sub)"])
    BUS --- CORE["ovos-core (this service)"]
    CORE --- SM["Skill Manager<br/>loads/unloads skill plugins"]
    CORE --- IS["Intent Service<br/>routes utterances through the pipeline"]
    IS --- UT[Utterance Transformers]
    IS --- MT[Metadata Transformers]
    IS --- IT[Intent Transformers]
    IS --- PP["Pipeline plugins<br/>Adapt, Padatious, Converse, Fallback, …"]
    CORE --- SI["Skill Installer<br/>runtime pip install/uninstall"]
    CORE --- EVS["Event Scheduler<br/>timed bus events"]
    BUS --- LISTENER["ovos-dinkum-listener<br/>STT / wake word → ovos.utterance.handle<br/>(legacy: recognizer_loop:utterance)"]
    BUS --- AUDIO["ovos-audio<br/>TTS playback"]
    BUS --- GUI["ovos-gui<br/>GUI layer"]
    BUS --- PHAL["ovos-phal<br/>hardware/platform plugins"]
```

*Diagram: the messagebus connects ovos-core, with its Skill Manager, Intent Service (transformers and pipeline plugins), Skill Installer, and Event Scheduler, to the sibling services ovos-dinkum-listener, ovos-audio, ovos-gui, and ovos-phal.*

!!! warning "Alpha channel only"
    `ovos-dinkum-listener` 0.8.0a1 and later emit `ovos.utterance.handle`. The stable `ovos-dinkum-listener` 0.5.0 emits `recognizer_loop:utterance`, and the stable `ovos-core` 2.1.1 listens only for that message.

The sibling services have their own pages: [Speech Service](speech-service.md) (`ovos-dinkum-listener`), [Audio Service](audio-service.md) (`ovos-audio`), [GUI Service](gui-service.md) (`ovos-gui`) and [PHAL](phal.md) (`ovos-phal`).

## Key Components

For more detail on each subsystem:

- **[Skill Manager](skill-manager.md)**: finds, loads, and manages skill lifecycles. Its connectivity gate can hold back a skill that requires a network or internet connection until that connection is available. A skill that does not declare its [runtime requirements](skill-runtime-requirements.md) requires both by default.
- **[Intent Service](intent-service.md)**: the utterance handling flow, language disambiguation, and the query API.
- **Intent Pipeline**: the ordered sequence of **pipeline plugins** that decide what the user wants. Each exposes a single `match(utterances, lang, session) → Match | None` contract (in `ovos-core` the third argument is the bus `Message`, which carries the session), and they run **first-match-wins**, with no cross-plugin confidence scoring (OVOS-PIPELINE-1 §4, §6.2). `ovos-core` ships three pipeline plugins itself: [Converse](converse-pipeline.md), [Fallback](fallback-pipeline.md) and [Stop](stop-pipeline.md). Other pipeline plugins are separate packages, for example [Adapt](adapt-pipeline.md), [Padatious](padatious-pipeline.md) and [Common Query](cq-pipeline.md). See [Pipelines Overview](pipelines-overview.md).
- **[Transformer Plugins](transformer-plugins.md)**: modify utterances, metadata, or intent matches as they move through the pipeline.
- **[Event Scheduler](scheduler-service.md)**: fires bus events at a set time.
- **[Skill Installer](skill-installer.md)**: installs and uninstalls Python packages, skills included, on a bus request. It refuses each request until you set `skills.installer.allow_pip` to `true`.

!!! warning "Alpha channel only"
    In `ovos-core` 2.1.4a1 and later, the connectivity gate is off by default. Every skill loads at startup unless you set `skills.use_deferred_loading` to `true`. The stable `ovos-core` 2.1.1 always applies the gate.

### Intent pipeline limits

!!! warning "Alpha channel only"
    These limits are in `ovos-core` 3.7.0a1 and later. The stable `ovos-core` 2.1.1 has no limit
    and waits until the match call returns.

The intent service bounds each match call of a pipeline plugin:

| Setting | Default | Function |
|---|---|---|
| `intents.<pipe_id>.match_timeout` | `intents.match_timeout` | Seconds that one match call of this plugin can take |
| `intents.match_timeout` | `10` | Value for each plugin that has no own setting |
| `intents.<pipe_id>.match_workers` | `intents.match_workers` | Threads in the worker pool of this plugin |
| `intents.match_workers` | `4` | Value for each plugin that has no own setting |

`<pipe_id>` is the plugin id without the `-high`, `-medium` or `-low` suffix. A match call that does not return before its timeout is a decline, and the pipeline continues to the next plugin. Each plugin has its own worker pool, so a plugin that stops responding fills only its own pool. When all workers of a pool are held by calls past their timeout, the plugin declines each new call immediately.

### Skill loading events

The skill manager scans for installed skills every 30 seconds and loads each skill that is not loaded. The scan skips each skill in `skills.blacklisted_skills`, each skill that the connectivity gate holds back, and each skill that `skillmanager.deactivate` or `skillmanager.keep` turned off. To load a deactivated skill again, send `skillmanager.activate`. The scan does not try again a skill that raised an error while it started. Correct the cause and restart `ovos-core`. See [Skill Manager](skill-manager.md).

!!! warning "Alpha channel only"
    The skill manager also loads and unloads plugin skills when these events occur. The stable `ovos-core` 2.1.1 handles none of them. It finds a new skill in the periodic scan, and an uninstalled skill stays loaded until you restart.

    - `ovos.skills.install.complete` or `ovos.pip.install.complete` (3.5.4a2 and later): it loads each skill that the installer made available. In 3.7.0a2 and later, it first reloads each loaded skill that the installer upgraded.
    - `ovos.skills.uninstall.complete` or `ovos.pip.uninstall.complete` (3.5.5a1 and later): it unloads each skill whose package is not installed.
    - `skillmanager.rescan` (3.5.4a2 and later): it scans for skills that are not loaded and loads them. It replies `skillmanager.rescan.response` with the data `{"loaded": [...]}`, the list of skill ids that the scan loaded.

    The skill manager loads one skill after another by default. In 3.7.27a2 and later, set `skills.parallel_load_workers` to a number above 1 to load several skills at the same time.

---

## Entry Points

If you are running OVOS manually, you can use these commands:

| Command | Module |
|---|---|
| `ovos-core` | `ovos_core.__main__:main` |
| `ovos-intent-service` | `ovos_core.intent_services.service:launch_standalone` |
| `ovos-skill-installer` | `ovos_core.skill_installer:launch_standalone` |

!!! warning "Alpha channel only"
    In `ovos-core` 3.7.6a2 and later, the `ovos-core` command runs `ovos_core.__main__:cli`.

`ovos-core` runs the intent service and the skill installer in its own process. To run `ovos-intent-service` as a separate process, start the core with `python -m ovos_core --disable-intent-service`. To run `ovos-skill-installer` as a separate process, start the core with `python -m ovos_core --disable-installer`. The `ovos-core` command of the stable 2.1.1 ignores these flags. See [Subsystem Enable Flags](#subsystem-enable-flags).

Without the flag, two processes answer the same messages. Each utterance is matched and dispatched twice, and each install request runs twice. With `--disable-intent-service`, `ovos-core` waits for an intent service on the bus before it loads skills. See [Composable Deployments](composable-deployments.md).

## Subsystem Enable Flags

You can customize which parts of `ovos-core` start from the **CLI** flags, or from Python. These are
keyword arguments to `main()`/`SkillManager`, not `mycroft.conf` keys, so there is no
configuration-file equivalent:

| Flag | Subsystem |
|---|---|
| `enable_intent_service` | `IntentService` |
| `enable_installer` | `SkillsStore` |
| `enable_event_scheduler` | `EventScheduler` |
| `enable_skill_api` | `SkillApi.connect_bus` |
| `enable_file_watcher` | Skill settings file watcher |

`main()` turns on all five subsystems by default. The `SkillManager` constructor does not. Its `enable_intent_service`, `enable_installer`, `enable_event_scheduler` and `enable_skill_api` arguments default to `False`. Its `enable_file_watcher` argument defaults to `True`.

`python -m ovos_core` has one flag to turn off each subsystem: `--disable-intent-service`, `--disable-installer`, `--disable-event-scheduler`, `--disable-skill-api` and `--disable-file-watcher`.

!!! warning "Alpha channel only"
    In `ovos-core` 3.7.6a2 and later, the `ovos-core` command also reads these flags. The `ovos-core` command of the stable 2.1.1 ignores them and starts all five subsystems. With the stable release, use `python -m ovos_core` with the flag.

---

*Source code: [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core).*

---
**Read next:** [Skill Manager](skill-manager.md) · [Intent Service](intent-service.md)
**Related:** [MessageBus Service](bus-service.md) · [Skill Installer](skill-installer.md) · [Formal Specifications](architecture-specs.md)
