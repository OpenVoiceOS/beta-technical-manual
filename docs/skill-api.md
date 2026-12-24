# Skill API: Inter-Skill RPC

<!-- agent-hint
covers: SkillApi, the skill_api_method decorator, the public_api bus protocol and its limits
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/api.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skill_launcher.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/__init__.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py, OpenVoiceOS/ovos-core:ovos_core/__main__.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/client/client.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: decorators.md
-->

!!! abstract "In a nutshell"
    Skills usually work alone, but sometimes one skill needs to ask another for something, like a client asking a server. `SkillApi` is the bus-based remote procedure call (RPC) mechanism that makes this possible: a skill exposes chosen methods with `@skill_api_method`, and any other skill can call them through a `SkillApi` proxy object. For the base-class reference, see [OVOSSkill](ovos-skill.md).

`SkillApi` provides a [messagebus](bus-service.md)-based remote procedure call (RPC) mechanism. Methods decorated with `@skill_api_method` are exposed on the bus. Any other skill (or application) can call them by fetching a `SkillApi` proxy object.

**Source:** `ovos_workshop/skills/api.py`

---

## Overview

The bus message protocol for `SkillApi` has two phases:

1. **Discovery**: the caller emits `<skill_id>.public_api` on the bus. The target skill responds with a dict mapping method names to their bus message type and docstring.


2. **Call**: the caller emits a `Message` of the method's registered type with `{"args": [...], "kwargs": {...}}`. The target skill responds with `{"result": <return value>}`.

Arguments and return values must be JSON-serializable. Standard Python builtins (`str`, `int`, `list`, `dict`, `None`, `bool`) work. Custom classes are not supported.

---

## `@skill_api_method` Decorator

`skill_api_method`, defined in `ovos_workshop/decorators/__init__.py`

Tag a skill method as part of the public API. The decorator sets `func.api_method = True`.

The skill method `bind()` finds all methods with this attribute. It registers a bus listener for each one at `<skill_id>.<method_name>`. `OVOSSkill.__init__()` calls `bind()` before `initialize()` when it receives `bus` and `skill_id`, as it does under the skill loader. The methods are thus on the bus before `super().__init__()` returns. A call can arrive before the setup code that follows `super().__init__()` is complete. The discovery listener at `<skill_id>.public_api` registers only when the skill has one or more API methods.

```python
from ovos_workshop.decorators import skill_api_method
from ovos_workshop.skills.ovos import OVOSSkill

class MySkill(OVOSSkill):

    @skill_api_method
    def get_temperature(self, city: str) -> float:
        """Return the current temperature for the given city."""
        return self._fetch_temperature(city)

```

---

## `SkillApi` Class

`SkillApi`, defined in `ovos_workshop/skills/api.py`

### Setup

`SkillApi.get()` needs a bus client in `SkillApi.bus`. Under [`ovos-core`](https://github.com/OpenVoiceOS/ovos-core), the [`SkillManager`](skill-manager.md) calls `SkillApi.connect_bus` when `enable_skill_api` is set (see [the enable flags](core.md#subsystem-enable-flags)). This is the default for the `ovos-core` command. A skill that runs under this default does not need to call `connect_bus`.

With `--disable-skill-api`, `ovos-core` does not call `connect_bus`. Then `SkillApi.get()` in that process raises `RuntimeError`, unless the code calls `connect_bus` itself. The flag does not remove the listeners. Each skill with API methods still answers `<skill_id>.public_api` and its method messages.

A standalone host, for example a script or a skill that runs outside `ovos-core`, must register the bus client once before it calls `SkillApi.get()`:

```python
from ovos_workshop.skills.api import SkillApi

SkillApi.connect_bus(bus)

```

### `SkillApi.get(skill, api_timeout=3)`

Fetches the public API for the given skill and returns a proxy object.

| Parameter | Description |
|---|---|
| `skill` | The `skill_id` of the target skill |
| `api_timeout` | Seconds to wait for each remote method call (default `3`) |

Returns `None` if the skill is not running or exposes no API methods. Raises `RuntimeError` if `SkillApi.bus` has not been set.

The proxy object has one attribute per exposed method. Calling `proxy.method_name(*args, **kwargs)` emits the corresponding bus message and returns the `result` field of the response. Returns `None` on timeout.

---

## Bus Message Protocol

### Discovery

**Request:** `<skill_id>.public_api` (no data)

**Response:** `<skill_id>.public_api.response` (`message.response()`) with data:

```json
{
  "get_temperature": {
    "help": "Return the current temperature for the given city.",
    "type": "my-weather-skill.author.get_temperature"
  }
}

```

### Method Call

**Request:** `my-weather-skill.author.get_temperature` with data:

```json
{"args": ["London"], "kwargs": {}}

```

Send both `args` and `kwargs`, even when one is empty. The server sends no reply to a request that does not have both keys.

**Response:** `my-weather-skill.author.get_temperature.response` (`message.response()`) with data:

```json
{"result": 18.5}

```

---

## Full Example

### Exposing methods (server skill)

```python
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.decorators import skill_api_method


class WeatherSkill(OVOSSkill):

    @skill_api_method
    def get_temperature(self, city: str) -> float:
        """Return the current temperature in Celsius for the given city."""
        # … real implementation …
        return 18.5

    @skill_api_method
    def get_forecast(self, city: str, days: int = 3) -> list:
        """Return a weather forecast list for the given city."""
        return [{"day": i, "condition": "sunny"} for i in range(days)]

```

### Calling methods (client skill)

```python
from ovos_workshop.skills.ovos import OVOSSkill
from ovos_workshop.skills.api import SkillApi


class MyClientSkill(OVOSSkill):

    def handle_ask_weather(self, message):
        weather_api = SkillApi.get("my-weather-skill.author")
        if weather_api is None:
            self.speak("Weather skill is not available.")
            return

        temp = weather_api.get_temperature("London")
        if temp is None:
            self.speak("No response from weather skill.")
            return

        self.speak(f"It is {temp} degrees in London.")

```

---

## Limitations

- Arguments and return values must be JSON-serializable. A tuple arrives as a list.


- An argument that is not serializable raises an exception in the caller.


- A return value that is not serializable stops the reply. The caller receives `None` after `api_timeout` seconds.


- A reply is matched to a call only by its message type, `<skill_id>.<method_name>.response`. There is no request id. When two callers call the same method at the same time, a caller can receive the result of the other call.


- The target skill must be running when `SkillApi.get()` is called. It emits a live bus message.


- Discovery in `SkillApi.get()` waits up to 3 seconds (the bus default) for a reply. `api_timeout` does not change this limit.


- Method calls time out after `api_timeout` seconds (default `3`). The caller receives `None` on timeout.


- A reply that has no `result` field gives `None`.


- When the server method raises an exception, the server sends no reply. The caller waits for `api_timeout` seconds and receives `None`.


- `SkillApi.get()` returns `None` (not an exception) if the target skill is absent or unresponsive.

To know when a skill is available, listen for `mycroft.skills.loaded`. The skill loader emits it after it loads a skill. The data holds `path`, `id` (the `skill_id`), and `name`.

!!! warning "Alpha channel only"
    A prerelease `ovos-workshop` also sends `ovos.skill.loaded`, with the data `{"skill_id": ..., "capabilities": ...}`. A load sends it two times. The skill emits it when it is ready. Then the skill loader emits it again, after `mycroft.skills.loaded`. The handler must accept the repeat.

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Skill Classes](skill-classes.md)
**Related:** [OVOSSkill](ovos-skill.md) · [Decorators](decorators.md) · [ovos-workshop Documentation](workshop-overview.md) · [Session Aware Skills](session.md) · [Bus events](bus-events.md)
