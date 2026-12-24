# Writing Version-Compatible Skills and Plugins

<!-- agent-hint
covers: the four techniques that keep one skill or plugin working across OVOS releases, and when to pin a floor instead
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/converse.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/hotwords.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/voice_loop/hotwords.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py, OpenVoiceOS/ovos-persona:ovos_persona/__init__.py, OpenVoiceOS/ovos-media:ovos_media/player/__init__.py, OpenVoiceOS/ovos-releases:constraints-testing.txt
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: updating-from-older-ovos.md
-->

!!! abstract "In a nutshell"
    OVOS ships as many independently versioned packages, not one product with one
    version number. If you maintain a skill or plugin that must run on more than one
    of those version combinations at once, use one of the four sanctioned ways to
    write that compatibility, with a worked example for each drawn from a real break
    described in [Updating From Older OVOS](updating-from-older-ovos.md). It also says
    when to stop shimming and pin a dependency floor instead.

## When to bother

Most authors should not carry compatibility code. If you publish a skill or plugin
against the current [`ovos-workshop`](https://github.com/OpenVoiceOS/ovos-workshop)/[`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager) API and pin a sane floor in
`pyproject.toml`, that is enough. Write compatibility code only when you have a real
reason to support more than one OVOS generation from the same codebase:

- **Distro-packaged older cores.** raspOVOS images, Debian/Arch packages, or other
  fixed snapshots that lag behind the `testing` channel (see
  [Release Channels](release-channels.md)) and cannot be bumped on demand.
- **A fleet you do not fully control.** [HiveMind](https://jarbashivemind.github.io/HiveMind-community-docs/) satellites, community devices, or any
  install base where you cannot force every node to upgrade together.
- **A published plugin with many downstream users.** A wake word or TTS plugin on PyPI
  gets installed against whatever core each user already runs. Breaking one generation
  to support another has a real cost you do not pay if you just track latest.

If none of these apply, track the current `dev` API and let your dependency floor do
the work described in [Dependency-floor discipline](#dependency-floor-discipline)
below.

## The four sanctioned techniques

### a. Import-location fallback

Use this when a symbol moved between packages or between modules inside the same
package, and both the old and new location can be imported side by side without
conflict. Try the new path first, fall back to the old one on `ImportError`.

`ovos-workshop` `5.0.0` moved `converse()` off `OVOSSkill` and into its own
base class, `ConversationalSkill`. Before `5.0.0`, a skill overrode `converse()` directly on
`OVOSSkill`. From `5.0.0` on, the skill must subclass that base class or the override is
silently never called by the pipeline (`ovos-workshop` `f725f5e`). See
[Migrating to ovos-workshop 7.0.0](migration-workshop-7.md).

```python
from ovos_workshop.skills import OVOSSkill

try:
    # ConversationalSkill already extends OVOSSkill; listing both bases in
    # (OVOSSkill, ConversationalSkill) order raises an MRO TypeError
    from ovos_workshop.skills.converse import ConversationalSkill
    _BASES = (ConversationalSkill,)
except ImportError:
    # pre-5.0.0: converse() lived directly on OVOSSkill, no such base class exists
    _BASES = (OVOSSkill,)


class MySkill(*_BASES):
    def can_converse(self, message) -> bool:
        # never called before 5.0.0
        return True

    def can_answer(self, message) -> bool:
        # ovos-workshop 5.0.1 to 7.0.0 call this name
        return self.can_converse(message)

    def converse(self, message=None):
        ...
```

The same pattern applies to [`ovos-utils`](https://github.com/OpenVoiceOS/ovos-utils) `0.1.0` (`3a77617`),
which deleted many helpers that had accumulated in `ovos_utils` since the
Mycroft era. For example `get_mycroft_bus`/`wait_for_reply` moved to
`ovos_bus_client.util`:

```python
try:
    from ovos_bus_client.util import get_mycroft_bus, wait_for_reply
except ImportError:
    # pre-0.1.0: helpers still lived in ovos_utils
    from ovos_utils.messagebus import get_mycroft_bus, wait_for_reply
```

See [Migrating to ovos-utils 0.1](migration-ovos-utils-0-1.md).

### b. Version-gated behavior

Use this when the two generations cannot both exist as importable symbols at once, for
example a renamed method on the same class, or a whole class that got deleted rather
than moved. Every OVOS package ships a `version.py` module with integer constants
(`VERSION_MAJOR`, `VERSION_MINOR`, `VERSION_BUILD`, `VERSION_ALPHA`) between
`START_VERSION_BLOCK`/`END_VERSION_BLOCK` markers. Import the constants from the
package that owns the break and branch on them. This needs no extra dependency and no
string parsing.

`ConversationalSkill.can_answer` was renamed to `can_converse` in `ovos-workshop`
`7.0.0` (`1fdd532`). The converse ping handler calls the new name from `7.0.1`, so
releases `5.0.1` to `7.0.0` need `can_answer`. Define both names and delegate one to
the other:

```python
from ovos_workshop import version
from ovos_workshop.skills.converse import ConversationalSkill


class MySkill(ConversationalSkill):
    def can_converse(self, message) -> bool:
        return True

    def converse(self, message):
        ...

    if (version.VERSION_MAJOR, version.VERSION_MINOR, version.VERSION_BUILD) < (7, 0, 1):
        # ovos-workshop 5.0.1 to 7.0.0 call this method can_answer
        def can_answer(self, message) -> bool:
            return self.can_converse(message)
```

Compare the whole tuple when a break lands in a minor or build release. A comparison of
`VERSION_MAJOR` alone is enough only for a break at a major release.

A deleted class does not always need a gate. The `CommonQuerySkill` class is not in
`ovos-workshop` from `8.0.4a4` (`6382d0a`). The `@common_query` decorator
(`ovos_workshop.decorators.common_query`) exists from `3.3.0`. A plain `OVOSSkill` with
the decorator works on `3.3.0` and on every later release, so you need no shim. Declare
`ovos-workshop>=3.3.0`. The handler returns `(answer, confidence)` or `None`. The skill
drops an answer with a confidence below `0.5`. See [Common Query](common-query.md).

!!! warning "Alpha channel only"
    The removal of `CommonQuerySkill` is in prereleases. Stable `ovos-workshop` `8.0.0`
    ships the class.

```python
from ovos_workshop.decorators import common_query
from ovos_workshop.skills import OVOSSkill


class MySkill(OVOSSkill):
    @common_query()
    def answer_common_query(self, utterance, lang):
        return "The answer.", 0.8
```

### c. Signature both-ways compat for plugin authors

Use this when a plugin template method's argument list changed. Give the parameter a
default so the same method body satisfies both the old caller, which passes an
argument, and the new caller, which calls with none.

`ovos-plugin-manager` `1.0.0` (`ce1c97b`) changed the `HotWordEngine` contract:
`found_wake_word(frame_data)` became `found_wake_word()`, and the audio goes in through
`update(chunk)`. [`ovos-dinkum-listener`](https://github.com/OpenVoiceOS/ovos-dinkum-listener)
changed its call in `0.4.1` (`b2322ee`).
[`mycroft-classic-listener`](https://github.com/OpenVoiceOS/mycroft-classic-listener)
(`19d9961`) and [`ovos-simple-listener`](https://github.com/OpenVoiceOS/ovos-simple-listener)
(`34e2219`) changed their wake word call when they raised the floor to
`ovos-plugin-manager>=2.1.1`. A plugin that expects one positional argument gets zero
arguments from these calls and raises `TypeError`. See
[Migrating Wake-word Plugins to the Split HotWordEngine Contract](migration-opm-2.md).

!!! warning "Alpha channel only"
    The `mycroft-classic-listener` change is in prereleases. Stable
    `mycroft-classic-listener` `0.1.0` passes the audio buffer.

```python
from ovos_plugin_manager.templates.hotwords import HotWordEngine


class MyWakeWordPlugin(HotWordEngine):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._buffer = bytearray()

    def update(self, chunk: bytes) -> None:
        # keep the last 3 seconds of 16 kHz, 16-bit mono audio
        self._buffer.extend(chunk)
        del self._buffer[:-96000]

    def found_wake_word(self, audio_data=None) -> bool:
        # with no argument, use the audio that came through update()
        # older listeners pass one chunk or their own audio buffer
        # use the longer of that audio and the audio from update()
        audio = bytes(self._buffer)
        if audio_data is not None and len(audio_data) > len(audio):
            audio = audio_data
        detected = self._detect(audio)  # your model
        if detected:
            self.reset()
        return detected

    def reset(self) -> None:
        self._buffer.clear()
```

### d. Config/data both-ways compat

Use this when a config key or data-file schema was renamed and you cannot control
whether every consumer on your fleet has upgraded yet. Read (or accept) both the old
and the new key, preferring the new one.

[Persona files](personas.md) are the shipped example: solver-style handler lists use the key
`"solvers"`. [`ovos-persona`](https://github.com/OpenVoiceOS/ovos-persona) also reads
`"handlers"`, so one persona JSON can carry both keys and work across a mixed fleet during
migration (see
[Agent Plugin Walkthroughs and Migration](agent-plugin-walkthroughs.md#migrating-a-solver-plugin-to-an-agent-engine)):

!!! warning "Alpha channel only"
    The `handlers` key is in `ovos-persona` prereleases from `0.8.0a1`. Stable
    `ovos-persona` `0.7.1` reads only `solvers`.

```json
{
  "name": "MixedPersona",
  "handlers": ["my-new-chat-engine"],
  "solvers": ["ovos-solver-failure-plugin"]
}
```

`ovos-persona` does not merge the two keys. When `handlers` is not empty, it ignores
`solvers`. In the example, a release that reads `handlers` loads only
`my-new-chat-engine`. A release that does not read `handlers` loads only the plugin in
`solvers`. Put each fallback that the first release needs into `handlers`.

If you write code that loads persona files yourself, use the same order:

```python
handlers = persona_cfg.get("handlers") or persona_cfg.get("solvers") or []
```

The OCP-to-[`ovos-media`](ovos-media.md) config split is the same pattern at the deployer-config level.
[`ovos-media`](https://github.com/OpenVoiceOS/ovos-media) `89a50c0` renamed the config root key `OCP` to `media`.
It also replaced `disable_mpris` with `enable_mpris`, which has the opposite polarity.
From `ovos-media` `2.4.0a2`, MPRIS is on unless `enable_mpris` is `false`. From
`0.0.1a20` to `2.4.0a1`, `ovos-media` starts MPRIS only when `enable_mpris` is `true`, so
set the key on a mixed fleet. See [Migrating from OCP to ovos-media](migration-ocp-to-media.md).
Reading both root keys keeps a shared `mycroft.conf` working across mixed-version devices:

!!! warning "Alpha channel only"
    Every `ovos-media` release is a prerelease. No stable release of `ovos-media` exists.

```python
media_cfg = config.get("media", config.get("OCP", {}))
enable_mpris = media_cfg.get("enable_mpris", not media_cfg.get("disable_mpris", False))
```

## Dependency-floor discipline

Every technique above adds branches you must test and maintain. Before reaching for
one, ask whether a `pyproject.toml` floor or cap is the honest alternative. OVOS
follows a deprecate-then-drop lifecycle almost everywhere (see [How OVOS versions
break](updating-from-older-ovos.md#how-ovos-versions-break)): active, then deprecated
but functional with a warning, then dropped. If the break you are worried about is
still in its deprecated-but-functional phase, you often do not need a shim at all,
just a floor that excludes the versions before the replacement existed:

```toml
[project]
dependencies = [
    "ovos-workshop>=7.0.1",   # ConversationalSkill with can_converse, no shim
    "ovos-plugin-manager>=1.0.0",  # found_wake_word() no-arg contract only
]
```

Shim when your users genuinely span both sides of a drop you cannot control (a distro
snapshot, a fleet you do not own). Pin a floor when you control your own install
target and would rather drop old-version support than carry branches forever. A floor
is also the only choice when no technique above can work. One example is code that needs
a feature that older releases do not have and that has no substitute.

## Testing across versions

Test every branch you ship, not just the current one. A compat shim with no test for
its old-version branch is dead code with a false sense of safety.

The manual's [constraints files](release-channels.md#choosing-a-release-channel)
pattern gives you a ready-made CI matrix, with one cell for each release channel. The
files come from [`ovos-releases`](https://github.com/OpenVoiceOS/ovos-releases). Install
against the `alpha` constraints, with prereleases allowed, for the newest releases.
Install against `testing` and `stable` for older releases. These two files cap some
packages, for example `ovos-workshop`. Remove a cell when its cap is below a floor that
your package declares.

```yaml
# .github/workflows/test-compat.yml
name: Compat matrix
on: [push, pull_request]
jobs:
  test:
    strategy:
      matrix:
        include:
          - name: alpha
            constraints: https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-alpha.txt
            flags: --prerelease=allow
          - name: testing
            constraints: https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-testing.txt
          - name: stable
            constraints: https://raw.githubusercontent.com/OpenVoiceOS/ovos-releases/refs/heads/main/constraints-stable.txt
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
        with:
          python-version: "3.11"
          activate-environment: true
      - name: Install (${{ matrix.name }})
        run: uv pip install ".[test]" ${{ matrix.flags }} -c "${{ matrix.constraints }}"
      - name: Run tests
        run: pytest test/
```

A channel cell tests only the releases that the channel resolves to. To test the branch
for one old release, install that release with an explicit pin, for example
`ovos-workshop==7.0.0`.

Write one test per branch of every compat shim: one that asserts the new-path
behavior when the modern symbol is importable, and one that asserts the fallback
fires correctly when it is patched out or the modern symbol is absent. A shim that
only ever runs its new-path branch in CI has never actually tested the old-version
support it claims to offer.

## When NOT to do this

Some breaks are not shimmable, and trying anyway produces code that looks safe and
is not.

**Wire behavior scheduled for removal.** The
[`ovos-bus-client`](https://github.com/OpenVoiceOS/ovos-bus-client) legacy-topic namespace
bridge (`modernize`/`emit_legacy`, both default ON from `e25ab12`) is scheduled for
deletion. **Upcoming**: after the deletion, `MessageBusClient` speaks OVOS-MSG-1 spec
topics only. Setting `emit_legacy` or `modernize` to true in the environment or in the
`websocket` config then raises `RuntimeError`.

!!! warning "Alpha channel only"
    The bridge is in `ovos-bus-client` prereleases. Stable `ovos-bus-client` `1.5.0` has no
    bridge.

The bridge re-dispatches incoming messages on the **receive** side, and since bus-client
2.8.3a1 a canonical emit of any mapped topic also puts a real, marked legacy twin frame on the
wire by default. From 2.8.4a1 you can opt out: set `OVOS_BUS_WIRE_LEGACY_TWINS` or
`websocket.wire_legacy_twins` to `false`.
One canonical `emit()` is therefore **two** websocket messages on current defaults. See [Bus
Namespace Migration](bus-namespace-migration.md) and size bus traffic accordingly.

There will be no client-side shim for this: migrate remote clients and
satellites to `ovos.*` spec topics while the bridge still covers both spellings. Do
not write new code that shims legacy topic names. See [The bus-client
legacy-topic dual-emit and its removal](migration-bus-dual-emit.md)
for the full migration path.

**Pre-fork mycroft-core.** The `MycroftSkill` compat metaclass that let classic
Mycroft skills load under OVOS was removed in `ovos-workshop` `2d684a1`. There is no
import-fallback or version gate that restores it, because the whole loading and
initialization model changed, and it is not only a symbol location. If you are still
carrying a skill written against `mycroft-core`, that is a port, not a compat shim. Follow [Migrating From Mycroft](migrating-from-mycroft.md) instead.

---
**Read next:** [Skill Design Best Practices](skill-best-practices.md)
**Related:** [Migrating from Mycroft](migrating-from-mycroft.md) · [Skill Metadata File](skill-json.md) · [Runtime Requirements in OVOS](skill-runtime-requirements.md) · [Maturity Scale](maturity.md)
