# OCP Skills

<!-- agent-hint
covers: the MediaProvider plugins that replace OCP search skills, the OCP skill class for games, and the search-result and keyword reference for existing OCP skills
source: OpenVoiceOS/ovos-workshop:ovos_workshop/skills/common_play.py, OpenVoiceOS/ovos-workshop:ovos_workshop/decorators/ocp.py, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/game_skill.py, OpenVoiceOS/ovos-utils:ovos_utils/ocp.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/ocp.py, OpenVoiceOS/ovos-ocp-pipeline-plugin:ocp_pipeline/opm.py, OpenVoiceOS/ovos-plugin-manager:ovos_plugin_manager/templates/media_provider.py, OpenVoiceOS/ovos-media-provider-somafm:ovos_media_provider_somafm/__init__.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: ocp-pipeline.md
-->

!!! abstract "In a nutshell"
    OCP (OVOS Common Playback) is the part of OVOS that handles playing media, like music, podcasts, or radio. An OCP skill does not listen for "play X" itself. Instead it acts as a source of media.

    When someone asks to play something, OVOS asks every OCP skill "can you find this?" Each skill answers with whatever it can offer and how good a match it thinks it is. OVOS plays the best result. It works like asking several record shops for an album and going with whoever has the closest match. New terms are explained in the [Glossary](glossary.md).

    Just want to play music or radio? Install a MediaProvider plugin. See [What Can I Say? Music & Radio](skill-examples-media.md#music-radio). The rest of this page is for developers.

--8<-- "snippets/what-ocp-means.md"

!!! warning "Write a MediaProvider plugin, not an OCP skill"
    A catalog of external media (a station list, a podcast feed, a streaming service) is a
    **MediaProvider** plugin (`opm.media.provider`). The entry-point group is defined in
    [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager). The
    [OCP pipeline](ocp-pipeline.md#mediaprovider-plugins) loads such plugins **in-process**, calls
    `search()` on them directly, and merges their results with the results of OCP skills.

    Use an OCP skill only for a game, where the skill itself is the media: see
    [Games](#games-the-skill-is-the-media). Providers for eleven media sources, and the skills that they
    replace, are listed in
    [MediaProvider plugins replace OCP skills](ovos-media.md#mediaprovider-plugins-replace-ocp-skills).

!!! warning "Alpha channel only"
    MediaProvider plugins need `ovos-plugin-manager` 2.8.0a1 or later and
    `ovos-ocp-pipeline-plugin` 1.3.0a1 or later. A stable install loads no MediaProvider plugin.
    To install a provider, run:

    ```bash
    pip install --pre "ovos-ocp-pipeline-plugin>=1.3.0a1" ovos-media-provider-somafm
    ```

??? info "📐 Formal specification"
    OCP is specified by **[OVOS-OCP-1: OVOS Common Playback: the Virtual Media Player](https://github.com/OpenVoiceOS/architecture/blob/dev/ocp-1.md)** (a formal [architecture spec](architecture-specs.md)). The spec defines a single **per-session Virtual Media Player**. It is one arbitration point that owns the session's now-playing track, queue, and transport state. It is addressed over the `ovos.common_play.*` bus surface with an MPRIS-style control set (play / search / pause / resume / next / previous / seek / stop) and a five-axis state model (`PlayerState`, `MediaState`, loop/shuffle, track state, `PlaybackType`). It can even be bridged to host-OS MPRIS players so voice controls media OVOS did not start.

    OCP skills are on the **provider** side: their `@ocp_search` methods feed candidate media *into* that player. The player and its control surface are the spec's subject. `opm.media.provider` plugins replace skill-based search.

## A minimal MediaProvider plugin

A provider has one method, `search()`. It returns a list of
[mediavocab](https://github.com/TigreGotico/mediavocab) `Release` objects, or an empty list.

```python
from mediavocab import MediaType, Release, Signals, Work
from ovos_plugin_manager.templates.media_provider import MediaProvider


class MyRadioProvider(MediaProvider):
    name = "my-radio"
    SERVED_MEDIA = {MediaType.RADIO, MediaType.MUSIC}

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types=None, blocked_genres=None,
               region=None, session_id=None) -> list:
        station = Work(title="My Station", media_type=MediaType.RADIO)
        return [Release(work=station,
                        uri="https://example.com/stream.mp3",
                        match_confidence=0.6)]  # 0.0 to 1.0
```

`SERVED_MEDIA` names the media types that the provider serves. The pipeline maps most request types
of `ovos_utils.ocp` to a `mediavocab` type. Some, such as `AUDIO` and `VIDEO`, map to none. It asks
the provider only about the request types that map to a served type. One `mediavocab` type can cover
more than one request type: a provider that declares `MediaType.RADIO` is also asked about news. A
request with no specific type goes to every provider.

!!! warning "Alpha channel only"
    The `SERVED_MEDIA` filter needs `ovos-ocp-pipeline-plugin` 1.5.0a1 or later. An earlier
    version asks every provider.

Register the class in `pyproject.toml`:

```toml
[project.entry-points."opm.media.provider"]
my-radio = "my_radio_provider:MyRadioProvider"
```

[ovos-media-provider-somafm](https://github.com/OpenVoiceOS/ovos-media-provider-somafm) is a
complete provider.

## The OCP skill class

OCP (OVOS Common Playback) skills are built from the `OVOSCommonPlaybackSkill` class of
[ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop). The
[OCP pipeline plugin](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin) searches them.

**What / why (beginners):** an OCP skill is a source of media. You do **not** write intents like "play X". OCP owns the "play music / play a podcast / play the radio" voice interaction. The skill only answers the question *"given this search phrase, what can you play?"*. It decorates one or more search methods with `@ocp_search`. Each one returns a list (or yields a stream) of result dicts with a confidence score. OCP picks the best match across all OCP skills and MediaProvider plugins and handles the actual playback, queueing and GUI.

```python
from ovos_utils.ocp import MediaType, PlaybackType
from ovos_workshop.decorators.ocp import ocp_search, ocp_featured_media
from ovos_workshop.skills.common_play import OVOSCommonPlaybackSkill
```

> `MediaType` and `PlaybackType` are imported from `ovos_utils.ocp`. The OCP decorators (`ocp_search`, `ocp_featured_media`, `ocp_play`, `ocp_pause`, `ocp_resume`, `ocp_next`, `ocp_previous`) live in `ovos_workshop.decorators.ocp`.

## Games: the skill is the media

For a game, subclass [`OVOSGameSkill`](skill-classes-reference.md#ovosgameskill). It declares
`MediaType.GAME` and registers a search by the name of the game. It calls your `on_play_game`,
`on_pause_game`, `on_resume_game` and `on_stop_game` methods.

The base class `OVOSCommonPlaybackSkill` passes control requests for skill playback
(`PlaybackType.SKILL`) to the methods that you decorate with `@ocp_play`, `@ocp_pause`,
`@ocp_resume`, `@ocp_next` and `@ocp_previous`. A stop request calls the `stop()` method of the
skill. A pause or resume handler must return `True`, so that the new player state is reported.
This also applies to `on_pause_game` and `on_resume_game`.

The sections that follow are the reference for existing OCP search skills and their results.

## Search Results

Search results are returned as a list of dicts. Skills can also use iterators to yield results one at a time as they become available.

Mandatory fields are:

```python
uri: str  # URL/URI of media, OCP will handle formatting and file handling
title: str
media_type: MediaType
playback: PlaybackType
match_confidence: int  # 0-100

```

Other optional result fields:

```python
artist: str
image: str # uri/file path
skill_icon: str # uri/file path
length: int # milliseconds, -1 for unknown or live streams
javascript: str # for webview results, run after the page loads

```

The pipeline drops keys that it does not know, such as `album` and `bg_image`, from search results.

!!! warning "Alpha channel only"
    `length` in milliseconds is the unit of prerelease
    [ovos-utils](https://github.com/OpenVoiceOS/ovos-utils), from 0.15.16a1. Stable `ovos-utils`
    0.8 documents `length` in seconds.

![Annotated OCP search results GUI showing the title, skill_id, duration, image, skill_icon, and background image parts of an on-screen result card](https://github.com/OpenVoiceOS/ovos-technical-manual/assets/33701864/08e31d2d-90e8-45ea-ab2f-dbd235892cb3)
*An OCP search results GUI, with a label next to each part of the card.*
The title and skill ID show as text. Duration shows as the elapsed-time readout. The image and skill icon show as the thumbnail and corner icon. The card background in the picture is not a result field.

### OCP [Skill](skill-design-guidelines.md)

The parts of an existing search skill:

- subclass your skill from `OVOSCommonPlaybackSkill`


- Pass `supported_media` to `super().__init__()` to indicate [the media types you want to handle](https://github.com/OpenVoiceOS/ovos-utils/blob/dev/ovos_utils/ocp.py) (`MediaType` / `PlaybackType` live in `ovos_utils.ocp`). OCP searches your skill only when the media type of the request is in `supported_media`. The default is `[MediaType.GENERIC]`. Add `MediaType.GENERIC` if the skill must also answer requests with no specific type. Unless the request names your skill, the pipeline then drops results of another media type and results that no installed plugin can play: see [Search and result filtering](ocp-pipeline.md#search-and-result-filtering)


- `self.voc_match(phrase, "skill_name")` to handle specific requests for your skill


- `self.remove_voc(phrase, "skill_name")` to remove matched phrases from the search request.
  For example, `self.remove_voc("play some somafm radio", "somafm")` strips the `somafm` vocab
  match and returns `"play some  radio"` (the removed word's surrounding whitespace stays, so
  a double space remains), and the rest of your matching logic scores against the cleaned-up
  phrase instead of the raw one


- Implement the `ocp_search` decorator, as many as you want (within your skill they run
  sequentially, one at a time, in no guaranteed order; parallelism happens across different
  OCP skills answering on the bus, not across your own search methods)


  - The decorated method can return a list or be an iterator of `result_dict` (track or playlist)


  - The search function can be entirely inline or call another Python library, like [pandorinha](https://github.com/OpenJarbas/pandorinha) or [plexapi](https://github.com/pkkid/python-plexapi)


- `self.extend_timeout()` to delay OCP from selecting a result, requesting more time to search


- Implement a confidence score formula


  - Values are between 0 and 100


  - Results below the `min_score` threshold are filtered out before OCP picks a winner across
    all responding skills. The plugin reads `intents.ovos-ocp-pipeline-plugin.min_score`, and
    the shipped `mycroft.conf` sets exactly that key to **40** — so `40` is the threshold in
    force by default (the plugin's code default of 50 applies only if the key is absent, and
    `intents.OCP` is a shadowed back-compat fallback; see
    [OCP Pipeline](ocp-pipeline.md#configuration)). The `min_score` filter is not applied when
    the request names your skill.


  - A result with a `match_confidence` of 85 or more ends the search of the OCP skills early. The
    key is `intents.ovos-ocp-pipeline-plugin.early_stop_thresh` (default `85`). OCP waits
    `early_stop_grace_period` (default 0.5 s) for other answers, then picks from the answers
    that it has. Give 85 or more only to a certain match


  - The search also ends when every skill that started has answered, or after `max_timeout`
    (default 15 s, and 18 s for a generic request). After `min_timeout` (default 5 s), the next
    answer with results ends the search. `extend_timeout()` lengthens this window, never past
    `max_timeout`


- `ocp_featured_media`: return a playlist for the OCP menu (optional). A GUI requests it with
  `ovos.common_play.featured_tracks.play` and the skill answers with `ovos.common_play.skill.play`.
  The [legacy OCP audio plugin](ocp-audio-plugin.md) handles that message.
  [ovos-media](ovos-media.md) does not


- Declare third-party dependencies and the `opm.skill` entry point in `pyproject.toml` (see
  [Packaging and Distribution](skill-structure.md#packaging-and-distribution))

!!! warning "Alpha channel only"
    The `min_score` threshold of 40 and the `intents.OCP` fallback are those of prerelease
    [ovos-config](https://github.com/OpenVoiceOS/ovos-config) and `ovos-ocp-pipeline-plugin`. The
    `mycroft.conf` of stable `ovos-config` 2 sets `min_score` under `intents.OCP`, and stable
    `ovos-ocp-pipeline-plugin` 1.1 does not read that key. There, the threshold is 50 until you set
    `intents.ovos-ocp-pipeline-plugin.min_score`.


## OCP Keywords

OCP skills often need to match hundreds or thousands of strings against the query string. `self.voc_match` can quickly become impractical to use in this scenario.

To help with this the OCP skill class provides efficient keyword matching.

```python
def register_ocp_keyword(self, media_type: MediaType, label: str,
                         samples: List, langs: List[str] = None):
    """ register strings as native OCP keywords (eg, movie_name, artist_name ...)
    for a given media_type. ocp keywords can be efficiently matched with the
    self.ocp_voc_match helper method that uses the Aho–Corasick algorithm
    """

def deregister_ocp_keyword(self, media_type: MediaType, label: str,
                           langs: List[str] = None):
    """ remove a keyword label, by default for all the native languages
    of the skill. an unknown label does nothing
    """

def load_ocp_keyword_from_csv(self, csv_path: str, lang: str = None):
    """ load entities from a .csv file for usage with self.ocp_voc_match
    see the ocp_entities.csv datasets for example files built from wikidata SPARQL queries

    examples contents of csv file

        label,entity
        film_genre,swashbuckler film
        film_genre,neo-noir
        film_genre,actual play film
        film_genre,alternate history film
        film_genre,spy film
        ...
    """

```

### OCP Voc match

Uses the [Aho–Corasick algorithm](https://en.wikipedia.org/wiki/Aho%E2%80%93Corasick_algorithm) to match OCP keywords.

This efficiently matches many keywords against an utterance.

OCP keywords are registered via `self.register_ocp_keyword`.

!!! note "`ocp_voc_match` needs `ahocorasick_ner` for local matching"
    `ocp_voc_match` is deprecated (removal in ovos-workshop 10.0.0); use `voc_match_span`.
    `ovos-core[plugins]` and the OCP pipeline already install `ahocorasick_ner`. On a bare
    `ovos-workshop`, install it to run keyword matching locally, inside the skill process
    (e.g. to call `ocp_voc_match` directly). Without it, `ocp_voc_match`
    runs but returns `{}` — the registered keywords go to OCP over the bus, so
    matching works end to end through the normal OCP pipeline, only the local call returns
    empty. This `ocp_voc_match` integration is legacy OCP-skill-side keyword matching. It gets no
    feature work, because OCP skills give way to MediaProvider plugins (see the
    note above). The `ahocorasick_ner` package itself is maintained: it also backs the
    unrelated [`ovos-ahocorasick-ner-plugin`](intent-transformers.md) intent transformer.

`deregister_ocp_keyword` removes the label from the local matchers of each target language, and sends `ovos.common_play.deregister_keyword` on the bus. The OCP pipeline plugin subscribes to this message but does not act on it: the keyword stays an entity until a restart ([ovos-ocp-pipeline-plugin#200](https://github.com/OpenVoiceOS/ovos-ocp-pipeline-plugin/issues/200)).

Wordlists can also be loaded from a .csv file. The loader skips the header line and splits each line on its first comma. The value keeps all other characters, quotes and commas included. A line with no comma is skipped with a warning that names the file and the line. The `lang` argument sets the language of the loaded keywords. See [the OCP dataset](https://github.com/OpenVoiceOS/ovos-classifiers/tree/dev/scripts/training/ocp/datasets) (an archived repository) for a list of keywords gathered from wikidata with SPARQL queries.

Keywords loaded from a file stay in the skill process: `load_ocp_keyword_from_csv` does not send them to the OCP pipeline. To register keywords with the pipeline, call `register_ocp_keyword`.

!!! warning "Alpha channel only"
    The keyword behavior in this section is that of prerelease
    [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop). Stable `ovos-workshop` 8 is different:

    - `ocp_voc_match` is not deprecated, and `voc_match_span` does not exist.
    - Without `ahocorasick_ner`, `register_ocp_keyword` raises `ImportError`.
    - `deregister_ocp_keyword` only sends the bus message. The local matchers keep the label.
    - `load_ocp_keyword_from_csv` ignores `lang`, and a line with no comma raises `ValueError`.


## Playlist Results

Results can also be playlists, not only single tracks. For instance, a result can be a full album or a full season of a series.

When a playlist is selected from Search Results, it replaces the Now Playing list.

Playlist results look exactly the same as regular results, but instead of a `uri` they provide a `playlist`:

```python
playlist: list  # list of dicts, each dict is a regular search result
title: str
media_type: MediaType
playback: PlaybackType
match_confidence: int  # 0-100

```

> NOTE: nested playlists are a work in progress and not guaranteed to be functional. The `"playlist"` dict key should not include other playlists.

Do not set `length` on a playlist. OCP computes it from the entries.

---
**Read next:** [UniversalSkill](universal-skills.md)
**Related:** [Common Query Framework](common-query.md) · [OCP Pipeline](ocp-pipeline.md) · [ovos-media](ovos-media.md) · [Media Plugins Reference](media-plugins.md)
