import QtQuick
import "plasma/contents/ui" as Meadow

// Standalone Qt viewer: 1–4 season, N night, Space pause, Q quit.
Window {
    width: 1280
    height: 720
    visible: true
    title: "MeadowOS · 1–4 seasons / N light / B mail / Space pause / Q quit"
    Meadow.Landscape {
        id: scene
        anchors.fill: parent
        focus: true
        Keys.onPressed: event => {
            if (event.key >= Qt.Key_1 && event.key <= Qt.Key_4) fixedSeason = event.key - Qt.Key_0
            if (event.key === Qt.Key_N) light = dark ? 1 : 2
            if (event.key === Qt.Key_B) unread = !unread
            if (event.key === Qt.Key_Space) paused = !paused
            if (event.key === Qt.Key_Q) Qt.quit()
        }
    }
    Timer {
        interval: 650
        running: Qt.application.arguments.indexOf("--check") !== -1
        onTriggered: scene.grabToImage(function(result) {
            result.saveToFile("qt-check.png")
            Qt.quit()
        })
    }
}
