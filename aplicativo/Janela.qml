import QtQuick
import org.kde.kirigami as Kirigami
import "../plasmoide/contents/ui"

Window {
    id: janela

    required property var ponte

    readonly property int marcas: (Qt.platform.os === "windows" || (Qt.platform.os === "linux" && Qt.platform.pluginName === "xcb") ? Qt.Tool : Qt.Window)
                                  | Qt.FramelessWindowHint
                                  | (ponte.naFrente ? Qt.WindowStaysOnTopHint : 0)

    property bool puxada: false
    property bool arrastada: false

    flags: marcas
    title: "Uso de IA"
    color: "transparent"
    width: ponte.largura > 0 ? ponte.largura : completo.larguraIdeal
    height: completo.implicitHeight
    minimumWidth: completo.larguraMinima
    maximumWidth: completo.larguraMaxima

    onWidthChanged: if (puxada) ponte.guardarLargura(width)
    onXChanged: if (arrastada) ponte.guardarLugar(x, y)
    onYChanged: if (arrastada) ponte.guardarLugar(x, y)

    Completo {
        id: completo
        anchors.fill: parent
        dados: janela.ponte.dados
        agora: janela.ponte.agora
        naMesa: true
        aberto: janela.ponte.aberto
        onAlternar: janela.ponte.alternar()
    }

    DragHandler {
        target: null
        onActiveChanged: {
            if (!active)
                return;
            janela.arrastada = true;
            janela.startSystemMove();
        }
    }

    TapHandler {
        acceptedButtons: Qt.RightButton
        onTapped: janela.ponte.pedirMenu()
    }

    MouseArea {
        width: 6
        height: parent.height
        anchors.right: parent.right
        cursorShape: Qt.SizeHorCursor
        onPressed: {
            janela.puxada = true;
            janela.startSystemResize(Qt.RightEdge);
        }
    }
}
