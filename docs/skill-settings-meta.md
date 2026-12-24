# settingsmeta.json

<!-- agent-hint
covers: the legacy settingsmeta file format, its generator in ovos-workshop and the community editor that reads it
source: OpenVoiceOS/ovos-workshop:ovos_workshop/settings.py, OscillateLabsLLC/ovos-skill-config-tool:ovos_skill_config/settingsmeta.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json
see: skill-settings.md
-->

!!! abstract "In a nutshell"
    This optional file describes a form for configuring your skill: labeled boxes, checkboxes,
    and drop-downs on a settings screen. A tool can then render a settings UI without you writing
    one. **This is a legacy format and most OVOS skills do not ship it.** It came from
    the old Mycroft backend, which OVOS does not run. Your skill's settings work fine without it
    (see [Skill Settings](skill-settings.md)). It only matters if you use a community tool that
    reads it. For term definitions, see the [Glossary](glossary.md).

!!! warning "Legacy — specified but not used by OVOS itself"
    `settingsmeta.json` / `.yaml` is a **legacy format inherited from the Mycroft backend
    server**, which presented a web form to edit skill settings. **OVOS does not run that backend**,
    so nothing in OVOS core consumes this file, and it is **optional and usually absent** in OVOS
    skills. Your skill reads and writes its settings perfectly well without it — see
    [Skill Settings](skill-settings.md).

    It is *specified*, and `ovos-workshop` can
    [generate a basic version](#generate-the-structure-from-settings) from a dictionary of
    settings. Some **community tools consume it to render a settings UI**, most notably
    [`ovos-skill-config-tool`](https://github.com/OscillateLabsLLC/ovos-skill-config-tool) by
    Oscillate Labs. Provide a `settingsmeta` file only if you specifically target such a tool. The
    sections below document the format for that case.

## Define settings UI for a [Skill](skill-design-guidelines.md)

To define a Skill's settings UI you can provide a `settingsmeta.json` or `settingsmeta.yaml` file.
By convention, it is in the root directory of the Skill and follows the structure below.

A `settingsmeta` file does nothing on its own. It is only meaningful to a tool that reads it.

!!! warning "ovos-skill-config-tool reads another folder, and only JSON"
    [`ovos-skill-config-tool`](https://github.com/OscillateLabsLLC/ovos-skill-config-tool) reads
    `settingsmeta` from version 1.2.0. It does not read the file in the skill root. It reads
    `settingsmeta.json` from the folder that holds the skill's `settings.json`:
    `$XDG_CONFIG_HOME/<base_folder>/skills/<skill_id>/`. It does not read `settingsmeta.yaml`.
    `ovos-workshop` does not copy the file to that folder, so copy it yourself:

    ```bash
    cp settingsmeta.json ~/.config/mycroft/skills/<skill_id>/settingsmeta.json
    ```

    The tool takes `<base_folder>` from the `OVOS_CONFIG_BASE_FOLDER` environment variable. The
    default is `mycroft`. The default of `XDG_CONFIG_HOME` is `~/.config`. The tool lists a skill
    only when that folder has a `settings.json`. For a skill with no `settingsmeta.json`, it shows
    the keys of `settings.json`.

### Example settingsmeta file

To see it in action, here is a simple example, similar to what a legacy date-and-time skill might ship. First using the JSON syntax as a `settingsmeta.json` file:

```javascript
{
    "skillMetadata": {
        "sections": [
            {
                "name": "Display",
                "fields": [
                    {
                        "name": "show_time",
                        "type": "checkbox",
                        "label": "Show digital clock when idle",
                        "value": "true"
                    }
                ]
            }
        ]
    }
}

```

Here are the same settings, as defined with YAML in a `settingsmeta.yaml` file:

```yaml
skillMetadata:
   sections:

      - name: Display
        fields:

          - name: show_time
            type: checkbox
            label: Show digital clock when idle
            value: "true"

```

Notice that the checkbox's value, `"true"`, is a quoted string rather than a bare YAML/JSON boolean. This is intentional. The format expects the literal string `"true"` or `"false"`, not a real boolean.

Both files describe the same settings block.


The format allows both syntaxes. `ovos-skill-config-tool` reads only the JSON file.

### Structure of the settingsmeta file

The syntax differs, but the structure of these two file types is the same. It starts at the top level of the file with a `skillMetadata` object. This object must contain one or more `sections` elements.

#### Sections

Each section represents a group of settings that logically sit together. This lets the web interface display the settings more clearly for users.

The simple example above has just one section. A skill that needs more configuration might use several. For example, one section for account authentication and a separate section for playback preferences.

Each section must contain a `name` attribute that is used as the heading for that section, and an Array of `fields`.

#### Fields

Each section has one or more `fields`. Each field is a setting available to the user. Each field takes four common properties, plus one more (`options`) that only a `select` field uses:

*   `name` (String)

    The Skill uses the `name` of the `field` to get and set the value of the `field`. It is not usually shown to the user, unless the `label` property is not set.

*   `type` (Enum)

    The data type of this field. The supported types are:

    * `text`: any kind of text


    * `email`: text validated as an email address


    * `checkbox`: boolean, True or False


    * `number`: text validated as a number


    * `password`: text hidden from view by default


    * `select`: a drop-down menu of options


    * `label`: special field to display text for information purposes only. No name or value is required for a `label` field.


*   `label` (String)

    The text to be displayed above the setting field.

*   `value` (String)

    The initial value of the field. `ovos-skill-config-tool` shows it when `settings.json` has no
    key with this `name`. It is not a default for the skill, because `ovos-workshop` does not read
    `settingsmeta`. Set the default in the skill with `self.settings.setdefault(key, value)` (see
    [Default Values](skill-settings.md#default-values)). When a user saves a field, the tool writes
    a JSON boolean for a `checkbox` and a JSON number for a `number` field, not a string.

*   `options` (String, `select` fields only)

    Semicolon-separated `Label|value` pairs, e.g. `Option 1|option_one;Option 2|option_two`.

The examples at the end of this page show each field type in YAML. A JSON file uses the same keys
and values. In JSON, write an empty value as `""`, not `null`.

### Generate the structure from settings

`ovos_workshop.settings.settings2meta(settings, section_name="Skill Settings")` builds the
structure from a dictionary of settings. It returns a dictionary and writes no file.

* A boolean gives a `checkbox` field.
* A string gives a `text` field.
* An integer gives a `number` field.

The function skips keys that start with `_`, and values of other types.
`self.private_settings.settingsmeta` returns the same structure for the private settings of the
skill.

!!! warning "Alpha channel only"
    A boolean gives only a `checkbox` field. In `ovos-workshop` 8.0.0, the stable release, a
    boolean also gives a `number` field.

## SettingsMeta Examples

### Label Field

```yaml
skillMetadata:
   sections:

      - name: Label Field Example
        fields:

          - type: label
            label: This is descriptive text.

```

### Text Field

```yaml
skillMetadata:
   sections:

      - name: Text Field Example
        fields:

          - name: my_string
            type: text
            label: Enter any text
            value:

```

### Email

```yaml
skillMetadata:
   sections:

      - name: Email Field Example
        fields:

          - name: my_email_address
            type: email
            label: Enter your email address
            value:

```


### Checkbox

```yaml
skillMetadata:
   sections:

      - name: Checkbox Field Example
        fields:

          - name: my_boolean
            type: checkbox
            label: This is an example checkbox. It creates a Boolean value.
            value: "false"

```

### Number

```yaml
skillMetadata:
   sections:

      - name: Number Field Example
        fields:

          - name: my_number
            type: number
            label: Enter any number
            value: 7

```


### Password

```yaml
skillMetadata:
   sections:

      - name: Password Field Example
        fields:

          - name: my_password
            type: password
            label: Enter your password
            value:

```

### Select

```yaml
skillMetadata:
   sections:

      - name: Select Field Example
        fields:

          - name: my_selected_option
            type: select
            label: Select an option
            options: Option 1|option_one;Option 2|option_two;Option 3|option_three
            value: option_one

```

---

*Source code: [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop).*

---
**Read next:** [Filesystem Access](skill-filesystem.md)
**Related:** [Skill Settings](skill-settings.md) · [A skill with a settings UI](recipe-settings-ui.md) · [User-configurable behavior](recipe-reactive-settings.md) · [Skill Metadata File](skill-json.md) · [Resource Files](resource-files.md) · [Configuration Reference](config-reference.md)
