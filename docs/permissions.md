# Permissions & Activation Control

<!-- agent-hint
covers: converse mode, converse activation mode, fallback mode, per-session exclusions and the skill blacklist
source: OpenVoiceOS/ovos-workshop:ovos_workshop/permissions.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/fallback.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/converse_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/fallback_service.py, OpenVoiceOS/ovos-core:ovos_core/intent_services/service.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/pipeline.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/session.py, OpenVoiceOS/ovos-config:ovos_config/mycroft.conf, JarbasHiveMind/HiveMind-core:hivemind_core/scripts.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: converse-pipeline.md
-->

!!! abstract "In a nutshell"
    Not every skill should be allowed to join every conversation. The sections below cover the
    controls that decide which skills may participate: converse whitelists and blacklists,
    activation modes, and the global skill blacklist. For switching groups of *intents* on
    and off inside one skill, see [Intent Layers](layers.md). That page owns the layering
    mechanism.

??? info "📐 Formal specification"
    **[OVOS-CONVERSE-1](https://github.com/OpenVoiceOS/architecture/blob/dev/converse.md)**
    specifies the converse candidate list and the converse poll. See the
    [spec index](architecture-specs.md). The specification does not define the whitelists,
    blacklists or activation modes of the converse plugin. They are settings of the
    converse plugin in [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core).

!!! note "Routing/participation controls, not a security boundary"
    Converse and fallback permission settings decide which already-loaded skills get to
    *participate* in a given turn. They are not a security or sandboxing mechanism. A
    skill that is loaded has full code-execution rights regardless of its converse
    whitelist/blacklist status; these settings cannot contain a malicious skill, they can
    only stop it from being offered a turn. See
    [Privacy & Security: skills are not sandboxed](privacy-security.md#skills-are-not-sandboxed).

## Permissions

**Module:** `ovos_workshop.permissions`

Permission enums control how the converse and fallback systems select which skills may participate.

### ConverseMode

Controls which skills are allowed to participate in converse at all.

```python
from ovos_workshop.permissions import ConverseMode

```

| Value | Meaning |
|---|---|
| `ACCEPT_ALL` | Any skill may converse (default) |
| `WHITELIST` | Only explicitly whitelisted skills may converse |
| `BLACKLIST` | All skills except blacklisted ones may converse |

Configure in `mycroft.conf`:

```json
{
  "skills": {
    "converse": {
      "converse_mode": "accept_all",
      "converse_whitelist": ["skill-id-1"],
      "converse_blacklist": ["skill-id-2"]
    }
  }
}

```

!!! note "`intents.ovos-converse-pipeline-plugin` overrides this section"
    The [converse plugin](converse-pipeline.md) reads `skills.converse` only when its own
    `intents.ovos-converse-pipeline-plugin` config section is empty. If you set any key
    in that section, the plugin reads that section and ignores all of `skills.converse`.
    Keep these settings in one place.

!!! warning "A blocked skill still takes part in the converse poll"
    `ovos-core` applies the whitelist or blacklist after the poll. It pings each converse
    candidate, so a blocked skill receives the ping and its `can_converse()` method runs.
    If the skill claims the utterance, `ConverseService` drops the claim and writes no log
    line about the block. At log level `DEBUG`, the log shows
    `Attempting to converse with skill: <skill_id>`. No `<skill_id>.converse.request`
    message follows, and `converse()` does not run.

    The mode does not apply to a skill that waits in `get_response()`. The plugin gives
    that skill the next utterance without this check. If a skill that you expect to
    converse is silent, check `converse_mode`, `converse_whitelist` and
    `converse_blacklist` in your config. To read the logs, see
    [How to debug intent matching](raspovos-troubleshooting.md#how-to-debug-intent-matching).

### ConverseActivationMode

Controls when a skill is allowed to add itself to the active skills list (enabling converse).

```python
from ovos_workshop.permissions import ConverseActivationMode

```

| Value | Meaning |
|---|---|
| `ACCEPT_ALL` | Any skill may activate itself (default) |
| `PRIORITY` | A skill may activate only if no active skill has a higher priority |
| `WHITELIST` | Only explicitly whitelisted skills may self-activate |
| `BLACKLIST` | All skills except blacklisted ones may self-activate |

`PRIORITY` reads `skills.converse.converse_priorities`, a `{skill_id: priority}` map. A
skill that is not in the map has priority 50. A larger number is a higher priority.
`ovos-core` refuses the request when an active converse candidate has a larger number than
the skill that asks. Fallback priorities use the opposite order.

The activation mode applies only to the activation request of a skill (`self.activate()`,
bus topic `intent.service.skills.activate`). After an intent match, `ovos-core` adds the
matched skill to the converse candidates, whatever the activation mode is. To stop the
`converse()` method of a skill, use `converse_mode`. The settings `max_activations`,
`skill_activations` and `cross_activation` also limit activation requests. See
[Converse Pipeline](converse-pipeline.md).

Configure in `mycroft.conf`. `WHITELIST`/`BLACKLIST` here reuse the same
`converse_whitelist`/`converse_blacklist` lists shown above. There is no separate
activation-specific list:

```json
{
  "skills": {
    "converse": {
      "converse_activation": "accept_all"
    }
  }
}

```

### FallbackMode

Controls which registered fallback skills may handle an utterance.

```python
from ovos_workshop.permissions import FallbackMode

```

| Value | Meaning |
|---|---|
| `ACCEPT_ALL` | Any `FallbackSkill` may handle utterances (default) |
| `WHITELIST` | Only explicitly whitelisted fallback skills may respond |
| `BLACKLIST` | All fallback skills except blacklisted ones may respond |

Configure in `mycroft.conf`:

```json
{
  "skills": {
    "fallbacks": {
      "fallback_mode": "accept_all",
      "fallback_whitelist": [],
      "fallback_blacklist": [],
      "fallback_priorities": {}
    }
  }
}

```

`fallback_priorities` is a `{skill_id: priority}` map that overrides the priority that a
skill registers. A lower number runs first.

!!! note "`intents.ovos-fallback-pipeline-plugin` overrides this section"
    The [fallback pipeline plugin](fallback-pipeline.md) reads `skills.fallbacks` only when
    its own `intents.ovos-fallback-pipeline-plugin` config section is empty. If you set any
    key in that section, the plugin reads that section and ignores `skills.fallbacks`.
    `FallbackSkill` in [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop) reads
    `skills.fallbacks.fallback_priorities` in both cases.

### Per-session exclusions

Everything above is deployment-wide configuration. The [Session](session.md) carries its own,
finer-grained exclusion surface: `session.blacklisted_skills`, `session.blacklisted_intents`
and `session.blacklisted_pipelines`. Each field initializes from its own config default —
`blacklisted_skills` from `skills.blacklisted_skills`, `blacklisted_intents` from
`intents.blacklisted_intents`, and `blacklisted_pipelines` from
`intents.blacklisted_pipelines` — but all three are per-session and mutable at runtime:
a remote client (for example a
[HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellite that declares
its own session) can exclude skills, individual intents, or whole pipeline stages for *its*
requests without touching the server's config. The gates are enforced across the whole match
path: general intent matching, converse, fallback, and stop all check the session's lists
before dispatching. This is the mechanism to reach for when different satellites must have
different skill sets against one shared core. See [Session](session.md).

!!! warning "Alpha channel only"
    `session.blacklisted_pipelines` and `intents.blacklisted_pipelines` need `ovos-core`
    2.6.0a1 or later (`pip install -U --pre ovos-core`). A stable `ovos-core` ignores both.

A [`hivemind-core`](https://github.com/JarbasHiveMind/HiveMind-core) server can also add
exclusions for each client:

```bash
hivemind-core blacklist-skill <skill_id> <node_id>
hivemind-core blacklist-intent <intent_id> <node_id>
```

!!! warning "Alpha channel only"
    `hivemind-core` 4.3.0a1 and later (`pip install -U --pre hivemind-core`) applies these lists
    through its `policy.chain`. When the server configuration has a `policy.chain`, keep the
    `hivemind-ovos-agent-policy` entry in it. Without that entry, these lists have no effect.
    The default chain contains it.

See [HiveMind permissions](https://jarbashivemind.github.io/HiveMind-community-docs/concepts/security/#permissions).

!!! info "Per-speaker permissions are not possible"
    Every control here applies to a device or a session, never to a *person*. The
    [speaker-verification wake-word gate](ww-verifier.md#speaker-verification) can accept or
    reject an activation by voice, but it never tells the rest of the stack *who* spoke — no
    speaker identity reaches the session, the intent match, or a skill. There is no mechanism
    for "kid-safe mode for this voice" or per-user skill blacklists. If you need per-user
    gating, give each user their own client device or satellite and use the per-session
    exclusions above.

### Utility Functions

```python
from ovos_workshop.permissions import blacklist_skill, whitelist_skill

# Add a skill to the global blacklist in mycroft.conf
blacklist_skill("my-unwanted-skill-id")

# Remove from the blacklist
whitelist_skill("my-unwanted-skill-id")

```

!!! note
    These functions manage a separate, broader kill-switch: `skills.blacklisted_skills` in
    `mycroft.conf`. A skill listed there is prevented from loading at all. It is unrelated
    to the `converse_blacklist`/`fallback_blacklist` keys above, which only restrict
    participation in converse/fallback while the skill still loads normally.

These functions write `skills.blacklisted_skills` to the user configuration file
(`~/.config/mycroft/mycroft.conf`). They return `True` when they change the list and
`False` when they do not.

!!! warning "Alpha channel only"
    `whitelist_skill()` works only in `ovos-workshop` 8.0.3a1 and later (`pip install -U --pre ovos-workshop`).
    In stable `ovos-workshop` 8.0.0, it raises `TypeError` when the skill is in the list, and the
    list does not change. On a stable install, remove the skill ID from `skills.blacklisted_skills`
    in the configuration file yourself.

`ovos-core` checks the list when it loads a skill. A skill that you add to the list stays
loaded until you restart `ovos-core`. A skill that you remove from the list loads at the
next skill scan, which runs every 30 seconds.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop)
(permission enums and helper functions) and
[OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) (converse and fallback
services).*

---
**Read next:** [Converse](converse.md)
**Related:** [Converse Pipeline](converse-pipeline.md) · [Fallback Pipeline](fallback-pipeline.md) · [Intent Layers](layers.md) · [Security & Trust Model](security-model.md) · [Decorators](decorators.md) · [Session Aware Skills](session.md)
