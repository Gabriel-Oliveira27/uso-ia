pragma ComponentBehavior: Bound

import QtQuick
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.plasma5support as P5Support
import org.kde.plasma.plasmoid
import "formato.js" as Formato

PlasmoidItem {
    id: raiz

    property var dados: ({})
    property real agora: Date.now() / 1000

    readonly property bool naMesa: Plasmoid.formFactor === PlasmaCore.Types.Planar
    Plasmoid.backgroundHints: naMesa ? PlasmaCore.Types.NoBackground : PlasmaCore.Types.DefaultBackground
    preferredRepresentation: naMesa ? fullRepresentation : compactRepresentation

    toolTipMainText: "Uso de IA"
    toolTipSubText: Formato.porChaves(Formato.visiveis(dados)).map(function (s) {
        var uso = raiz.dados[s.chave] || {};
        return s.nome + ": 5 horas " + Formato.porcento(uso.cinco_horas) + ", semana " + Formato.porcento(uso.semana);
    }).join("\n")

    compactRepresentation: Compacto {
        dados: raiz.dados
        vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
        onClicked: raiz.expanded = !raiz.expanded
    }

    fullRepresentation: Completo {
        dados: raiz.dados
        id: vista
        naMesa: raiz.naMesa
        agora: raiz.agora
        aberto: Plasmoid.configuration.aberto
        iniciado: Plasmoid.configuration.iniciado
        onIniciou: Plasmoid.configuration.iniciado = true
        onAlternar: Plasmoid.configuration.aberto = !Plasmoid.configuration.aberto

        Connections {
            target: raiz
            function onExpandedChanged() {
                if (raiz.expanded && !raiz.naMesa)
                    vista.entrar();
            }
        }
    }

    P5Support.DataSource {
        engine: "executable"
        connectedSources: ["python3 \"$HOME/.local/bin/uso-ia\" ler"]
        interval: 30000
        onNewData: function (fonte, resposta) {
            raiz.agora = Date.now() / 1000;
            try {
                raiz.dados = JSON.parse(resposta.stdout);
            } catch (erro) {
                console.warn("uso-ia:", erro, resposta.stderr);
            }
        }
    }
}
