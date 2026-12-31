import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import "formato.js" as Formato

Item {
    id: rosca

    required property var janela
    required property real espessura
    property int atraso: 0
    property bool velha: false
    property bool pronta: false

    readonly property bool animar: Kirigami.Units.longDuration > 1
    readonly property bool lida: Formato.lida(janela)
    readonly property real usado: Formato.valor(janela)
    readonly property int inteiro: Math.round(usado)
    readonly property color cor: usado >= 90 ? Kirigami.Theme.negativeTextColor
                               : usado >= 70 ? Kirigami.Theme.neutralTextColor
                               : Kirigami.Theme.highlightColor
    property real preenchido: 0

    function entrar() {
        subida.stop();
        pulso.stop();
        scale = 1;
        preenchido = animar ? 0 : usado;
        pronta = lida;
        if (animar) {
            enchimento.to = usado;
            entrada.restart();
        }
    }

    onLidaChanged: if (lida && !pronta) entrar()
    onInteiroChanged: if (pronta && animar && !entrada.running) pulso.restart()
    onUsadoChanged: {
        if (!pronta)
            return;
        entrada.stop();
        if (animar) {
            subida.to = usado;
            subida.restart();
        } else {
            preenchido = usado;
        }
    }

    SequentialAnimation {
        id: entrada
        PauseAnimation { duration: rosca.atraso }
        NumberAnimation { id: enchimento; target: rosca; property: "preenchido"; duration: 700; easing.type: Easing.OutCubic }
    }

    NumberAnimation { id: subida; target: rosca; property: "preenchido"; duration: 600; easing.type: Easing.OutCubic }

    SequentialAnimation {
        id: pulso
        NumberAnimation { target: rosca; property: "scale"; to: 1.08; duration: 140; easing.type: Easing.OutCubic }
        NumberAnimation { target: rosca; property: "scale"; to: 1; duration: 260; easing.type: Easing.OutCubic }
    }

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer

        ShapePath {
            strokeColor: Qt.alpha(Kirigami.Theme.textColor, rosca.lida ? 0.16 : 0.07)
            strokeWidth: rosca.espessura
            fillColor: "transparent"
            PathAngleArc {
                centerX: rosca.width / 2
                centerY: rosca.height / 2
                radiusX: (rosca.width - rosca.espessura) / 2
                radiusY: radiusX
                startAngle: 0
                sweepAngle: 360
            }
        }

        ShapePath {
            strokeColor: rosca.preenchido > 0 ? Qt.alpha(rosca.cor, rosca.velha ? 0.45 : 1) : "transparent"
            strokeWidth: rosca.espessura
            fillColor: "transparent"
            capStyle: ShapePath.FlatCap
            PathAngleArc {
                centerX: rosca.width / 2
                centerY: rosca.height / 2
                radiusX: (rosca.width - rosca.espessura) / 2
                radiusY: radiusX
                startAngle: -90
                sweepAngle: 3.6 * rosca.preenchido
            }
        }
    }

    PlasmaComponents.Label {
        anchors.centerIn: parent
        text: rosca.lida ? Math.round(rosca.preenchido) + "%" : "n/d"
        opacity: rosca.lida ? 1 : 0.55
        font.bold: rosca.lida
        font.pixelSize: Math.max(11, rosca.width * 0.28)
        font.features: { "tnum": 1 }
    }
}
