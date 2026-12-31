#!/usr/bin/env python3
"""Instala, atualiza ou remove o widget Uso de IA no KDE Plasma 6."""
import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CASA = Path.home()
WIDGET = "local.uso-ia"
COLETOR = CASA / ".local/bin/uso-ia"
WIDGETS = Path(os.environ.get("XDG_DATA_HOME", CASA / ".local/share")) / "plasma/plasmoids"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", CASA / ".cache")) / "uso-ia"
CLAUDE = Path(os.environ.get("CLAUDE_CONFIG_DIR", CASA / ".claude"))
GUARDAR = 'python3 "$HOME/.local/bin/uso-ia" guardar'

NA_MESA = """
var mesa = desktopForScreen(0);
if (!mesa.widgets("%s").length)
    mesa.addWidget("%s", screenGeometry(0).width - 360, 32, 336, 176);
""" % (WIDGET, WIDGET)
NA_BARRA = """
var barras = panels();
var tem = barras.some(function (b) { return b.widgets("%s").length > 0; });
if (!tem && barras.length)
    barras[0].addWidget("%s");
""" % (WIDGET, WIDGET)


def rodar(*comando):
    try:
        return subprocess.run(comando, capture_output=True, text=True)
    except FileNotFoundError as erro:
        return subprocess.CompletedProcess(comando, 127, "", str(erro))


def script_do_plasma(texto):
    return rodar("busctl", "--user", "call", "org.kde.plasmashell", "/PlasmaShell",
                 "org.kde.PlasmaShell", "evaluateScript", "s", texto).returncode == 0


def recarregar_plasma():
    if rodar("systemctl", "--user", "restart", "plasma-plasmashell.service").returncode:
        print("Aviso: não consegui recarregar o Plasma. Saia da sessão e entre de novo.")
        return
    for _ in range(40):
        if script_do_plasma("print(1)"):
            return
        time.sleep(0.5)
    print("Aviso: o Plasma não respondeu depois de recarregar.")


def ler_ajustes(arquivo):
    if not arquivo.exists():
        return {}
    ajustes = json.loads(arquivo.read_text())
    if not isinstance(ajustes, dict):
        raise ValueError("o conteúdo não é um objeto")
    return ajustes


def gravar_ajustes(arquivo, ajustes):
    alvo = arquivo.resolve()
    copia = alvo.with_name(alvo.name + ".antes-uso-ia")
    if alvo.exists() and not copia.exists():
        shutil.copy2(alvo, copia)
    provisorio = alvo.with_name(alvo.name + ".uso-ia.tmp")
    provisorio.write_text(json.dumps(ajustes, indent=2, ensure_ascii=False) + "\n")
    if alvo.exists():
        shutil.copymode(alvo, provisorio)
    provisorio.replace(alvo)


def ligar_claude():
    if not CLAUDE.is_dir():
        print("Claude Code: não encontrado, etapa pulada.")
        return
    arquivo = CLAUDE / "settings.json"
    try:
        ajustes = ler_ajustes(arquivo)
    except ValueError as erro:
        print(f"Claude Code: {arquivo} tem erro ({erro}). Não mexi nele.")
        return
    linha = ajustes.get("statusLine") or {}
    atual = linha.get("command", "")
    if atual.startswith(GUARDAR):
        print("Claude Code: já estava ligado.")
        return
    comando = f"{GUARDAR} --junto {shlex.quote(atual)}" if atual else GUARDAR
    ajustes["statusLine"] = {**linha, "type": "command", "command": comando}
    gravar_ajustes(arquivo, ajustes)
    print("Claude Code: ligado" + (", mantendo a sua linha de status." if atual else "."))


def desligar_claude():
    arquivo = CLAUDE / "settings.json"
    try:
        ajustes = ler_ajustes(arquivo)
    except ValueError as erro:
        print(f"Claude Code: {arquivo} tem erro ({erro}). Tire a statusLine à mão.")
        return
    linha = ajustes.get("statusLine") or {}
    atual = linha.get("command", "")
    if not atual.startswith(GUARDAR):
        return
    resto = shlex.split(atual[len(GUARDAR):])
    if len(resto) == 2 and resto[0] == "--junto":
        ajustes["statusLine"] = {**linha, "command": resto[1]}
    else:
        del ajustes["statusLine"]
    gravar_ajustes(arquivo, ajustes)
    print("Claude Code: linha de status como era antes.")


def instalar(opcoes):
    if not shutil.which("kpackagetool6"):
        sys.exit("Falta o kpackagetool6. Este widget precisa do KDE Plasma 6.")
    COLETOR.parent.mkdir(parents=True, exist_ok=True)
    provisorio = COLETOR.with_name("uso-ia.tmp")
    shutil.copyfile(RAIZ / "coletor/uso-ia", provisorio)
    provisorio.chmod(0o755)
    provisorio.replace(COLETOR)
    print(f"Coletor: {COLETOR}")

    existia = (WIDGETS / WIDGET).is_dir()
    r = rodar("kpackagetool6", "--type", "Plasma/Applet",
              "--upgrade" if existia else "--install", str(RAIZ / "plasmoide"))
    if r.returncode:
        sys.exit("O Plasma recusou o widget:\n" + (r.stderr or r.stdout))
    print("Widget: " + ("atualizado." if existia else "instalado."))
    ligar_claude()

    if opcoes.sem_recarregar:
        return
    if existia:
        recarregar_plasma()
    for pedido, texto, lugar in ((opcoes.na_mesa, NA_MESA, "Área de trabalho"), (opcoes.na_barra, NA_BARRA, "Barra")):
        if pedido:
            print(f"{lugar}: " + ("pronto." if script_do_plasma(texto) else "não consegui, use o menu de widgets."))
    if not (existia or opcoes.na_mesa or opcoes.na_barra):
        print('Agora adicione "Uso de IA" pelo menu de widgets do Plasma.')


def remover(opcoes):
    desligar_claude()
    if (WIDGETS / WIDGET).is_dir():
        r = rodar("kpackagetool6", "--type", "Plasma/Applet", "--remove", WIDGET)
        print("Widget: " + ("removido." if r.returncode == 0 else "não consegui remover:\n" + r.stderr))
    COLETOR.unlink(missing_ok=True)
    shutil.rmtree(CACHE, ignore_errors=True)
    print("Coletor e leituras guardadas: removidos.")
    if not opcoes.sem_recarregar:
        recarregar_plasma()


def principal():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--na-mesa", action="store_true", help="põe o widget na área de trabalho")
    p.add_argument("--na-barra", action="store_true", help="põe o widget na barra")
    p.add_argument("--sem-recarregar", action="store_true", help="não mexe no Plasma que está aberto")
    p.add_argument("--remover", action="store_true", help="desfaz a instalação")
    opcoes = p.parse_args()
    (remover if opcoes.remover else instalar)(opcoes)


if __name__ == "__main__":
    principal()
