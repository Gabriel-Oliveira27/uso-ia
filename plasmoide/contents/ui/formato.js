.pragma library

var servicos = [
    { chave: "claude", nome: "Claude" },
    { chave: "codex", nome: "Codex" }
];

var janelas = [
    { chave: "cinco_horas", nome: "5 horas", curto: "5h" },
    { chave: "semana", nome: "Semana", curto: "sem" }
];

function visiveis(dados) {
    var chaves = servicos.map(function (s) { return s.chave; });
    var comLeitura = chaves.filter(function (c) { return Boolean((dados[c] || {}).atualizado); });
    return (comLeitura.length ? comLeitura : chaves).join(",");
}

function porChaves(chaves) {
    return servicos.filter(function (s) { return chaves.split(",").indexOf(s.chave) >= 0; });
}

function entre(minimo, valor, maximo) {
    return Math.max(minimo, Math.min(maximo, valor));
}

function lida(janela) {
    return Boolean(janela) && typeof janela.usado === "number";
}

function valor(janela) {
    return lida(janela) ? Math.max(0, Math.min(100, janela.usado)) : 0;
}

function porcento(janela) {
    return lida(janela) ? Math.round(janela.usado) + "%" : "n/d";
}

function duracao(segundos) {
    var minutos = Math.max(1, Math.round(segundos / 60));
    if (minutos < 60)
        return minutos + " min";
    var horas = Math.floor(minutos / 60);
    if (horas < 24)
        return horas + "h" + (minutos % 60 ? String(minutos % 60).padStart(2, "0") : "");
    var dias = Math.floor(horas / 24);
    return dias + (dias === 1 ? " dia" : " dias");
}

function renova(janela, agora) {
    if (!janela)
        return "Sem leitura";
    if (!lida(janela) || (janela.renova && janela.renova <= agora))
        return "Já renovou";
    return janela.renova ? "Renova em " + duracao(janela.renova - agora) : "";
}

function falta(janela, agora) {
    if (!janela)
        return "sem leitura";
    if (!lida(janela) || (janela.renova && janela.renova <= agora))
        return "já renovou";
    return janela.renova ? "renova" : "";
}

function prazo(janela, agora) {
    if (!lida(janela) || !janela.renova || janela.renova <= agora)
        return "";
    var resta = janela.renova - agora;
    return resta < 86400 ? "em " + duracao(resta) : quando(janela, agora);
}

function velha(uso, agora) {
    return Boolean(uso.atualizado) && agora - uso.atualizado > 21600;
}

function dica(uso, janela, agora) {
    var linhas = [renova(janela, agora), quando(janela, agora)];
    if (uso.atualizado)
        linhas.push("Lido " + atualizado(uso.atualizado, agora));
    return linhas.filter(Boolean).join("\n");
}

function quando(janela, agora) {
    if (!janela || !lida(janela) || (janela.renova && janela.renova <= agora))
        return "";
    if (!janela.renova)
        return "";
    var data = new Date(janela.renova * 1000);
    var hoje = new Date(agora * 1000).toDateString() === data.toDateString();
    return data.toLocaleString(Qt.locale("pt_BR"), hoje ? "HH:mm" : "ddd HH:mm");
}

function atualizado(quando, agora) {
    return agora - quando < 90 ? "agora" : "há " + duracao(agora - quando);
}
