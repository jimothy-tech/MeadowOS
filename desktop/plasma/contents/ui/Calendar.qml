import QtQuick

// The clock belongs to the desktop layer. The plain wallpaper remains usable on its own.
Item {
    id: card
    required property date now
    required property bool dark
    required property string season
    width: 280
    height: 112
    readonly property string ink: "#243d32"
    Rectangle { x: 5; y: 6; width: 270; height: 106; color: "#65243d32" }
    Rectangle { x: 5; width: 270; height: 108; color: card.ink }
    Rectangle { y: 5; width: 280; height: 98; color: card.ink }
    Rectangle { x: 3; y: 6; width: 274; height: 95; color: "#719764" }
    Rectangle { x: 6; y: 3; width: 268; height: 98; color: "#e5efd6" }
    Rectangle { x: 3; y: 7; width: 274; height: 90; color: "#e5efd6" }
    Rectangle { x: 6; y: 7; width: 77; height: 90; color: "#cfe4b9" }
    Image {
        x: 15; y: 12; width: 52; height: 52; smooth: false
        source: card.dark ? "art/moon.png" : "art/weather.png"
    }
    Text {
        anchors.horizontalCenter: parent.left
        anchors.horizontalCenterOffset: 41
        y: 66
        text: card.season
        font.capitalization: Font.Capitalize
        font.family: "Pixelify Sans"; font.pixelSize: 15
        color: card.ink
    }
    Repeater {
        model: 10
        Rectangle {
            required property int index
            x: 83; y: 16 + index * 8; width: 2; height: 4; color: "#719764"
        }
    }
    Text {
        x: 99; y: 20; width: 168; height: 25
        text: Qt.formatDate(card.now, "dddd, MMM d")
        font.family: "Pixelify Sans"; font.pixelSize: 18; minimumPixelSize: 13
        fontSizeMode: Text.HorizontalFit
        color: card.ink
    }
    Text {
        x: 98; y: 41; width: 170; height: 46
        text: Qt.formatTime(card.now, "h:mm AP")
        font.family: "Pixelify Sans"; font.pixelSize: 32; font.weight: Font.Medium
        fontSizeMode: Text.HorizontalFit; minimumPixelSize: 24
        color: card.ink
    }
}
