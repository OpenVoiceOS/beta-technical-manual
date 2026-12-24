
# ovos-color-parser

<!-- agent-hint
covers: ovos-color-parser API: color names, distances, palettes
source: OpenVoiceOS/ovos-color-parser:ovos_color_parser/__init__.py, OpenVoiceOS/ovos-color-parser:ovos_color_parser/matching.py, OpenVoiceOS/ovos-color-parser:ovos_color_parser/models.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/color-parser.md
see: lang-parser.md
-->

!!! abstract "In a nutshell"
    This is a small library that turns everyday color descriptions into exact color values a computer can use. Say "make the lamp a bright, slightly warm muted blue" and it figures out the actual red/green/blue numbers. This is handy for voice-controlled smart lights. It has nearly 15,000 English color-name entries (about 6,500 different names), plus words like "bright", "warm", and "muted". See the [Glossary](glossary.md) for related terms.

[`ovos-color-parser`](https://github.com/OpenVoiceOS/ovos-color-parser) is OpenVoiceOS's multilingual color parsing and color-space conversion library. It turns natural-language color descriptions ("bright, slightly warm muted blue") into concrete RGB/HLS/HSV values, and provides color-space utilities needed for smart-light control and similar voice-driven color applications.

```bash
pip install -U --pre ovos-color-parser
```

!!! warning "Alpha channel only"
    The `--pre` flag selects the prerelease, which this page describes. The stable release of
    `ovos-color-parser` has no `extract_color_spans` or `ColorSpan`. Its `closest_color` has no
    `name` parameter, so `cast_to_palette=True` does not prefer a color by name. Its `HLSColor`
    and `HSVColor` hue is a whole number.

**What you get in 30 seconds:**

```python
from ovos_color_parser import color_from_description

color = color_from_description("bright vibrant green")
print(color.hex_str, color.r, color.g, color.b)   # an sRGBAColor, or None if nothing matched
```

> **Import note:** the top-level `ovos_color_parser` package re-exports most of the API, including `palette_from_description`, `lookup_name`, `rgb_to_cmyk`, `cmyk_to_rgb`, and `is_hex_code_valid`. Import them directly from `ovos_color_parser` (see [API reference](#api-reference)). The less common pre-built spectral/language palette constants and the type aliases `Color` and `ColorPalette` need an import from `ovos_color_parser.models`. `LinearRGB` needs an import from `ovos_color_parser.core`.

## Why it exists

Voice assistants frequently need to interpret color commands: "change the lamp to moss green", "make it darker", "a bit more saturated". Standard CSS/X11 color name lookups only cover exact matches. `ovos-color-parser` layers on top of a multilingual color-name database (nearly 15,000 English name-to-hex mappings across its bundled catalogs) and a language-keyed adjective/modifier system. This resolves fuzzy descriptions and modifier words ("bright", "warm", "muted") to a real sRGB value.

A secondary use case is scientific. The library supports the full electromagnetic spectrum (including UV, IR, microwaves, and radio waves), mapped through spectral color palettes. `color_from_description` does not parse a wavelength such as "520 nanometres": it returns `None`.

---

## Package layout

| Module | Responsibility |
|--------|---------------|
| `ovos_color_parser/__init__.py` | Convenience re-exports of the most common model classes and matching functions (a subset: see the API reference for what each submodule exposes) |
| `ovos_color_parser/models.py` | Dataclasses for all color spaces plus pre-built spectral palettes and language vocabulary objects |
| `ovos_color_parser/matching.py` | Color name lookup, adjective adjustment, `ColorMatcher` class, utility functions |
| `ovos_color_parser/core/` | Internal building blocks: `distance.py` (in-house CIEDE2000 implementation), `space.py` (color-space math), `gamut.py` (`GamutPolicy` CLAMP/MAP/REJECT resolution of out-of-sRGB colors) |
| `ovos_color_parser/match/automaton.py` | `SubstringMatcher`: an in-house substring-matching automaton used for color-name lookup (no external Aho-Corasick dependency) |
| `ovos_color_parser/vocab/` | Vocabulary loading helpers for the per-language resource files |
| `ovos_color_parser/res/<lang>/` | Per-language JSON word-lists (`*.json`) and object-color mappings (`object_colors.json`) and adjective descriptors (`color_descriptors.json`) |

Dependencies: `ovos-utils` (`fuzzy_match` and `MatchStrategy`) and `rapidfuzz` (the similarity scores). Color-name matching and CIEDE2000 distance are implemented in-house, with no third-party `ahocorasick` or `colorspacious` dependency.

---

## Architecture

### Color space model (`models.py`)

All color representations are Python `@dataclass` objects. Saturation and brightness modifiers apply in HLS space. Blending uses linear-light sRGB, and color distance uses CIELAB. Opacity and temperature modifiers change the alpha and RGB values. Conversions between spaces are implemented as properties.

```text
sRGBAColor  ──as_hls──►  HLSColor  ──as_hsv──►  HSVColor
     │                      │                       │
     │◄──────as_rgb─────────│◄──────as_rgb──────────│
     │                                               │
     └──as_spectral_color──► SpectralColor ◄─────────┘
```

The `HueRange` dataclass bridges the hue angle (0-360°) to the physical wavelength domain using `ISCCNBSSpectralColorTerms` as the default mapping table.

### Matching pipeline (`matching.py`)

`color_from_description()` runs four steps:

1. **Exact / substring lookup**: loads a language-specific `SubstringMatcher` automaton (`ovos_color_parser.match.automaton`) built from the per-language JSON word lists. The automaton is built once per language and cached thread-safely in `ColorMatcher._color_automatons`.


2. **Fuzzy pass**: when `fuzzy=True` (the default of `color_from_description`), it also scores the color names with `fuzzy_match()`. A fixed `TOKEN_SET_RATIO` pre-screen comes first, then the requested `MatchStrategy`. These matches join the exact matches.


3. **Object-color lookup**: checks `object_colors.json` for object-to-color mappings (e.g. "sky" → #87CEEB).


4. **Adjective adjustment**: reads `color_descriptors.json` for the language and applies saturation, brightness, opacity, and temperature modifiers to the averaged candidate color.

Weighted linear-light blending (`average_colors()`) avoids the darkening/desaturation artefact of averaging directly in gamma-encoded HLS space.

---

## API reference

**Importable from the top-level `ovos_color_parser`:** `color_from_description`, `color_distance`, `closest_color`, `average_colors`, `convert_K_to_RGB`, `get_contrasting_black_or_white`, `ColorMatcher`, `palette_from_description`, `lookup_name`, `rgb_to_cmyk`, `cmyk_to_rgb`, `is_hex_code_valid`, `srgb8_distance`, `load_palettes`, `load_locale_palettes`, `load_shared_palettes`, `palette_names`, `extract_color_spans`, `ColorSpan`, `VISIBLE_MIN_NM`, `VISIBLE_MAX_NM`, the gamut
helpers `GamutPolicy`, `in_gamut`, `fit_to_gamut`, and the model classes `sRGBAColor`, `HLSColor`, `HSVColor`, `SpectralColor`, `HueRange`, `ColorTerm`, `LanguageColorVocabulary`, `sRGBAColorPalette`, `HSVColorPalette`, `HLSColorPalette`, `SpectralColorPalette`, `NewtonSpectralColorTerms`, `ISCCNBSSpectralColorTerms`, `EnglishColorTerms`.

The names that follow are **not** re-exported. Import the palette constants `MalacaraSpectralColorTerms`, `CRCHandbookSpectralColorTerms`, `IRSpectralColors`, `UVSpectralColors`, `ElectroMagneticSpectrum` and `OtjihereroColorTerms`, and the type aliases `Color` and `ColorPalette`, from `ovos_color_parser.models`. Import `LinearRGB` from `ovos_color_parser.core`.

### Color model classes (`ovos_color_parser/models.py`)

| Class | Key fields | Notable properties / methods |
|-------|-----------|------------------------------|
| `sRGBAColor` | `r`, `g`, `b` (0-255 int), `a` (0-255, default 255), `name`, `description` | `.as_hls`, `.as_hsv`, `.as_spectral_color`, `.hex_str`, `from_hex_str(hex_str)` |
| `HLSColor` | `h` (0-360 float), `l` (0-1 float), `s` (0-1 float), `name`, `description` | `.as_rgb`, `.as_hsv`, `.as_spectral_color`, `.hex_str`, `from_hex_str(hex_str)` |
| `HSVColor` | `h` (0-360 float), `s` (0-1 float), `v` (0-1 float), `name`, `description` | `.as_rgb`, `.as_hls`, `.as_spectral_color`, `.hex_str`, `from_hex_str(hex_str)` |
| `SpectralColor` | `wavelen_nm_min`, `wavelen_nm_max`, `hex_approximation`, `hue_approximation`, `name` | `.wavelen` (midpoint), `.as_rgb`, `.as_hls`, `.as_hsv`, `from_rgb()`, `from_hsv()`, `from_hls()`, `from_hex_str()` |
| `HueRange` | `min_hue_approximation`, `max_hue_approximation`, `name`, `hex_approximation` | `.hue` (midpoint), `.as_spectral_color` |
| `ColorTerm` | `name`, `hue: HueRange`, `hex_approximation` | `.as_rgb` |
| `LanguageColorVocabulary` | `terms: List[ColorTerm]` | none |
| `sRGBAColorPalette` | `colors: List[sRGBAColor]` | `.as_hsv`, `.as_hls` |
| `HSVColorPalette` | `colors: List[HSVColor]` | `.as_rgb`, `.as_hls` |
| `HLSColorPalette` | `colors: List[HLSColor]` | `.as_rgb`, `.as_hsv` |
| `SpectralColorPalette` | `colors: List[SpectralColor]` | `.as_rgb`, `.as_hsv`, `.as_hls` |

Type aliases exported from `models.py`:

- `Color = Union[sRGBAColor, HSVColor, HLSColor, SpectralColor, ColorTerm]`


- `ColorPalette = Union[sRGBAColorPalette, HSVColorPalette, HLSColorPalette, SpectralColorPalette]`

### Pre-built palettes and vocabularies (`ovos_color_parser/models.py`)

| Name | Type | Description |
|------|------|-------------|
| `NewtonSpectralColorTerms` | `SpectralColorPalette` | Newton's 7-color spectrum (380-690 nm) |
| `ISCCNBSSpectralColorTerms` | `SpectralColorPalette` | ISCC-NBS 8-term spectrum (380-730 nm). Default for hue-to-wavelength conversion |
| `MalacaraSpectralColorTerms` | `SpectralColorPalette` | Malacara 7-term spectrum |
| `CRCHandbookSpectralColorTerms` | `SpectralColorPalette` | CRC Handbook 6-term spectrum |
| `IRSpectralColors` | `SpectralColorPalette` | Infrared / Microwave / Radio spectrum |
| `UVSpectralColors` | `SpectralColorPalette` | UV / X-Ray / Gamma ray spectrum |
| `ElectroMagneticSpectrum` | `SpectralColorPalette` | Full spectrum: IR + ISCC-NBS visible + UV |
| `EnglishColorTerms` | `LanguageColorVocabulary` | 10-entry basic English color → hue range map |
| `OtjihereroColorTerms` | `LanguageColorVocabulary` | Otjiherero language color vocabulary (11 terms) |

### Matching and utility functions (`ovos_color_parser/matching.py`)

| Function | Signature | Returns | Description |
|----------|-----------|---------|-------------|
| `color_from_description` | `(description: str, lang: str = "en", strategy: MatchStrategy = DAMERAU_LEVENSHTEIN_SIMILARITY, cast_to_palette: bool = False, fuzzy: bool = True, gamut: GamutPolicy = GamutPolicy.CLAMP) -> Optional[sRGBAColor]` | `sRGBAColor` or `None` | Main entry point. Resolves a natural-language description to an RGB color. Returns `None` if no color candidates are found. When `cast_to_palette=True`, returns one of the matched catalog colors instead of the average. A color that has the whole description as its name wins. If no matched color has that name, the color nearest to the adjusted average wins. `gamut` takes a `GamutPolicy` (`CLAMP`, `MAP` or `REJECT`). It has no effect in this function: each value that reaches the gamut step is inside sRGB, so `REJECT` does not raise. To apply a policy to your own out-of-range values, call `fit_to_gamut()` on a `LinearRGB` from `ovos_color_parser.core`. |
| `color_distance` | `(color_a: Color, color_b: Color) -> float` | `float` | CIEDE2000 perceptual distance between two colors in sRGB-255 space. Lower is more similar. Computed by the in-house `srgb8_distance`/`delta_e_cie2000` implementation in `ovos_color_parser/core/distance.py`, with no `colorspacious` dependency. |
| `closest_color` | `(color: Color, color_opts: List[Color], name: Optional[str] = None) -> Color` | `sRGBAColor` | Returns the color of `color_opts` with the smallest `color_distance` to `color`, converted to `sRGBAColor`. With `name`, the first option that has that whole name wins before any distance comparison. |
| `average_colors` | `(colors: List[Color], weights: Optional[List[float]] = None) -> HLSColor` | `HLSColor` | Weighted average of a list of colors, blended in linear-light sRGB space (converted to/from linear light) rather than in gamma-encoded HLS, avoiding the darkening/desaturation artefact of a naive HLS average. Returns an `HLSColor`. |
| `convert_K_to_RGB` | `(colour_temperature: int) -> sRGBAColor` | `sRGBAColor` | Converts a color temperature in Kelvin (1 000-40 000 K) to an sRGB color. Algorithm by Tanner Helland. Raises `ValueError` for temperatures outside the 1 000-40 000 K range, so callers should guard input. |
| `get_contrasting_black_or_white` | `(hex_code: str) -> sRGBAColor` | `sRGBAColor` | Returns black or white, whichever provides the best contrast against the input hex color, using the YIQ luma formula. |
| `palette_from_description` | `(description: str, lang: str = "en", strategy: MatchStrategy = ...) -> sRGBAColorPalette` | `sRGBAColorPalette` | Returns all candidate colors matched from a description (fuzzy, no adjective adjustment). Useful for UI palette suggestions. |
| `lookup_name` | `(color: Color, lang: str = "en", namespace: Optional[str] = None, nearest: bool = False) -> str` | `str` | Reverse-lookup: given a color object, find its name in the language word list. `nearest=True` falls back to the closest known name instead of requiring an exact hex match. Raises `ValueError` if the hex code has no named entry and `nearest=False`. |
| `rgb_to_cmyk` | `(r, g, b, cmyk_scale=100, rgb_scale=255) -> Tuple[float, float, float, float]` | `(c, m, y, k)` | Convert sRGB to CMYK. |
| `cmyk_to_rgb` | `(c, m, y, k, cmyk_scale=100, rgb_scale=255) -> Tuple[int, int, int]` | `(r, g, b)` | Convert CMYK to sRGB. |
| `is_hex_code_valid` | `(hex_code: str) -> bool` | `bool` | Validate a hex color string (must be 3 or 6 hex digits, with or without leading `#`). |

### `ColorMatcher` class (`ovos_color_parser/matching.py`)

Thread-safe class that owns the `SubstringMatcher` automata. It can be used statically (backed by the per-language class-level caches `_color_automatons`/`_object_automatons`, built lazily), or as an instance with a fixed language and optional custom vocabularies for isolated, injectable matching.

| Method | Signature | Description |
|--------|-----------|-------------|
| `__init__` | `(lang: str = "en", color_palettes: Optional[Iterable[Dict[str, str]]] = None, object_colors: Optional[Dict[str, str]] = None)` | Construct an instance bound to `lang`. Pass `color_palettes`/`object_colors` to inject custom vocabularies (defaults load the bundled JSON word lists for `lang`). |
| `match_colors` | `(description: str, strategy: MatchStrategy = DAMERAU_LEVENSHTEIN_SIMILARITY, fuzzy: bool = False) -> List[Tuple[HLSColor, float]]` | Instance method: match `description` against this instance's color vocabulary. With `fuzzy=False`, returns exact whole-word matches only. With `fuzzy=True`, also runs the fuzzy scan and merges the two result sets, even when the exact pass found a name. |
| `match_objects` | `(description: str, strategy: MatchStrategy = DAMERAU_LEVENSHTEIN_SIMILARITY) -> List[Tuple[HLSColor, float]]` | Instance method: match `description` against this instance's object-color vocabulary. |
| `load_color_automaton` | `(cls, lang: str) -> SubstringMatcher` | Build (or return cached) substring-matching automaton from all non-descriptor JSON word lists for `lang`. |
| `load_object_automaton` | `(cls, lang: str) -> SubstringMatcher` | Build (or return cached) automaton from `object_colors.json` for `lang`. |
| `match_color_automaton` | `(description: str, lang: str = "en", strategy: MatchStrategy = DAMERAU_LEVENSHTEIN_SIMILARITY, fuzzy: bool = False) -> List[Tuple[HLSColor, float]]` | Match description against color name database. |
| `match_object_automaton` | `(description: str, lang: str = "en", strategy: MatchStrategy = DAMERAU_LEVENSHTEIN_SIMILARITY) -> List[Tuple[HLSColor, float]]` | Match description against object-color database. |
| `match_automaton` | `(automaton, description) -> List[str]` | Low-level: iterate the automaton over a normalized description and return hex strings. |

---

## Usage examples

### Resolve a description to RGB

```python
from ovos_color_parser import color_from_description

color = color_from_description("bright vibrant green")
print(color.hex_str)        # e.g. "#4CBF31"
print(color.r, color.g, color.b)
```

### Average vs. snapped result

```python
from ovos_color_parser import color_from_description

# Averaged across all "red" entries in the database
averaged = color_from_description("Red")
print(averaged.hex_str)   # e.g. "#B84D54" — averaged over the catalogs, drifts as they grow

# Snapped to one catalog color: a color named "Red" wins
snapped = color_from_description("Red", cast_to_palette=True)
print(snapped.hex_str)    # "#FF0000", the "Red" entry
```

### Perceptual distance

```python
from ovos_color_parser import color_distance, color_from_description

a = color_from_description("green")
b = color_from_description("purple")
print(color_distance(a, b))   # 66.80788537927624 with ovos-color-parser 0.12.8a3
```

### Closest color from a custom palette

```python
from ovos_color_parser import sRGBAColor, sRGBAColorPalette, closest_color

palette = sRGBAColorPalette(colors=[
    sRGBAColor(r=0,   g=128, b=128, name="Teal"),
    sRGBAColor(r=0,   g=255, b=255, name="Cyan"),
    sRGBAColor(r=64,  g=224, b=208, name="Turquoise"),
])

result = closest_color(sRGBAColor(r=0, g=200, b=200), palette.colors)
print(result.name)   # "Turquoise"
```

### Color temperature to RGB

```python
from ovos_color_parser import convert_K_to_RGB

warm_white = convert_K_to_RGB(2700)
print(warm_white.hex_str)   # "#FFA657" (approximate warm incandescent)

daylight = convert_K_to_RGB(6500)
print(daylight.hex_str)     # "#FFFEFA" (approximate daylight)
```

### Contrasting text color

```python
from ovos_color_parser import get_contrasting_black_or_white

# For a dark background, returns white for readable text
contrast = get_contrasting_black_or_white("#1A1A2E")
print(contrast.hex_str)   # "#FFFFFF"
```

### Color space conversions

```python
from ovos_color_parser import sRGBAColor

rgb = sRGBAColor(r=255, g=0, b=0, name="Red")
hls = rgb.as_hls
hsv = rgb.as_hsv
spectral = rgb.as_spectral_color

print(hls.h, hls.l, hls.s)     # 0.0 0.5 1
print(hsv.h, hsv.s, hsv.v)     # 0.0 1.0 1.0
print(spectral.wavelen)        # 610 (approximate wavelength in nm)
```

`as_spectral_color` maps a hue to the nearest defined band in
`ISCCNBSSpectralColorTerms`, covering the full hue circle so every RGB
color resolves to a spectral color term.

### Find color names in a text

!!! warning "Alpha channel only"
    `extract_color_spans(text: str, lang: str = "en") -> List[ColorSpan]` returns the color
    names in `text`, in text order. The names include the object names in `object_colors.json`.
    A `ColorSpan` has `start`, `end`, `surface`, `hex` (lowercase `#rrggbb`) and `name`, and
    `text[start:end] == surface`. The function matches exact names only. It has no fuzzy pass
    and applies no modifier words. In a language that puts spaces between words, a name can have
    one to three words.

    ```python
    from ovos_color_parser import extract_color_spans

    for span in extract_color_spans("paint the wall light blue"):
        print(span.start, span.end, span.surface, span.hex)
    ```

---

## Language support

Language-keyed resources live in `ovos_color_parser/res/<locale>/`, named with locale codes (`en-US`, `de-DE`, `es-ES`, `pt-BR`, ...). Kabyle uses the bare code `kab`. The loader resolves either a bare primary subtag (`"es"`) or a full locale tag (`"es-ES"`) to the matching resource directory. Both forms work when calling `color_from_description`, `lookup_name`, and related functions.

Each language directory may contain:

| File | Purpose |
|------|---------|
| `*.json` (except the two below) | Map of `"#RRGGBB"` → `"color name"`. One or more files per language. |
| `object_colors.json` | Map of `"#RRGGBB"` → `"object name"` (e.g. sky, grass, ocean) |
| `color_descriptors.json` | Adjective lists keyed by `very_high_saturation`, `high_saturation`, `low_saturation`, `very_low_saturation`, `very_high_brightness`, `high_brightness`, `low_brightness`, `very_low_brightness`, `very_high_opacity`, `high_opacity`, `low_opacity`, `very_low_opacity`, `very_high_temperature`, `high_temperature`, `low_temperature`, `very_low_temperature` |

English (`en`) ships nearly 15 000 hex-to-name entries across its bundled catalogs. The primary word list alone (`colors.json`) has about 6 200 entries, joined by X11/web colors, Crayola, XKCD, Wikipedia's color list, Pantone, RAL, and other named color standards.

Modifier words work only for a language that has a `color_descriptors.json` file. For a language without this file, `color_from_description` does not apply modifier words. For a language with no resource directory, it returns `None`. See the [resource directories](https://github.com/OpenVoiceOS/ovos-color-parser/tree/dev/ovos_color_parser/res).

### Palettes

Each JSON file of names is a palette, named after the file. `color_descriptors.json` is not a palette. `palette_names(lang)` lists the palettes of a language, and `load_palettes(lang)` returns them. Both include the shared palette `webcolors`, from `res/webcolors.json`. `lookup_name` searches all of these palettes, or only one with `namespace="webcolors"`. `color_from_description` matches only the palettes of the language directory.

---

## Configuration

No runtime configuration object is used. `color_from_description`, `palette_from_description`, `lookup_name`, `extract_color_spans` and `ColorMatcher` take a `lang` parameter, with the default `"en"`.

The `strategy` parameter takes a `MatchStrategy` from `ovos_utils.parse`. The default is `MatchStrategy.DAMERAU_LEVENSHTEIN_SIMILARITY`. It scores the names in the fuzzy pass, after a fixed `TOKEN_SET_RATIO` pre-screen (minimum 0.8). The fuzzy pass includes the names in `object_colors.json`. The separate object-color lookup (`ColorMatcher.match_objects`, `ColorMatcher.match_object_automaton`) finds exact names only and does not use `strategy`.

---
**Read next:** [Quebra Frases](quebra-frases.md)
**Related:** [Numbers](number-parser.md) · [Dates & Time](date-parser.md) · [Language Names](lang-parser.md) · [Skill Design Guidelines](skill-design-guidelines.md) · [Hardware Integrators](hardware-integrators.md)
