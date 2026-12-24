# Calling an external API safely: timeouts, spoken errors, and a cache

<!-- agent-hint
covers: timeouts, spoken errors and a cache around an external API
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-utils:ovos_utils/process_utils.py, OpenVoiceOS/ovos-core:ovos_core/skill_manager.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/recipe-safe-api-call.md
see: skill-cookbook.md
-->

!!! abstract "In a nutshell"
    You build an [`OVOSSkill`](https://github.com/OpenVoiceOS/ovos-workshop) that calls a remote HTTP API, using a request timeout against a dead endpoint, a spoken-error fallback, and a [`file_system`](skill-filesystem.md) cache.

**When you'd want this:** a skill answers "what's the exchange rate" or similar by hitting a remote HTTP API. It must not wait without a limit for an endpoint that does not answer. It must fail with a spoken sentence instead of a traceback.

!!! note
    This recipe also shows `runtime_requirements`, the declaration a skill uses to state what
    connectivity it needs. See [Runtime Requirements](skill-runtime-requirements.md) for how
    the loader uses it. A skill does not need it for the timeout/cache/spoken-error
    pattern below, which works regardless.

```python
import json
import time

import requests
from ovos_utils import classproperty
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.skills import OVOSSkill
from ovos_workshop.decorators import intent_handler

API_URL = "https://api.example.com/rate"
CACHE_TTL = 3600  # seconds


class ExchangeRateSkill(OVOSSkill):

    @classproperty
    def runtime_requirements(self):
        # declares that this skill needs a live network connection.
                        # a stable ovos-core waits for the connection before it loads the skill.
        return RuntimeRequirements(
            network_before_load=True,
            internet_before_load=True,
            requires_internet=True,
            requires_network=True,
            no_internet_fallback=False,
            no_network_fallback=False,
        )

    def _cache_path(self):
        return self.file_system.path + "/rate_cache.json"

    def _read_cache(self):
        try:
            with open(self._cache_path()) as f:
                data = json.load(f)
            if time.time() - data["fetched_at"] < CACHE_TTL:
                return data["rate"]
        except (FileNotFoundError, KeyError, json.JSONDecodeError):
            pass
        return None

    def _write_cache(self, rate):
        with open(self._cache_path(), "w") as f:
            json.dump({"rate": rate, "fetched_at": time.time()}, f)

    def _fetch_rate(self):
        cached = self._read_cache()
        if cached is not None:
            return cached
        try:
            resp = requests.get(API_URL, timeout=5)
            resp.raise_for_status()
            rate = resp.json()["rate"]
        except requests.exceptions.Timeout:
            self.speak_dialog("api_timeout")
            return None
        except requests.exceptions.RequestException as e:
            self.log.warning(f"exchange rate API call failed: {e}")
            self.speak_dialog("api_error")
            return None
        self._write_cache(rate)
        return rate

    @intent_handler("exchange_rate.intent")
    def handle_exchange_rate(self, message):
        rate = self._fetch_rate()
        if rate is not None:
            self.speak_dialog("exchange_rate", {"rate": rate})
```

### Locale files

Put these files in the folder of the skill module. Without the `.intent` file, the intent is not
registered. Without a `.dialog` file, the device speaks the name of the dialog. See
[Resource Files](resource-files.md).

`locale/en-us/intents/exchange_rate.intent`:

```text
what is the exchange rate
how much is the exchange rate
```

`locale/en-us/dialog/exchange_rate.dialog`:

```text
The exchange rate is {rate}
```

`locale/en-us/dialog/api_timeout.dialog`:

```text
The exchange rate service took too long to answer
```

`locale/en-us/dialog/api_error.dialog`:

```text
I could not get the exchange rate
```

### Moving parts

- `runtime_requirements` (a `@classproperty` you override, returning `RuntimeRequirements(...)`) declares what a skill needs at load time. A stable `ovos-core` always waits for the connection that the `*_before_load` flags ask for before it loads the skill. See [Runtime Requirements](skill-runtime-requirements.md).

    !!! warning "Alpha channel only"
        A prerelease `ovos-core` waits only when `skills.use_deferred_loading` is `true` in `mycroft.conf`. With the default configuration, it loads all skills at startup.

- Always pass `timeout=` to `requests.get`/`.post`. An OVOS skill runs on the shared bus-handling thread pool, and a hung HTTP call can stall other skill callbacks. The `timeout` value limits the time to connect and each wait for data from the server. It does not limit the total time of the request. A server that sends a few bytes at a time keeps the call open.
- `self.file_system` (a `FileSystemAccess`, exposing `.path`) is a writable, skill-private directory distinct from `settings.json`. It is the right place for a response cache, downloaded assets, or anything larger than a few settings keys.
- Wrap the network call narrowly (`requests.exceptions.Timeout` / `.RequestException`) so a real bug elsewhere in the handler still raises normally instead of being swallowed by a broad `except Exception`.

---
**Read next:** [Skill Cookbook](skill-cookbook.md)
**Related:** [Skill Filesystem](skill-filesystem.md) · [Runtime Requirements](skill-runtime-requirements.md) · [Control an external device (MQTT)](recipe-mqtt-device-control.md) · [Skill Settings](skill-settings.md)
