pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Layouts
import org.kde.kirigami as Kirigami
import org.kde.plasma.components as PlasmaComponents
import org.kde.plasma.core as PlasmaCore
import "formato.js" as Formato

Item {
    id: completo

    required property var dados
    required property real agora
    required property bool naMesa
    property bool aberto: true
    property bool iniciado: true

    signal alternar()
    signal iniciou()

    readonly property bool animar: Kirigami.Units.longDuration > 1
    readonly property real u: Kirigami.Units.gridUnit / 18
    property real p: aberto || !naMesa ? 1 : 0
    readonly property real detalhes: Math.max(0, Math.min(1, (p - 0.7) / 0.3))

    readonly property string chaves: Formato.visiveis(dados)
    readonly property var servicos: Formato.porChaves(chaves)
    readonly property int quantos: servicos.length

    readonly property real linha: Math.ceil(letra.height)
    readonly property real colunaAbertaMinima: Math.max(66 * u, Math.ceil(textoMaior.advanceWidth) + 8 * u)
    readonly property real colunaFechadaMinima: Math.max(48 * u, Math.ceil(textoRotulo.advanceWidth) + 6 * u)
    readonly property real larguraMinima: larguraPara(1)
    readonly property real larguraIdeal: Math.max(quantos > 1 ? 328 * u : 176 * u, larguraPara(quantos))
    readonly property real larguraMaxima: Math.max(quantos > 1 ? 480 * u : 240 * u, larguraIdeal)
    readonly property real largura: naMesa && width > 0 ? Formato.entre(larguraMinima, width, larguraMaxima) : larguraIdeal

    readonly property int colunas: quantos > 1 && largura >= larguraPara(2) ? 2 : 1
    readonly property int fileiras: Math.ceil(quantos / colunas)
    readonly property real blocoFechado: (largura - 40 * u - (colunas - 1) * 20 * u) / colunas
    readonly property real blocoAberto: (largura - 24 * u - (colunas - 1) * 16 * u) / colunas
    readonly property real colunaFechada: (blocoFechado - 28 * u) / 2
    readonly property real colunaAberta: blocoAberto / 2
    readonly property real roscaFechada: Formato.entre(38 * u, colunaFechada - 8 * u, 56 * u)
    readonly property real roscaAberta: Formato.entre(48 * u, colunaAberta - 14 * u, 88 * u)
    readonly property real fileiraFechada: 11 * u + roscaFechada + linha
    readonly property real fileiraAberta: 56 * u + roscaAberta + 3 * linha
    readonly property real alturaFechada: fileiras * fileiraFechada
    readonly property real alturaAberta: fileiras * fileiraAberta
    readonly property real alturaReservada: p > 0 ? alturaAberta : alturaFechada
    property Item caixa: null

    function larguraPara(colunas) {
        return Math.max(24 * u + (colunas - 1) * 16 * u + colunas * 2 * colunaAbertaMinima,
                        40 * u + (colunas - 1) * 20 * u + colunas * (28 * u + 2 * colunaFechadaMinima));
    }

    function mix(fechado, expandido) {
        return fechado + (expandido - fechado) * p;
    }

    FontMetrics { id: letra; font: Kirigami.Theme.smallFont }
    TextMetrics { id: textoMaior; font: Kirigami.Theme.smallFont; text: "sem leitura" }
    TextMetrics { id: textoRotulo; font: Kirigami.Theme.smallFont; text: "Semana" }

    function entrar() {
        entrou();
    }

    signal entrou()

    function acharCaixa() {
        for (var item = completo.parent; item; item = item.parent) {
            if (item.contentWidth !== undefined && item.editMode !== undefined)
                return item;
        }
        return null;
    }

    function ajustarEspaco() {
        if (!naMesa)
            return;
        if (!caixa)
            caixa = acharCaixa();
        if (!caixa || caixa.editMode)
            return;
        var laterais = caixa.leftPadding + caixa.rightPadding;
        var atual = caixa.width - laterais;
        if (!iniciado) {
            atual = Math.max(atual, larguraIdeal);
            iniciou();
        }
        caixa.width = Formato.entre(larguraMinima, atual, larguraMaxima) + laterais;
        caixa.height = alturaReservada + caixa.topPadding + caixa.bottomPadding;
    }

    onAlturaReservadaChanged: ajustarEspaco()
    onAgoraChanged: ajustarEspaco()
    Component.onCompleted: Qt.callLater(ajustarEspaco)

    Connections {
        target: completo.caixa
        function onEditModeChanged() { Qt.callLater(completo.ajustarEspaco); }
        function onWidthChanged() { Qt.callLater(completo.ajustarEspaco); }
        function onHeightChanged() { Qt.callLater(completo.ajustarEspaco); }
    }

    Behavior on p {
        enabled: completo.animar
        NumberAnimation { duration: 320; easing.type: Easing.BezierSpline; easing.bezierCurve: [0.3, 0, 0.1, 1, 1, 1] }
    }

    implicitWidth: larguraIdeal
    implicitHeight: alturaReservada
    Layout.minimumWidth: naMesa ? larguraMinima : larguraIdeal
    Layout.preferredWidth: naMesa ? larguraMinima : larguraIdeal
    Layout.maximumWidth: naMesa ? larguraMaxima : larguraIdeal
    Layout.minimumHeight: alturaReservada
    Layout.preferredHeight: alturaReservada
    Layout.maximumHeight: alturaReservada

    Rectangle {
        id: cartao

        width: completo.largura
        height: completo.mix(completo.alturaFechada, completo.alturaAberta)
        radius: Kirigami.Units.cornerRadius
        color: completo.naMesa ? Kirigami.Theme.backgroundColor : "transparent"
        border.width: !completo.naMesa ? 0 : activeFocus ? 2 : 1
        border.color: activeFocus ? Kirigami.Theme.focusColor : Qt.alpha(Kirigami.Theme.textColor, sobre.hovered ? 0.45 : 0.16)
        clip: true
        activeFocusOnTab: completo.naMesa

        Accessible.role: completo.naMesa ? Accessible.Button : Accessible.Pane
        Accessible.name: completo.aberto ? "Retrair uso de IA" : "Expandir uso de IA"
        Accessible.onPressAction: completo.alternar()
        Keys.onSpacePressed: completo.alternar()
        Keys.onReturnPressed: completo.alternar()
        Keys.onEnterPressed: completo.alternar()

        Behavior on border.color {
            enabled: completo.animar
            ColorAnimation { duration: 150 }
        }

        HoverHandler { id: sobre; enabled: completo.naMesa; cursorShape: Qt.PointingHandCursor }
        TapHandler { enabled: completo.naMesa; onTapped: completo.alternar() }

        Rectangle {
            visible: completo.fileiras > 1
            x: 12 * completo.u
            y: Math.round(completo.mix(completo.fileiraFechada, completo.fileiraAberta))
            width: parent.width - 24 * completo.u
            height: 1
            color: Qt.alpha(Kirigami.Theme.textColor, 0.16)
        }

        Rectangle {
            visible: completo.colunas > 1
            x: Math.round(completo.mix(22 * completo.u + completo.blocoFechado, 20 * completo.u + completo.blocoAberto))
            y: 12 * completo.u
            width: 1
            height: parent.height - 24 * completo.u
            color: Qt.alpha(Kirigami.Theme.textColor, 0.16)
        }

        Repeater {
            model: completo.servicos

            Item {
                id: servico

                required property var modelData
                required property int index
                readonly property var uso: completo.dados[modelData.chave] ?? {}
                readonly property int coluna: index % completo.colunas
                readonly property int fileira: Math.floor(index / completo.colunas)
                readonly property real espacoSeta: completo.naMesa && fileira === 0 && coluna === completo.colunas - 1 ? 18 * completo.u : 0

                x: 12 * completo.u + coluna * completo.mix(completo.blocoFechado + 20 * completo.u, completo.blocoAberto + 16 * completo.u)
                y: fileira * completo.mix(completo.fileiraFechada, completo.fileiraAberta)
                width: completo.mix(completo.blocoFechado, completo.blocoAberto)
                height: completo.mix(completo.fileiraFechada, completo.fileiraAberta)

                Image {
                    id: icone
                    y: completo.mix(6 * completo.u + (completo.roscaFechada - height) / 2, 12 * completo.u)
                    width: 20 * completo.u
                    height: width
                    source: Qt.resolvedUrl("../images/" + servico.modelData.chave + ".svg")
                    sourceSize: Qt.size(40 * completo.u, 40 * completo.u)
                    fillMode: Image.PreserveAspectFit
                }

                PlasmaComponents.Label {
                    id: titulo
                    x: 27 * completo.u
                    anchors.verticalCenter: icone.verticalCenter
                    opacity: completo.detalhes
                    visible: opacity > 0
                    text: servico.modelData.nome
                    font.bold: true
                }

                PlasmaComponents.Label {
                    anchors.right: parent.right
                    anchors.rightMargin: servico.espacoSeta
                    anchors.verticalCenter: icone.verticalCenter
                    opacity: completo.detalhes * 0.7
                    visible: opacity > 0 && titulo.x + titulo.implicitWidth + 6 * completo.u + implicitWidth + servico.espacoSeta <= servico.width
                    text: servico.uso.atualizado ? Formato.atualizado(servico.uso.atualizado, completo.agora) : ""
                    font: Kirigami.Theme.smallFont
                }

                Repeater {
                    model: Formato.janelas

                    Item {
                        id: medida

                        required property var modelData
                        required property int index
                        readonly property var janela: servico.uso[modelData.chave] ?? null

                        x: completo.mix(28 * completo.u + index * completo.colunaFechada, index * completo.colunaAberta)
                        y: completo.mix(6 * completo.u, 42 * completo.u)
                        width: completo.mix(completo.colunaFechada, completo.colunaAberta)
                        height: servico.height - y
                        Accessible.role: Accessible.StaticText
                        Accessible.name: servico.modelData.nome + ", " + modelData.nome + ", " + Formato.porcento(janela) + ", " + Formato.renova(janela, completo.agora) + " " + Formato.quando(janela, completo.agora)

                        Rosca {
                            id: rosca
                            anchors.horizontalCenter: parent.horizontalCenter
                            width: completo.mix(completo.roscaFechada, completo.roscaAberta)
                            height: width
                            espessura: width * completo.mix(0.096, 0.112)
                            atraso: (servico.index * 2 + medida.index) * 90
                            janela: medida.janela
                            velha: Formato.velha(servico.uso, completo.agora)
                            Component.onCompleted: entrar()
                            Connections {
                                target: completo
                                function onEntrou() { rosca.entrar(); }
                            }
                        }

                        PlasmaComponents.Label {
                            id: nome
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: rosca.height + completo.mix(1, 4) * completo.u
                            text: medida.modelData.nome
                            font: Kirigami.Theme.smallFont
                            opacity: 0.8
                        }

                        PlasmaComponents.Label {
                            id: falta
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: nome.y + completo.linha
                            opacity: completo.detalhes * 0.7
                            visible: opacity > 0
                            text: Formato.falta(medida.janela, completo.agora)
                            font: Kirigami.Theme.smallFont
                        }

                        PlasmaComponents.Label {
                            anchors.horizontalCenter: parent.horizontalCenter
                            y: falta.y + completo.linha
                            opacity: completo.detalhes
                            visible: opacity > 0
                            text: Formato.prazo(medida.janela, completo.agora)
                            font: Kirigami.Theme.smallFont
                        }

                        PlasmaCore.ToolTipArea {
                            anchors.fill: parent
                            active: completo.naMesa
                            mainText: servico.modelData.nome + ", " + medida.modelData.nome.toLowerCase()
                            subText: Formato.dica(servico.uso, medida.janela, completo.agora)
                        }
                    }
                }
            }
        }

        Kirigami.Icon {
            visible: completo.naMesa
            anchors.right: parent.right
            anchors.rightMargin: 9 * completo.u
            y: completo.mix(6 * completo.u + (completo.roscaFechada - height) / 2, 14 * completo.u)
            width: 16 * completo.u
            height: width
            source: "arrow-down"
            rotation: 180 * completo.p
            opacity: sobre.hovered ? 1 : 0.55
            Behavior on opacity {
                enabled: completo.animar
                NumberAnimation { duration: 150 }
            }
        }
    }
}
