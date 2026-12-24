# Writing a Transformer Plugin

<!-- agent-hint
covers: writing a transformer plugin
source: OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/transformers.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/transformer_services.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/utils/__init__.py, OpenVoiceOS/ovos-core:ovos_core/transformers.py, OpenVoiceOS/ovos-audio:ovos_audio/transformers.py, OpenVoiceOS/ovos-dinkum-listener:ovos_dinkum_listener/transformers.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/transformer-plugin-development.md
see: transformer-plugins.md
-->

!!! abstract "In a nutshell"
    This tutorial builds your own transformer plugin: how to inherit from
    the right base class, register the entry point, package it, and test it. Looking for a
    plugin to use instead of writing one? Go to [Transformer Plugins](transformer-plugins.md).

## Creating a Plugin

1.  **Inherit** from the base class for your transformer type. All seven live in
    `ovos_plugin_manager.templates.transformers`, in
    [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager).

    !!! warning "Alpha channel only"
        `TypedSlotsTransformer` is not in a stable release. See
        [Package and publish](#package-and-publish) for the versions that it needs.

    | Base class | Stage | Entry-point group |
    |---|---|---|
    | [`UtteranceTransformer`](utterance-transformers.md) | text, before intent matching | `opm.transformer.text` |
    | [`MetadataTransformer`](transformer-plugins.md#3-metadata-transformers) | message context, before intent matching | `opm.transformer.metadata` |
    | [`IntentTransformer`](intent-transformers.md) | after a match, before the handler runs | `opm.transformer.intent` |
    | [`DialogTransformer`](dialog-transformers.md) | spoken text, before TTS | `opm.transformer.dialog` |
    | [`TTSTransformer`](tts-transformers.md) | synthesized audio, after TTS | `opm.transformer.tts` |
    | [`AudioTransformer`](audio-transformers.md) | captured audio, before STT | `opm.transformer.audio` |
    | `TypedSlotsTransformer` | [typed-slot](intents-padatious.md#typed-slots) spans, before the first matcher | `opm.transformer.typed_slots` |

    Every one of them takes `__init__(self, name, priority=50, config=None)`, and **`name` is
    a required positional argument**. Pass your plugin's name as the default, because that
    name is also the key the base class reads your settings under in `mycroft.conf`.
    The loader does not pass `name`, so a plugin without this default does not load.

    ```python
    from ovos_plugin_manager.templates.transformers import UtteranceTransformer


    class MyCustomTransformer(UtteranceTransformer):
        def __init__(self, name="my-custom-transformer", priority=50, config=None):
            super().__init__(name, priority, config)

        def transform(self, utterances, context=None):
            return [u.lower() for u in utterances], {}
    ```

2.  **Implement** the `transform` method. The signature and the return value depend on the type:

    | Base class | Method | Returns |
    |---|---|---|
    | `UtteranceTransformer` | `transform(utterances, context=None)` | `(utterances, extra_context)`. Return `{}` if you add no context. |
    | `MetadataTransformer` | `transform(context=None)` | A context dict. |
    | `IntentTransformer` | `transform(intent)` | The `IntentHandlerMatch`. Do not change `match_type` or `skill_id`. |
    | `DialogTransformer` | `transform(dialog, context=None)` | `(dialog, context)` |
    | `TTSTransformer` | `transform(wav_file, context=None)` | `(wav_file, context)` |
    | `AudioTransformer` | `transform(audio_data)` | `(audio_data, extra_context)` |
    | `TypedSlotsTransformer` | `transform(utterances, declared_types, session)` | A dict that maps each type name to a list of `{"span", "surface", "value"}` entries. |

    For dialog and TTS transformers, the returned context replaces the message context. Return
    the context that you received, with your changes. If you return `{}`, you erase the message
    context.

    An audio transformer can also override the hooks `on_audio`, `on_hotword`, `on_speech` and
    `on_speech_end`. Each hook takes audio bytes and returns audio bytes. `transform` receives
    the audio that `on_speech_end` returns.

    !!! note "Bus, setup and shutdown"
        `self.bus` is `None` in `__init__`. The runner calls `bind(bus)` after it creates the
        plugin, but only when it has a message bus. To subscribe to bus messages, override `bind`,
        call `super().bind(bus)`, then use `self.bus`. No runner calls `initialize()`, so put setup
        code in `__init__`.

        With the stable `ovos-core` 2.1.1, utterance and metadata transformers get no `bind`
        call, so their `self.bus` stays `None`.

        To release resources, define a `shutdown()` method. `ovos-core` calls it only for
        utterance and metadata transformers. `ovos-audio` and `ovos-dinkum-listener` do not
        call it.

    !!! warning "Alpha channel only"
        `ovos-core` 2.5.5a2 or later calls `bind` for every transformer type that it runs.

        `ovos-tts-server`, `ovos-stt-http-server` and `hivemind-core` run transformers without a
        message bus, so `self.bus` stays `None` there.

3.  **Register** the entry point in your `pyproject.toml`, using the group for your transformer type (here, an utterance transformer):

```toml
[project.entry-points."opm.transformer.text"]
my-custom-transformer = "my_transformer_package:MyCustomTransformer"

```

!!! note "The optional config-discovery entry point"
    Like TTS and STT plugins, a transformer can register a second entry point that exposes
    sample configurations for UI discovery. `PluginConfigTypes` defines one for every
    transformer type: append `.config` to the group, so `opm.transformer.text.config`,
    `opm.transformer.audio.config`, and so on.

    ```toml
    [project.entry-points."opm.transformer.text.config"]
    "my-custom-transformer.config" = "my_transformer_package:MY_CONFIGS"
    ```

    The entry-point **name** needs the `.config` suffix too. Put the name in quotes, because
    TOML reads an unquoted dot as a nested table. The target must be a plain
    dict — see [Plugin Manager: Expose language
    configurations](plugin-manager.md#4-expose-language-configurations-optional). This is
    optional; add it once the plugin has settings worth advertising.

---

## Package and publish

1. **Pin the dependency version.** Put a floor on `ovos-plugin-manager` in `pyproject.toml`
   at the release that has the template you use. All templates except `TypedSlotsTransformer`
   are in the stable release 2.2.0, so `ovos-plugin-manager>=2.2.0` is enough for them. The
   stable `ovos-core`, `ovos-audio` and `ovos-dinkum-listener` require a version below 3.0.0.

    !!! warning "Alpha channel only"
        `TypedSlotsTransformer` needs `ovos-plugin-manager>=2.12.0a1`, and `ovos-core` 3.3.0a1
        or later runs that stage. An intent transformer that reads `intent.lang` needs
        `ovos-plugin-manager>=3.2.0a1`. The stable OVOS services do not accept that version.

        ```bash
        pip install -U --pre "ovos-plugin-manager>=2.12.0a1"
        ```

2. **Install for local development.** Run `pip install -e .` from the plugin's own repository.
   See [OVOS Plugin Manager: Install and verify](plugin-manager.md#3-install-and-verify) for the
   check that confirms the plugin is discoverable.

3. **Publish to PyPI.** Users can then install the plugin by name. The
   [Plugin Arena](plugin-arena.md) has no transformer league. An intent competitor can name an
   intent transformer in the `intent_transformers` section of its config. That transformer must
   be on PyPI. See
   [TTS Plugins: Package and publish](tts-plugin-development.md#package-and-publish) for the shared steps.

## Test your plugin locally

Instantiate the class directly and call `transform()` on it:

```python
from my_transformer_package import MyCustomTransformer

transformer = MyCustomTransformer()
utterances, context = transformer.transform(["HELLO WORLD"])
assert utterances == ["hello world"]
```

The constructor above works only because the example gives `name` a default. Without one,
`MyCustomTransformer()` raises a `TypeError` for the missing argument `name` — the base class
does not supply it.

Turn that into a pytest test that checks both return values:

```python
from my_transformer_package import MyCustomTransformer

def test_transform_lowercases_utterances():
    transformer = MyCustomTransformer()
    utterances, context = transformer.transform(["HELLO WORLD"], context={})
    assert utterances == ["hello world"]
    assert isinstance(context, dict)
```

To exercise the plugin inside a full OVOS install, run `pip install -e .` in the virtual
environment or container of the service that runs its stage:

- `ovos-core`: utterance, metadata, intent and typed-slot transformers
- `ovos-dinkum-listener`: audio transformers
- `ovos-audio`: dialog and TTS transformers

Then add the entry-point name under the matching section of `mycroft.conf`, for example
`"utterance_transformers": {"my-custom-transformer": {}}`. Restart that service.

The key in this section is the entry-point name from `pyproject.toml`, not the class name. Use
the same string as the default `name` in `__init__`. The stable `ovos-dinkum-listener` 0.5.0
loads only the plugins that have a block in `listener.audio_transformers`. The plugins read their
settings from the top-level `audio_transformers` section. With this release, put the block in both
sections. See [Audio Transformers](audio-transformers.md#configuration).

---
**Read next:** [Transformer Plugins](transformer-plugins.md)
**Related:** [Utterance Transformers](utterance-transformers.md) · [Plugin Manager](plugin-manager.md) · [Plugin Arena](plugin-arena.md)
