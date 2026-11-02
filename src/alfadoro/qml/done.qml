import QtQuick
import Quickshell
import Quickshell.Wayland

PanelWindow {
    id: root

    property string noticeTitle: Quickshell.env("ALFADORO_DONE_TITLE")
    property string noticeMessage: Quickshell.env("ALFADORO_DONE_MESSAGE")

    WlrLayershell.namespace: "alfadoro:done"
    WlrLayershell.layer: WlrLayershell.Overlay
    WlrLayershell.exclusiveZone: -1
    WlrLayershell.keyboardFocus: WlrKeyboardFocus.Exclusive

    exclusionMode: ExclusionMode.Ignore
    color: "transparent"

    anchors {
        left: true
        right: true
        top: true
        bottom: true
    }

    Rectangle {
        anchors.fill: parent
        color: "#000000"
        opacity: 0.45
    }

    Column {
        anchors.centerIn: parent
        spacing: 24

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: root.noticeTitle
            color: "#ffffff"
            font.pixelSize: 64
            font.bold: true
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            visible: root.noticeMessage !== ""
            text: root.noticeMessage
            color: "#dddddd"
            font.pixelSize: 28
        }

        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: "click anywhere or press Esc to dismiss"
            color: "#999999"
            font.pixelSize: 18
        }
    }

    MouseArea {
        anchors.fill: parent
        onClicked: Qt.quit()
    }

    FocusScope {
        anchors.fill: parent
        focus: true

        Keys.onPressed: event => {
            Qt.quit();
            event.accepted = true;
        }
    }

    Timer {
        interval: {
            var parsed = parseInt(Quickshell.env("ALFADORO_DONE_TIMEOUT"), 10);
            return (isNaN(parsed) || parsed <= 0) ? 2147483647 : parsed * 1000;
        }
        running: true
        repeat: false
        onTriggered: Qt.quit()
    }
}
