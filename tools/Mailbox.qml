import QtQuick
import QtQuick.Controls as Controls
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.notificationmanager as Notifications

// Uses Plasma's shared history. No second notification server or email credentials.
PlasmoidItem {
    id: root
    // Plasma 6.6 excludes a toast from unreadNotificationsCount until it expires.
    readonly property int unread: history.unreadNotificationsCount + history.activeNotificationsCount
    toolTipMainText: "Mailbox"
    toolTipSubText: unread ? unread + " new notifications" : "No new notifications"
    preferredRepresentation: compactRepresentation
    Notifications.Settings { id: settings }
    Notifications.Notifications {
        id: history
        showJobs: false
        showExpired: true
        showDismissed: true
        blacklistedDesktopEntries: settings.historyBlacklistedApplications
        blacklistedNotifyRcNames: settings.historyBlacklistedServices
        sortMode: Notifications.Notifications.SortByDate
        groupMode: Notifications.Notifications.GroupDisabled
        urgencies: Notifications.Notifications.NormalUrgency | Notifications.Notifications.CriticalUrgency
                  | (settings.lowPriorityHistory ? Notifications.Notifications.LowUrgency : 0)
    }
    compactRepresentation: Item {
        Layout.preferredWidth: height
        Image {
            anchors.centerIn: parent
            width: Math.round(parent.width * .68)
            height: width * .8
            source: "letter.png"
            smooth: false
            Rectangle {
                visible: root.unread > 0
                anchors.right: parent.right
                width: 10; height: 10
                color: "#f26971"; border.color: "#643845"; border.width: 2
            }
        }
        MouseArea {
            anchors.fill: parent
            onClicked: root.expanded = !root.expanded
        }
    }
    fullRepresentation: Rectangle {
        Layout.preferredWidth: 382
        Layout.preferredHeight: 390
        color: "#e5efd6"; border.color: "#344f3d"; border.width: 3
        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 13
            RowLayout {
                Image { source: "letter.png"; smooth: false; sourceSize.width: 30 }
                Text {
                    Layout.fillWidth: true
                    text: "Mailbox"; font.family: "Pixelify Sans"; font.pixelSize: 26
                    color: "#243d32"
                }
                Controls.Button {
                    text: "Mark all read"
                    enabled: root.unread > 0
                    onClicked: history.lastRead = new Date()
                }
            }
            Rectangle { Layout.fillWidth: true; height: 2; color: "#719764" }
            ListView {
                id: list
                Layout.fillHeight: true
                Layout.fillWidth: true
                clip: true
                model: history
                spacing: 5
                Controls.ScrollBar.vertical: Controls.ScrollBar {}
                Text {
                    anchors.centerIn: parent
                    visible: list.count === 0
                    text: "No notifications yet"
                    color: "#465b45"; font.family: "Pixelify Sans"; font.pixelSize: 18
                }
                delegate: Rectangle {
                    required property var model
                    required property int index
                    width: list.width
                    height: message.implicitHeight + 20
                    color: action.containsMouse ? "#d2e6bf" : "#fff9e9"
                    Column {
                        id: message
                        x: 10; y: 10; width: parent.width-24
                        Text {
                            width: parent.width
                            text: model.applicationName || "Notification"
                            elide: Text.ElideRight; textFormat: Text.PlainText
                            font.family: "Pixelify Sans"; font.pixelSize: 17; color: "#386b48"
                        }
                        Text {
                            width: parent.width
                            text: model.summary || ""
                            wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight
                            textFormat: Text.PlainText; color: "#243d32"; font.bold: true
                        }
                        Text {
                            width: parent.width
                            text: model.body || ""
                            textFormat: Text.PlainText; color: "#465b45"
                            wrapMode: Text.Wrap; maximumLineCount: 3; elide: Text.ElideRight
                        }
                    }
                    MouseArea {
                        id: action
                        anchors.fill: parent
                        enabled: model.hasDefaultAction
                        hoverEnabled: true
                        onClicked: {
                            history.invokeDefaultAction(history.index(index,0))
                            root.expanded = false
                        }
                    }
                }
            }
        }
    }
}
