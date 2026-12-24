# Core Libraries

<!-- agent-hint
covers: the map of the shared OVOS Python libraries, with source, docs and license links
source: OpenVoiceOS/ovos-bus-client:pyproject.toml, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/enclosure.py, OpenVoiceOS/ovos-utils:ovos_utils/decorators.py, OpenVoiceOS/ovos-spec-tools:pyproject.toml, OpenVoiceOS/ovos-pydantic-models:pyproject.toml, OpenVoiceOS/ovos-plugin-manager:pyproject.toml, OpenVoiceOS/ovos-workshop:pyproject.toml, OpenVoiceOS/ovos-config:ovos_config/config.py, OpenVoiceOS/kw-template-matcher:kw_template_matcher/__init__.py, OpenVoiceOS/ovos-core:pyproject.toml, OpenVoiceOS/ovos-releases:constraints-alpha.txt
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ecosystem-index.md
-->

!!! abstract "In a nutshell"
    OVOS is built on a handful of shared Python libraries, including the messagebus client, general
    utilities, the plugin manager and the skill framework. Their detailed API reference lives **in
    each library's own repository**, mostly in a `docs/` folder. So the manual gives a **map**: what
    each library is for, and a direct link to its source and docs.
    Keeping the API reference at the source avoids it drifting out of sync with the code. See the
    [Glossary](glossary.md) for terms.

!!! info "Why this is just links"
    Most library repos maintain their own API docs in a `docs/` folder that GitHub renders.
    [`ovos-config`](#ovos-config) is the exception. Re-hosting the docs here would mean keeping two
    copies in sync, so the manual links out to the authoritative source instead. Use the links below.

---

## `ovos-bus-client`

The client for the OVOS [messagebus](bus-service.md): the `MessageBusClient`, the `Message`
object, `Session` handling, and the high-level helper APIs (GUI, OCP) that wrap common
bus chores. It also ships the `ovos-listen` / `ovos-speak` / `ovos-say-to` / `ovos-simple-cli`
[command-line tools](cli-tools.md).

!!! warning "Alpha channel only"
    The `EnclosureAPI` of `ovos-bus-client` is deprecated. Import `EnclosureAPI` from
    `ovos_gui_api_client`, in the
    [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client) package.

- Source: [OpenVoiceOS/ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-bus-client/tree/dev/docs)
- In the manual: [messagebus Service](bus-service.md) (architecture & message flow).
- License: Apache-2.0

## `ovos-utils`

The grab-bag of shared helpers used across OVOS: logging, process/lifecycle management, bus-event
handling (`EventContainer` and handler wrappers), language helpers, sound playback, and many small
utilities. It also provides the `ovos-logs` [log tool](cli-tools.md). The skill decorators are in
[`ovos-workshop`](#ovos-workshop).

- Source: [OpenVoiceOS/ovos-utils](https://github.com/OpenVoiceOS/ovos-utils)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-utils/tree/dev/docs)
- License: Apache-2.0

## `ovos-spec-tools`

--8<-- "snippets/alpha-only.md"

The reference implementation of the [formal specifications](architecture-specs.md): template
expansion, locale loading, dialog rendering, language matching, the message envelope, session
handling and the keyword-intent builder. `ovos-core`, `ovos-bus-client`, `ovos-utils`,
`ovos-config`, `ovos-plugin-manager` and `ovos-workshop` depend on it. It also ships the
`ovos-spec-lint` command.

- Source: [OpenVoiceOS/ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-spec-tools/tree/dev/docs)
- In the manual: [ovos-spec-tools](spec-tools-lib.md)
- License: Apache-2.0

## `ovos-pydantic-models`

Typed [Pydantic](https://docs.pydantic.dev/) models for OVOS bus messages: a schema layer that
lets tools validate and introspect message types instead of passing around raw dicts.

- Source: [OpenVoiceOS/ovos-pydantic-models](https://github.com/OpenVoiceOS/ovos-pydantic-models)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-pydantic-models/tree/dev/docs)
- In the manual: [Bus Events Reference](bus-events.md)
- Protocol reference: [MessageBus Protocol Reference](https://openvoiceos.github.io/ovos-pydantic-models/), a
  browsable catalog of every modelled message, grouped by subsystem
- License: Apache-2.0

The models are generated semi-automatically from source, so the published catalog can lag or
diverge from the code. Treat it as a map of the message space, not as the contract. The
[formal specifications](architecture-specs.md) remain the authority on required behavior.

## `ovos-plugin-manager` (OPM)

Discovers, loads, and configures every kind of OVOS plugin via entry-point groups. Covered in the
manual at [Plugin Manager](plugin-manager.md).

- Source: [OpenVoiceOS/ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-plugin-manager/tree/dev/docs)
- License: Apache-2.0

## `ovos-workshop`

The skill-author framework — the `OVOSSkill` base classes, decorators, intent registration, GUI
helpers, and skill lifecycle. Covered in the manual under [Skill Development](workshop-overview.md).

- Source: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/ovos-workshop/tree/dev/docs)
- License: Apache-2.0

## `ovos-config`

The layered configuration system. The layers merge in this order, and a later layer wins: default,
remote (`web_cache.json`), distribution, system, user, in-memory patch. Covered in the manual at
[Configuration](config.md#config-layer-stack).

!!! warning "Alpha channel only"
    Prereleases of `ovos-config` from 3.0.0a1 have no remote layer. They have an assistant layer
    (`runtime.conf`) between system and user: default, distribution, system, assistant, user,
    in-memory patch. This stack needs a prerelease: `pip install -U --pre "ovos-config>=3.0.0a1"`.

- Source: [OpenVoiceOS/ovos-config](https://github.com/OpenVoiceOS/ovos-config)
- API docs: `ovos-config`'s `docs/` folder holds only a `prerelease-quirks.md` page, not
  an API reference. Its [`README`](https://github.com/OpenVoiceOS/ovos-config/blob/dev/README.md)
  describes the layer stack and the `ovos-config` command. For the Python API, read
  [`ovos_config/config.py`](https://github.com/OpenVoiceOS/ovos-config/blob/dev/ovos_config/config.py).
- License: Apache-2.0

## `kw-template-matcher`

A standalone template-expansion and matching utility for prototyping NLU grammars:
expands templates with optional phrases (`[optional]`), alternatives (`(choice1|choice2)`), and
slots (`{slot_name}`), then matches free text against the expansions with `simplematch` and extracts the slots.
It also ships an OPM plugin: the entry point labeled `ovos-keyword-template-matcher`
registers under the `opm.transformer.intent` group (the pip/PyPI package name is
`keyword-template-matcher`, without the prefix) (`KeywordTemplateMatcher`, an intent
transformer that hooks intent registration on the bus). Use the library directly when
hand-authoring or prototyping matching rules. License note: `pyproject.toml` declares MIT,
but the repository ships no `LICENSE` file (see [Licensing](license.md) for how to treat that).

!!! warning "Alpha channel only"
    The matcher scores a match by the share of query tokens that the template's literal words
    cover, with no fuzzy matching. This score needs a prerelease:
    `pip install -U --pre "keyword-template-matcher>=0.1.9a1"`. The stable release scores a match by
    fuzzy similarity with `rapidfuzz`, and drops a match that scores below 0.4.

- Source: [OpenVoiceOS/kw-template-matcher](https://github.com/OpenVoiceOS/kw-template-matcher)
- API docs: [`/docs`](https://github.com/OpenVoiceOS/kw-template-matcher/tree/dev/docs)
- In the manual: [Intent Transformers](intent-transformers.md#ovos-keyword-template-matcher)

---

`ovos-core` depends directly on `ovos-bus-client`, `ovos-utils`, `ovos-plugin-manager`,
`ovos-workshop` and `ovos-config`. The [release-channel constraints files](release-channels.md)
set version limits for these five, so you do not normally choose their versions yourself.
Prereleases of `ovos-core` also depend on [`ovos-spec-tools`](#ovos-spec-tools), and only
`constraints-alpha.txt` lists it. `keyword-template-matcher` comes with the `plugins` extra of
`ovos-core` 2.1.0 and higher: the stable channel installs `ovos-core` 1.3, whose `plugins` extra
does not contain it. `ovos-pydantic-models` is not a dependency of `ovos-core`: install it yourself
when you want typed message models. The constraints files do not list these last two packages.

For the full list of OVOS repositories, including plugins, skills, and tools, see the
[OVOS Repository Index](ecosystem-index.md).

---
**Read next:** [Language Names](lang-parser.md)
**Related:** [OVOS Repository Index](ecosystem-index.md) · [Plugin Manager](plugin-manager.md) · [Bus Service](bus-service.md) · [Configuration](config.md)
