# Writing an OCP Stream Extractor Plugin

<!-- agent-hint
covers: writing an OCP stream extractor plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/ocp.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/ocp.py, OpenVoiceOS/ovos-media:ovos_media/player/streams.py, OpenVoiceOS/ovos-audio:ovos_audio/audio.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/ocp-plugin-development.md
see: ocp-skills.md
-->

!!! abstract "In a nutshell"
    A tutorial for building your own OCP stream extractor: the
    `OCPStreamExtractor` base class, its abstract methods, the entry point that makes a
    plugin installable, and how to test it. Looking for a plugin to use instead of writing
    one? Go to [OCP Plugins Reference](ocp-plugins.md).

A stream extractor takes a URI that a
[MediaProvider plugin](ocp-pipeline.md#mediaprovider-plugins), an [OCP skill](ocp-skills.md)
or another extractor produced. It turns that URI into the directly playable URI that OCP
hands to a media backend. Subclass
[`ovos_plugin_manager.templates.ocp.OCPStreamExtractor`](https://github.com/OpenVoiceOS/ovos-plugin-manager/blob/dev/ovos_plugin_manager/templates/ocp.py)
and register it under the `opm.ocp.extractor` entry-point group (`.config` group:
`opm.ocp.extractor.config`).

!!! warning "Alpha channel only"
    The `MediaProvider` plugin type is in the prerelease channel. A stable install does not
    have it.

## Abstract methods

You must implement `extract_stream`. `supported_seis` has the default `[]`. The base class
does not use `ABCMeta`, so Python creates a subclass that has no `extract_stream`. A call to
that method raises `NotImplementedError`.

```python
from typing import List, Optional

from ovos_utils import classproperty
from ovos_plugin_manager.templates.ocp import OCPStreamExtractor


class MyExtractor(OCPStreamExtractor):

    def __init__(self, ocp_settings: Optional[dict] = None):
        super().__init__(ocp_settings)

    @classproperty
    def supported_seis(cls) -> List[str]:
        """Stream Extractor Ids (SEIs) this plugin handles.

        A result URI of the form "{sei}//{uri}" is routed to this extractor
        regardless of what the rest of the URI looks like.
        """
        return ["myservice"]

    def extract_stream(self, uri: str, video: bool = True) -> Optional[dict]:
        """Resolve uri to playable-stream metadata.

        Called with the full raw uri, "{sei}//{id}" prefix included when routed
        via supported_seis. Return None if uri cannot be resolved.
        """
```

`StreamHandler` creates each extractor with no arguments, so `self.ocp_settings` is an empty
dict at runtime. Only code that constructs the class itself, such as a unit test, can pass
settings. `StreamHandler` also does not read the `opm.ocp.extractor.config` group. If your
plugin needs options, read them in the plugin with `ovos_config.Configuration()`.

!!! warning "Return a metadata dict, not a bare string"
    The base class in `ovos-plugin-manager` still type-hints `-> Optional[str]`, but the
    real consumers (`StreamHandler.extract_stream` and the OCP media layer) call `.get()`
    and `.items()` on the return value: return a **dict** with at least a `"uri"` key (plus
    any metadata such as `title` or `image`). For a working example, see
    [ovos-ocp-bandcamp-plugin](https://github.com/OpenVoiceOS/ovos-ocp-bandcamp-plugin),
    which returns a dict. The [OCP Plugins Reference](ocp-plugins.md) lists more extractors.
    A bare string passes a direct unit test and then raises
    `AttributeError` the first time OCP routes a URI through your plugin.

`video` is `True` when the caller wants a video stream. The classic `ovos-audio` service
always passes `video=False`, and it uses only `uri` from the dict. The OCP player copies a
key only when its media entry has an attribute of that name, such as a field of `MediaEntry`
(see `ovos_utils.ocp`). It drops unknown keys. It always replaces `uri`. It fills another
field only when that field is empty.

`validate_uri(uri)` is implemented by the base class: it returns `True` when `uri`
starts with `"{sei}//"` for one of `supported_seis`. Override it too if your plugin
should also claim *bare* URLs it recognizes without the `sei//` prefix (the pattern
[ovos-ocp-bandcamp-plugin](ocp-plugins.md#ovos-ocp-bandcamp-plugin) uses for any URL containing
`bandcamp.`). After the SEI step, `StreamHandler` calls `validate_uri` on the extractors, and a
match there replaces the SEI result.

The base class has a `runtime_requirements` `classproperty`, which returns a
`RuntimeRequirements` from `ovos_utils.process_utils`. The default declares
`requires_internet=True, requires_network=True` with no fallback. `StreamHandler` does not
read it: it creates every installed extractor, with or without a network. Do not open a
connection in `__init__`, and handle a network failure inside `extract_stream`.

---

## Minimal complete example

**Project layout:**

```
ovos-ocp-myservice-plugin/
├── pyproject.toml
└── ovos_ocp_myservice_plugin/
    └── __init__.py
```

**`ovos_ocp_myservice_plugin/__init__.py`:**

```python
from typing import List, Optional

import requests

from ovos_utils import classproperty
from ovos_plugin_manager.templates.ocp import OCPStreamExtractor


class MyServiceExtractor(OCPStreamExtractor):

    @classproperty
    def supported_seis(cls) -> List[str]:
        return ["myservice"]

    def extract_stream(self, uri: str, video: bool = True) -> Optional[dict]:
        # uri arrives as "myservice//<id>"; strip the sei prefix ourselves
        track_id = uri.split("//", 1)[-1]
        try:
            resp = requests.get(f"https://api.myservice.example/track/{track_id}",
                                timeout=10)
        except requests.RequestException:
            return None
        if resp.ok:
            return {"uri": resp.json()["stream_url"]}
        return None
```

**`pyproject.toml`**:

```toml
[project]
name = "ovos-ocp-myservice-plugin"
version = "0.1.0"
dependencies = ["ovos-plugin-manager", "requests"]

[project.entry-points."opm.ocp.extractor"]
ovos-ocp-myservice-plugin = "ovos_ocp_myservice_plugin:MyServiceExtractor"
```

## Unit-testing without OVOS

The base class takes no bus and no OVOS services, so a unit test is a direct call:

```python
from ovos_ocp_myservice_plugin import MyServiceExtractor

extractor = MyServiceExtractor()
assert extractor.validate_uri("myservice//abc123")
assert not extractor.validate_uri("https://open.spotify.com/track/xyz")
stream = extractor.extract_stream("myservice//abc123")
assert stream and stream.get("uri", "").startswith("http")
```

## Verify discovery

After `pip install -e .`:

```python
from ovos_plugin_manager.ocp import find_ocp_plugins
print(find_ocp_plugins())
# {'ovos-ocp-myservice-plugin': <class 'ovos_ocp_myservice_plugin.MyServiceExtractor'>}
```

At runtime, `StreamHandler` (`ovos_plugin_manager.ocp.StreamHandler`) instantiates every
discovered extractor. It first sends a `{sei}//` URI to the extractor whose `supported_seis`
matches. Extractions can chain: if the resolved URI is itself `"{sei}//..."` for another
extractor, `StreamHandler` calls that one next.

`StreamHandler` then calls `validate_uri` on the extractors with the resulting URI, also
after a successful SEI step. When the first extractor that accepts the URI returns a result,
that result replaces the SEI result.

With the default `validate_uri`, an `extract_stream` that returns `None` for a `{sei}//` URI
runs a second time. `StreamHandler` then returns `{"uri": <the original URI>}`. If
`extract_stream` raises, `StreamHandler` catches the error and logs it.

!!! warning "Alpha channel only"
    [`ovos-media`](ovos-media.md) exists only as a prerelease. It rejects an unresolved
    `{sei}//` URI as an invalid stream.

    In the prerelease channel of `ovos-plugin-manager`, the error line holds the plugin name
    and the exception type. The traceback is in the debug log, without the exception message.

## Publish checklist

1. The class subclasses `OCPStreamExtractor` and implements `extract_stream(uri, video)`
   with that exact signature, returning `None` (not raising) when it cannot resolve.
2. `supported_seis` returns a stable, unique SEI list; the entry-point group is
   `opm.ocp.extractor`.
3. `extract_stream` handles both the `"{sei}//<id>"` form and, if `validate_uri` is
   overridden, the bare-URL form it claims.
4. `extract_stream` returns `None` when the network is not available, and `__init__` does
   not need a network.
5. Unit tests call `extract_stream` directly, with no OVOS services running.
6. `find_ocp_plugins()` discovers the installed plugin under the expected name.

---
**Read next:** [OCP Plugins Reference](ocp-plugins.md)
**Related:** [OCP Audio Plugin](ocp-audio-plugin.md) · [Media Playback Plugins](media-plugins.md) · [Plugin Manager](plugin-manager.md)
