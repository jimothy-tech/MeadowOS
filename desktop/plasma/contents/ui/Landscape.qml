import QtQuick
import "Meadow.js" as Meadow

// Three independent layers: static artwork, occasional crop swaps and a small transparent canvas.
Item {
    id: root
    property int fixedSeason: 0
    property bool southern: false
    property int light: 0
    property int motion: 3
    property int growth: 0
    property bool paused: false
    property bool showMailbox: true
    property bool unread: false
    property date now: new Date()
    readonly property bool awake: visible && !paused && Window.window && Window.window.visible
    readonly property string season: fixedSeason === 0 ? Meadow.seasonFor(now.getMonth(), southern)
                                                       : ["spring","summer","autumn","winter"][fixedSeason-1]
    readonly property bool dark: light === 0 ? (now.getHours() < 6 || now.getHours() >= 20) : light === 2
    readonly property string base: "art/" + season + (dark ? "-night" : "")
    readonly property int minutes: now.getHours()*60 + now.getMinutes()
    readonly property int stage: growth === 2 || motion === 0 ? 4 :
                                 growth === 1 ? Math.floor(minutes / 288) : minutes % 5
    property real trip: -1
    readonly property int seconds: minutes * 60 + now.getSeconds()
    readonly property int cycle: growth === 0 ? 300 : 86400
    function refreshClock() {
        now = new Date()
        const remaining = cycle - seconds % cycle
        trip = motion && growth !== 2 && remaining <= Meadow.tripSeconds
             ? Meadow.tripSeconds - remaining + now.getMilliseconds()/1000 : -1
    }
    clip: true
    onAwakeChanged: if (awake) refreshClock()
    onGrowthChanged: refreshClock()
    onMotionChanged: refreshClock()
    Timer {
        interval: root.motion ? 1000 : 15000
        running: root.awake
        repeat: true
        onTriggered: root.refreshClock()
    }
    Item {
        width: 640
        height: 360
        anchors.centerIn: parent
        scale: Math.max(root.width/640, root.height/360)
        Image { anchors.fill: parent; source: root.base+".png"; smooth: false }
        Image {
            x: 150; y: 252
            source: root.base+"-"+Meadow.gardenFrame(root.stage,root.trip)+".png"
            smooth: false
        }
        Image {
            visible: root.showMailbox
            x: 376; y: 240
            source: root.unread ? "art/post-up.png" : "art/post-down.png"
            smooth: false
            Image {
                x: 7; y: -19
                visible: root.unread
                source: "art/letter.png"
                smooth: false
            }
        }
        Canvas {
            id: effects
            anchors.fill: parent
            smooth: false
            antialiasing: false
            renderTarget: Canvas.Image
            visible: root.motion !== 0
            onPaint: Meadow.draw(getContext("2d"), root.season, root.dark, Date.now()/1000 % 86400, root.trip)
            Timer {
                interval: root.motion === 3 ? 83 : root.motion === 2 ? 125 : 250
                running: root.awake && effects.visible
                repeat: true
                onTriggered: {
                    if (root.trip >= 0) root.refreshClock()
                    effects.requestPaint()
                }
            }
        }
    }
}
