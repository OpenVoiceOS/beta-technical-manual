# Migrating to ovos-config 2.0.0

<!-- agent-hint
covers: ovos-config 2.0.0 pipeline renames and language casing
source: OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, OpenVoiceOS/ovos-config:ovos_config/locale.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/skills.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-deployers.md
-->

!!! abstract "In a nutshell"
    `ovos-config` `2.0.0` writes the default pipeline stages as plugin IDs and
    changes the default `lang` casing. This matters if you have a customized
    `intents.pipeline` list, or if your code compares the `lang` config value
    as a literal string. `ovos-core` maps the short stage IDs to plugin IDs,
    so a custom list keeps working. Use plugin IDs when you edit the list, and
    compare `lang` case-insensitively.

### ovos-config 2.0.0: pipeline renames and `en-US` casing

[`ovos-config`](https://github.com/OpenVoiceOS/ovos-config) `2.0.0` writes
every stage of the default `intents.pipeline` list as a plugin ID.

A custom `intents.pipeline` list of short stage IDs keeps working. Every
[`ovos-core`](https://github.com/OpenVoiceOS/ovos-core) release that installs
with `ovos-config` `2.x` maps the short IDs to plugin IDs. Each stage still
needs its plugin: `ovos-core` skips a stage when no installed plugin provides
it. The `ocp_fallback` ID has no mapping, so `ovos-core` skips it. Use
`ovos-ocp-pipeline-plugin-low`, the low-confidence OCP stage, in its place.

The default `intents.pipeline` before `2.0.0`:

```json
["stop_high", "converse", "ocp_high", "padatious_high", "adapt_high",
 "ocp_medium", "fallback_high", "stop_medium", "adapt_medium",
 "adapt_low", "common_qa", "fallback_medium", "fallback_low"]
```

The default `intents.pipeline` in `2.0.0`:

```json
["ovos-stop-pipeline-plugin-high", "ovos-converse-pipeline-plugin",
 "ovos-ocp-pipeline-plugin-high", "ovos-padatious-pipeline-plugin-high",
 "ovos-adapt-pipeline-plugin-high", "ovos-m2v-pipeline-high",
 "ovos-ocp-pipeline-plugin-medium", "ovos-fallback-pipeline-plugin-high",
 "ovos-stop-pipeline-plugin-medium", "ovos-adapt-pipeline-plugin-medium",
 "ovos-fallback-pipeline-plugin-medium", "ovos-fallback-pipeline-plugin-low"]
```

`2.0.0` adds `ovos-m2v-pipeline-high`, a stage of the
[Model2Vec pipeline](m2v-pipeline.md), to the default list.

`adapt_low` and `common_qa` are not in the default list. To use them, add these
IDs to `intents.pipeline`:

- `"ovos-adapt-pipeline-plugin-low"`, the low-confidence tier of the
  [Adapt pipeline](adapt-pipeline.md).
- `"ovos-common-query-pipeline-plugin"`, the
  [Common Query pipeline](cq-pipeline.md).

!!! warning "Alpha channel only"
    From `ovos-config` `2.3.9a1`, the default list also has
    `ovos-padatious-pipeline-plugin-medium`.

See [Pipelines Overview](pipelines-overview.md) for the stage list and how the
pipeline matcher chain works. To change the list, see
[Building Your Pipeline](building-your-pipeline.md). The
[Configuration Reference](config-reference.md) shows the `mycroft.conf` keys.

`ovos-config` `2.0.0` also changes the default `"lang"` value in `mycroft.conf`
from `"en-us"` to `"en-US"`. An exact string comparison against `"en-us"` does
not match this default. Compare case-insensitively or update the literal.

`2.0.0` also changes these defaults in the shipped `mycroft.conf`:

- There is no `skills.directory` key.
- `gui.idle_display_skill` changes from `skill-ovos-homescreen.openvoiceos` to
  `ovos-skill-homescreen.openvoiceos`.
- There are no NLP plugin blocks (`tokenization`, `segmentation`,
  `keyword_extract`, `coref`, `postag`). The `ovos-plugin-manager` factories
  still read a block that you set.
- `intents.common_query.reranker` changes from `ovos-choice-solver-bm25` to
  `ovos-flashrank-reranker-plugin`.
- `intents.OCP` has no `experimental_media_classifier`,
  `experimental_binary_classifier` or `classifier_threshold` key.
- There is no top-level `padatious` block.

Lifecycle:

| Change | Active | Deprecated but functional | Dropped |
|---|---|---|---|
| Short pipeline stage IDs (`stop_high`, `converse`, ...) | before `ovos-config` `2.0.0` | yes, `ovos-core` maps them to plugin IDs | not dropped |
| `lang` default `"en-us"` | before `2.0.0` | n/a | `2.0.0` (the default is `"en-US"`) |
| `skills.directory` default key | before `2.0.0` | yes, `ovos-plugin-manager` reads a user value and uses `skills` without one | default key removed in `2.0.0` |
| NLP plugin config blocks | before `2.0.0` | yes, the `ovos-plugin-manager` factories read a user value | default blocks removed in `2.0.0` |

---
**Read next:** [Updating From Older OVOS](updating-from-older-ovos.md)
**Related:** [For Device & Fleet Operators](updating-deployers.md) · [Version-Compatible Skills & Plugins](version-compat-guide.md)
