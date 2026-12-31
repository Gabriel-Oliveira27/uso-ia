import QtQuick
import org.kde.kirigami as Kirigami
import "formato.js" as Formato

Rectangle {
    id: barra

    required property var janela
    readonly property real usado: Formato.valor(janela)

    implicitWidth: Kirigami.Units.gridUnit * 2.5
    implicitHeight: 5
    radius: height / 2
    color: Qt.alpha(Kirigami.Theme.textColor, 0.2)

    Rectangle {
        width: barra.usado > 0 ? Math.max(height, barra.width * barra.usado / 100) : 0
        height: parent.height
        Behavior on width {
            enabled: Kirigami.Units.longDuration > 1
            NumberAnimation { duration: 600; easing.type: Easing.OutCubic }
        }
        radius: height / 2
        color: barra.usado >= 90 ? Kirigami.Theme.negativeTextColor
             : barra.usado >= 70 ? Kirigami.Theme.neutralTextColor
             : Kirigami.Theme.highlightColor
    }
}
