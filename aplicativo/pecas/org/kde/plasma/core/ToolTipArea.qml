import QtQuick
import QtQuick.Controls.Basic
import org.kde.kirigami as Kirigami

Item {
    id: area

    property bool active: true
    property string mainText
    property string subText

    HoverHandler { id: sobre; enabled: area.active }

    ToolTip {
        id: dica
        popupType: Popup.Window
        delay: 700
        visible: sobre.hovered && area.active
        padding: 8
        contentItem: Text {
            text: area.mainText + "\n" + area.subText
            color: Kirigami.Theme.textColor
            font: Kirigami.Theme.smallFont
        }
        background: Rectangle {
            color: Kirigami.Theme.backgroundColor
            border.color: Qt.alpha(Kirigami.Theme.textColor, 0.25)
            radius: 4
        }
    }
}
