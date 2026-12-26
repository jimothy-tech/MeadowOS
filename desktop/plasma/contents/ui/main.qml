import QtQuick
import org.kde.plasma.plasmoid
import org.kde.taskmanager as TaskManager

WallpaperItem {
    id: root
    property QtObject coveringWindow: null
    // Keep window tracking separate from rendering. Minimized games must not block playback.
    Instantiator {
        model: TaskManager.TasksModel {
            groupMode: TaskManager.TasksModel.GroupDisabled
        }
        delegate: QtObject {
            id: task
            readonly property bool covers: model.IsActive && !model.IsMinimized
                                           && (model.IsFullScreen || model.IsMaximized)
            function sync() {
                if (covers) root.coveringWindow = task
                else if (root.coveringWindow === task) root.coveringWindow = null
            }
            Component.onCompleted: sync()
            onCoversChanged: sync()
        }
    }
    // Load this optional Plasma module separately; the landscape can run without it.
    Loader {
        id: notifications
        active: root.configuration.Mailbox
        source: "Unread.qml"
    }
    Landscape {
        id: scene
        anchors.fill: parent
        fixedSeason: root.configuration.Season
        southern: root.configuration.Southern
        light: root.configuration.Light
        motion: root.configuration.Motion
        growth: root.configuration.Growth
        paused: root.configuration.PauseCovered && root.coveringWindow !== null
        showMailbox: root.configuration.Mailbox
        unread: notifications.item ? notifications.item.unread : false
    }
    Calendar {
        visible: root.configuration.CalendarCard
        x: 28; y: 28
        now: scene.now
        dark: scene.dark
        season: scene.season
    }
}
