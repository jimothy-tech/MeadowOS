import QtQuick
import QtQuick.Controls

// SDDM owns authentication. Only disposable images supply a preview hint.
Rectangle {
    id: screen
    color: "#202044"
    readonly property string ink: "#243d32"
    readonly property string cream: "#fff2cd"
    readonly property string face: "Pixeloid Sans"
    property date now: new Date()
    property bool pending: false
    property bool failed: false

    function signIn() {
        if (pending || !password.text.length) {
            password.forceActiveFocus()
            return
        }
        pending = true
        failed = false
        sddm.login("meadow", password.text, Math.max(0, sessionModel.lastIndex))
    }
    Connections {
        target: sddm
        function onLoginFailed() {
            screen.pending = false
            screen.failed = true
            password.clear()
            password.forceActiveFocus()
        }
    }
    Timer {
        interval: 1000
        repeat: true
        running: true
        onTriggered: screen.now = new Date()
    }
    Image {
        anchors.fill: parent
        source: "lake.png"
        fillMode: Image.PreserveAspectCrop
        smooth: false
    }
    // Keep the time legible against both the sky and mountain ridges.
    component Heading: Text {
        font.family: screen.face
        color: screen.cream
        style: Text.Outline
        styleColor: "#172e2a"
        horizontalAlignment: Text.AlignHCenter
    }
    component PixelButton: Button {
        id: control
        implicitHeight: 44
        implicitWidth: Math.max(46, contentItem.implicitWidth + 24)
        hoverEnabled: true
        focusPolicy: Qt.StrongFocus
        contentItem: Text {
            text: control.text
            color: screen.ink
            font.family: screen.face
            font.pixelSize: 16
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
        background: Rectangle {
            color: control.down ? "#95ba84" : control.hovered || control.visualFocus ? "#ffda8b" : "#bddaa6"
            border.color: control.visualFocus ? "#fff8ce" : screen.ink
            border.width: 3
            radius: 5
        }
    }
    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        y: screen.height * .09
        spacing: 10
        Heading {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(screen.now, "h:mm AP")
            font.pixelSize: Math.min(86, screen.height * .095)
            font.bold: true
        }
        Heading {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDate(screen.now, "dddd, MMMM d")
            font.pixelSize: Math.min(26, screen.height * .03)
        }
    }
    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        y: Math.max(screen.height * .32,screen.height * .52-height/2)
        spacing: 12
        Rectangle {
            anchors.horizontalCenter: parent.horizontalCenter
            width: Math.min(108,screen.height * .13)
            height: width
            radius: width/2
            border.width: 4
            border.color: screen.ink
            color: "#accb98"
            Rectangle {
                anchors.fill: parent; anchors.margins: 7
                radius: width/2
                color: screen.cream
                border.width: 2; border.color: "#51754c"
                Image {
                    anchors.centerIn: parent
                    width: Math.floor(parent.width*.78)
                    height: width; smooth: false
                    source: "bunny.png"
                }
            }
        }
        Heading {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "Meadow"
            font.pixelSize: 24
            font.bold: true
        }
        Rectangle {
            width: Math.min(360,screen.width-32); height: 60
            color: screen.cream; radius: 8
            border.width: 4; border.color: screen.ink
            TextField {
                id: password
                anchors.left: parent.left; anchors.right: submit.left
                anchors.verticalCenter: parent.verticalCenter
                anchors.leftMargin: 12
                focus: true
                readOnly: screen.pending
                placeholderText: "Password"
                placeholderTextColor: "#465b45"
                echoMode: TextInput.Password
                passwordCharacter: "*"
                font.family: screen.face
                font.pixelSize: 19
                color: screen.ink
                background: Item {}
                onAccepted: screen.signIn()
                Component.onCompleted: forceActiveFocus()
            }
            PixelButton {
                id: submit
                anchors.right: parent.right; anchors.rightMargin: 8
                anchors.verticalCenter: parent.verticalCenter
                text: screen.pending ? "..." : "Log in"
                onClicked: screen.signIn()
            }
        }
        Heading {
            anchors.horizontalCenter: parent.horizontalCenter
            text: screen.failed ? "Check your password and try again." : (config.Hint || "")
            font.pixelSize: 16
        }
    }
    Row {
        anchors.left: parent.left; anchors.bottom: parent.bottom
        anchors.margins: 24; spacing: 10
        Image { source: "sprout.png"; width: 38; height: 38; smooth: false }
        Heading { text: "MeadowOS"; font.pixelSize: 21; anchors.verticalCenter: parent.verticalCenter }
    }
    Row {
        anchors.right: parent.right; anchors.bottom: parent.bottom
        anchors.margins: 24; spacing: 10
        PixelButton { text: "Restart"; visible: sddm.canReboot; onClicked: sddm.reboot() }
        PixelButton { text: "Shut down"; visible: sddm.canPowerOff; onClicked: sddm.powerOff() }
    }
}
