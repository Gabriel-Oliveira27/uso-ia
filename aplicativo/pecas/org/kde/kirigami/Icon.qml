import QtQuick
import QtQuick.Shapes

Item {
    id: icone

    property string source

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        ShapePath {
            strokeColor: Theme.textColor
            strokeWidth: Math.max(1.5, icone.width * 0.11)
            fillColor: "transparent"
            capStyle: ShapePath.RoundCap
            joinStyle: ShapePath.RoundJoin
            startX: icone.width * 0.24
            startY: icone.height * 0.38
            PathLine { x: icone.width * 0.5; y: icone.height * 0.64 }
            PathLine { x: icone.width * 0.76; y: icone.height * 0.38 }
        }
    }
}
