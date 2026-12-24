# QML Worked Examples

<!-- agent-hint
covers: QML examples for the legacy Qt5 GUI
source: OpenVoiceOS/mycroft-gui-qt5:import/qml/ProportionalDelegate.qml, OpenVoiceOS/mycroft-gui-qt5:import/qml/SlideShow.qml, OpenVoiceOS/mycroft-gui-qt5:import/abstractdelegate.cpp, OpenVoiceOS/ovos-workshop:ovos_workshop/skills/ovos.py, OpenVoiceOS/ovos-bus-client:ovos_bus_client/apis/gui.py, OpenVoiceOS/ovos-utils:ovos_utils/gui.py, OpenVoiceOS/ovos-gui:ovos_gui/page_dispatch.py
generated: no
verify: python3 tools/check_docs.py links && python3 tools/check_docs.py json && python3 tools/check_docs.py syntax docs/qt5-gui-examples.md
see: skill-gui.md
-->

!!! abstract "In a nutshell"
    Worked QML snippets for common legacy skill-display patterns: Lottie animations, sliding images, paginated text, card list views, proportional/auto-fit layouts, slideshows, event handling, and resting (idle) faces. For the QML concepts and design guidelines these examples build on, see [Mycroft-GUI QT5](qt5-gui.md).

    The `Mycroft.*` QML components on this page come from [mycroft-gui-qt5](https://github.com/OpenVoiceOS/mycroft-gui-qt5). The `Kirigami.*` components come from the module `org.kde.kirigami`, and `LottieAnimation` comes from the module `org.kde.lottie`. The Python calls come from [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) and [ovos-bus-client](https://github.com/OpenVoiceOS/ovos-bus-client).

!!! danger "The OVOS GUI is deprecated: see [Screens on OVOS](gui-status.md) for the full picture"
    These examples target the legacy Qt5/QML client. OVOS has no generally usable GUI,
    and no stable release contains the replacement. See [GUI Adapters](gui-adapters.md) for the rework.

!!! warning "Alpha channel only"
    `ovos-gui` 1.6.0a1 and later send a skill's own page to the adapter method `on_legacy_page`.
    The Qt adapter, `ovos-legacy-mycroft-gui-plugin`, does not have that method. Thus the QML pages
    of a skill do not show. These releases also ignore `self.gui.send_event()`, and they do not
    activate resting screens. For the examples on this page, use a stable `ovos-gui`, such as
    1.3.4. See [Dispatch](gui-adapters.md#dispatch).

---

## Imports

Put these lines at the top of each QML file on this page. The comment "standard imports" in a
snippet refers to this block.

```qml
import QtQuick 2.4
import QtQuick.Controls 2.2
import QtQuick.Layouts 1.4
import org.kde.kirigami 2.4 as Kirigami
import Mycroft 1.0 as Mycroft
```

## Advanced skill displays using QML

Put each QML file in the `gui/qt5/` folder of the skill, for example `gui/qt5/foodplaces.qml`.
Include that folder in the package data of the skill. Request a page by its name without the
`.qml` extension: `self.gui.show_page("foodplaces")`. `Qt.resolvedUrl()` resolves a relative path
from the folder of the QML file. Thus put a file such as `animations/fancy_animation.json` below
`gui/qt5/` too.

### Display Lottie Animations

You can use the `LottieAnimation` item just like any other `QtQuick` element, such as an `Image` and place it in your scene any way you please.

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)
import org.kde.lottie 1.0

Mycroft.Delegate {
    LottieAnimation {     
        id: fancyAnimation 
        anchors.fill: parent
        source: Qt.resolvedUrl("animations/fancy_animation.json")
        loops: Animation.Infinite
        fillMode: Image.PreserveAspectFit    
        running: true
    }    
}

```

### Display Sliding Images

Contains an image that scrolls slowly so it can be shown completely.

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
     background: Mycroft.SlidingImage {
     source: "foo.jpg" 
     running: true    //true: the slide animation runs (default)
     speed: 1         //Speed factor of the animation (default 1): a higher value scrolls faster
   }
}

```

### Display Paginated Text

Takes a long text and breaks it down into pages that can be horizontally swiped

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
     Mycroft.PaginatedText {
         anchors.fill: parent
         text: sessionData.longText   //The text that should be displayed
         currentIndex: 0              //The currently visible page number (starting from 0)
     }
}

```

### Display A Vertical ListView With Information Cards

Kirigami CardsListView is a ListView that can have AbstractCard as its delegate. It automatically assigns the proper spacing and margins around the cards, following the design guidelines.

**Python Skill Example**

```python
def handle_food_places(self, message):
    places = [{"name": "Cafe", "image": "https://example.org/cafe.jpg",
               "restaurantDescription": "Small cafe", "phone": "555-0100"}]
    self.gui["foodPlacesBlob"] = {"places": places}
    self.gui.show_page("foodplaces")
```

The client turns a top-level list of dictionaries into a data model. A list below a key stays a
plain array, so the example puts the list below the `places` key.

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate{
    id: root
    property var foodPlacesModel: sessionData.foodPlacesBlob.places

    Kirigami.CardsListView {
        id: restaurantsListView
        anchors.fill: parent
        model: foodPlacesModel
        delegate: Kirigami.AbstractCard {
            id: rootCard
            implicitHeight: delegateItem.implicitHeight + Kirigami.Units.largeSpacing
            contentItem: Item {
                implicitWidth: parent.implicitWidth
                implicitHeight: parent.implicitHeight
                ColumnLayout {
                    id: delegateItem
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.top: parent.top
                    spacing: Kirigami.Units.smallSpacing
                    Kirigami.Heading {
                        id: restaurantNameLabel
                        Layout.fillWidth: true
                        text: modelData.name
                        level: 3
                        wrapMode: Text.WordWrap
                    }
                    Kirigami.Separator {
                        Layout.fillWidth: true
                    }
                    RowLayout {
                        Layout.fillWidth: true
                        Layout.preferredHeight: form.implicitHeight
                        Image {
                            id: placeImage
                            source: modelData.image
                            Layout.fillHeight: true
                            Layout.preferredWidth: placeImage.implicitHeight + Kirigami.Units.gridUnit * 2
                            fillMode: Image.PreserveAspectFit
                        }
                        Kirigami.Separator {
                            Layout.fillHeight: true
                        }
                        Kirigami.FormLayout {
                            id: form
                            Layout.fillWidth: true
                            Layout.alignment: Qt.AlignLeft | Qt.AlignBottom
                            Label {
                                Kirigami.FormData.label: "Description:"
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                                elide: Text.ElideRight
                                text: modelData.restaurantDescription
                            }
                            Label {
                                Kirigami.FormData.label: "Phone:"
                                Layout.fillWidth: true
                                wrapMode: Text.WordWrap
                                elide: Text.ElideRight
                                text: modelData.phone
                            }
                        }
                    }
                }
            }
        }
    }
}

```

### Using Proportional Delegate For Simple Display Skills & Auto Layout

**ProportionalDelegate** is a delegate which has proportional padding and a `Mycroft.BoxLayout` as its content item. The layout puts the items in a row when the layout is wider than it is high, and in a column in all other cases. The delegate supports a `proportionalGridUnit`, based on its size. Contents should scale proportionally to the delegate size, either directly or by using the `proportionalGridUnit`.

**AutoFitLabel** is a label that will always scale its text size according to the item size rather than the other way around

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.ProportionalDelegate {
    id: root
    // the default (true) gives all items cells of the same size and ignores Layout.preferredHeight
    enforceUniformSizes: false

    Mycroft.AutoFitLabel {
        id: monthLabel
        font.weight: Font.Bold
        Layout.fillWidth: true
        Layout.preferredHeight: proportionalGridUnit * 40
        text: sessionData.month
    }

    Mycroft.AutoFitLabel {
        id: dayLabel
        font.weight: Font.Bold
        Layout.fillWidth: true
        Layout.preferredHeight: proportionalGridUnit * 40
        text: sessionData.day
    }
}

```

### Using Slideshow Component To Show Cards Slideshow

The Slideshow component lets you insert a slideshow with your custom delegate in any skill display. It can be tuned to autoplay and loop, and can also be scrolled or flicked manually by the user.

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
    id: root

    Mycroft.SlideShow {
        id: simpleSlideShow 
        model: sessionData.exampleModel.slides // Python: self.gui["exampleModel"] = {"slides": [{"Title": "...", "Image": "..."}]}
        anchors.fill: parent
        interval: 5000 // time to switch between slides 
        running: true // can be set to false if one wants to swipe manually
        loop: true // true: the slides cycle; false: the timer advances one slide, then stops
        delegate: Kirigami.AbstractCard { 
            width: ListView.view.width
            height: ListView.view.height
            contentItem: ColumnLayout {
                anchors.fill: parent
                Kirigami.Heading {
                    Layout.fillWidth: true
                    wrapMode: Text.WordWrap
                    level: 3
                    text: modelData.Title
                }
                Kirigami.Separator {
                        Layout.fillWidth: true
                        Layout.preferredHeight: 1
                }
                Image {
                    Layout.fillWidth: true
                    Layout.preferredHeight: simpleSlideShow.height / 4
                    source: modelData.Image
                    fillMode: Image.PreserveAspectCrop
                }
            }
        }
    }
}

```

## Event handling

Mycroft GUI API provides an Event Handling Protocol between the skill and QML display. It lets skill authors forward events in either direction to an event consumer. Skill authors can create any number of custom events.

An event name that starts with `system.` does not belong to one skill. The display client sends such an event in the `system` namespace.

The call `self.gui.register_handler()` adds your `skill_id` to the event name. Thus your handler does not receive these events. For skill handlers, use event names without the `system.` prefix.

### Simple Event Trigger Example From QML Display To Skill

**Python Skill Example**

<!-- docs-check: skip-next -->
```python
    def initialize(self):
    # Initialize...
        self.gui.register_handler('skill.foo.event', self.handle_foo_event)
...
    def handle_foo_event(self, message):
        self.speak(message.data["string"])
...
...

```

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
    id: root

    Button {
        anchors.fill: parent
        text: "Click Me"
        onClicked: {
            triggerGuiEvent("skill.foo.event", {"string": "Lorem ipsum dolor sit amet"})
        }
    }
}

```

### Simple Event Trigger Example From Skill To QML Display

**Python Skill Example**

```python
def handle_foo_intent(self, message):
    self.gui["foobar"] = message.data.get("utterance")
    self.gui.show_page("foo")
    self.gui.send_event("skill.foo.color", {"color": "blue"})
```

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
    id: root

    onGuiEvent: {
        if (eventName == "skill.foo.color") {
            fooRect.color = data.color
        }
    }

    Rectangle {
        id: fooRect
        anchors.fill: parent
        color: "#fff"
    }
}

```

Session data, which you set with `self.gui[...]`, is the state of the page.
`self.gui.send_event()` sends a one-time event, which the page receives in `onGuiEvent`. The
client does not keep an event for a page that loads later.

## Resting Faces

!!! warning "The resting screen belongs to the render backend"
    OVOS-GUI-1 §6.9 gives the resting screen to the render backend. The decorator below works in
    `ovos-workshop`, but do not build a new skill on it. See
    [Home Screen](homescreen.md#resting-faces).

The resting face API lets skill authors extend their skills to supply their own custom IDLE screens, displayed when there is no activity on the screen.

The device shows a resting screen only when `gui.idle_display_skill` in `mycroft.conf` is the
`skill_id` of the skill:

```json
{
  "gui": {
    "idle_display_skill": "my-idle-skill.author"
  }
}
```

### Simple Idle Screen Example

**Python Skill Example**

```python
from ovos_workshop.decorators import resting_screen_handler
...
@resting_screen_handler('NameOfIdleScreen')
def handle_idle(self, message):
    self.gui.clear()
    self.log.info('Activating foo/bar resting page')
    self.gui["exampleText"] = "This Is A Idle Screen"
    self.gui.show_page('idle')

```

**QML Example**

```qml
// standard imports (QtQuick, QtQuick.Controls, QtQuick.Layouts, Kirigami, Mycroft, see the imports block above)

Mycroft.Delegate {
    id: root
    property var fooString: sessionData.exampleText

    Kirigami.Heading {
        id: headerExample
        anchors.centerIn: parent
        text: fooString 
    }
}

```


---
**Read next:** [Home Screen](homescreen.md)
**Related:** [GUI Support for skills](skill-gui.md) · [Mycroft-GUI QT5](qt5-gui.md) · [OVOS Shell](ovos-shell.md) · [GUI Protocol](gui-protocol.md) · [Screens on OVOS](gui-status.md)
