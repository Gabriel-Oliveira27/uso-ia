pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import "formato.js" as Formato

MouseArea {
    id: compacto

    required property var dados
    property bool vertical: false

    readonly property string chaves: Formato.visiveis(dados)
    readonly property var servicos: Formato.porChaves(chaves)
    readonly property bool fino: !vertical && height > 0 && height < Math.ceil(letra.height) * 2 - 2
    readonly property int folga: Kirigami.Units.smallSpacing * 2

    implicitWidth: grade.implicitWidth + folga
    implicitHeight: grade.implicitHeight + (vertical ? folga : 0)
    Layout.minimumWidth: vertical ? 0 : implicitWidth
    Layout.preferredWidth: vertical ? -1 : implicitWidth
    Layout.minimumHeight: vertical ? implicitHeight : 0
    Layout.preferredHeight: vertical ? implicitHeight : -1
    hoverEnabled: true
    cursorShape: Qt.PointingHandCursor
    activeFocusOnTab: true
    Accessible.role: Accessible.Button
    Accessible.name: "Detalhes de uso de IA"
    Accessible.onPressAction: compacto.clicked(null)
    Keys.onSpacePressed: compacto.clicked(null)
    Keys.onReturnPressed: compacto.clicked(null)
    Keys.onEnterPressed: compacto.clicked(null)

    FontMetrics { id: letra; font: Kirigami.Theme.smallFont }
    TextMetrics { id: medidaNome; font: Kirigami.Theme.smallFont; text: "sem" }
    TextMetrics { id: medidaValor; font: Kirigami.Theme.smallFont; text: "100%" }

    GridLayout {
        id: grade
        anchors.centerIn: parent
        columns: compacto.vertical ? 1 : Math.max(1, compacto.servicos.length)
        columnSpacing: Kirigami.Units.largeSpacing * 2
        rowSpacing: Kirigami.Units.largeSpacing

        Repeater {
            model: compacto.servicos

            GridLayout {
                id: servico

                required property var modelData
                readonly property var uso: compacto.dados[modelData.chave] ?? {}

                columns: compacto.vertical ? 1 : 2
                columnSpacing: Kirigami.Units.smallSpacing
                rowSpacing: Kirigami.Units.smallSpacing

                Image {
                    Layout.alignment: Qt.AlignCenter
                    Layout.preferredWidth: Kirigami.Units.iconSizes.small
                    Layout.preferredHeight: Kirigami.Units.iconSizes.small
                    source: Qt.resolvedUrl("../images/" + servico.modelData.chave + ".svg")
                    sourceSize: Qt.size(Kirigami.Units.iconSizes.small * 2, Kirigami.Units.iconSizes.small * 2)
                    fillMode: Image.PreserveAspectFit
                }

                GridLayout {
                    columns: compacto.fino ? 2 : 1
                    columnSpacing: Kirigami.Units.largeSpacing
                    rowSpacing: compacto.vertical ? Kirigami.Units.smallSpacing : 0

                    Repeater {
                        model: Formato.janelas

                        GridLayout {
                            id: medida

                            required property var modelData
                            readonly property var janela: servico.uso[modelData.chave] ?? null

                            columns: compacto.vertical ? 1 : 3
                            columnSpacing: Kirigami.Units.smallSpacing
                            rowSpacing: 0

                            PlasmaComponents.Label {
                                visible: !compacto.vertical
                                Layout.preferredWidth: compacto.fino ? -1 : Math.ceil(medidaNome.width)
                                font: Kirigami.Theme.smallFont
                                opacity: 0.75
                                text: medida.modelData.curto
                            }
                            Barra {
                                visible: !compacto.fino
                                Layout.alignment: Qt.AlignCenter
                                Layout.preferredWidth: compacto.vertical ? Formato.entre(16, compacto.width - compacto.folga, 40) : implicitWidth
                                janela: medida.janela
                            }
                            PlasmaComponents.Label {
                                Layout.alignment: compacto.vertical ? Qt.AlignHCenter : Qt.AlignRight
                                Layout.preferredWidth: compacto.vertical ? -1 : Math.ceil(medidaValor.width)
                                horizontalAlignment: compacto.vertical ? Text.AlignHCenter : Text.AlignRight
                                font: Kirigami.Theme.smallFont
                                text: Formato.porcento(medida.janela)
                            }
                        }
                    }
                }
            }
        }
    }
}
