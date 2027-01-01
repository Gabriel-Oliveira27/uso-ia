#!/usr/bin/env python3
"""Instala, atualiza ou remove o Uso de IA: widget no KDE Plasma 6, aplicativo nos demais sistemas."""
import argparse
import json
import os
import re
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
WINDOWS = sys.platform == "win32"
ANTERIOR = COLETOR.with_name("uso-ia-anterior.txt")
GUARDAR = "~/.local/bin/uso-ia.cmd guardar" if WINDOWS else 'python3 "$HOME/.local/bin/uso-ia" guardar'
NOSSO = re.compile(r'uso-ia(\.cmd)?"? guardar')

if WINDOWS:
    DESTINO = Path(os.environ.get("LOCALAPPDATA", CASA / "AppData/Local")) / "uso-ia"
elif sys.platform == "darwin":
    DESTINO = CASA / "Library/Application Support/uso-ia"
else:
    DESTINO = Path(os.environ.get("XDG_DATA_HOME", CASA / ".local/share")) / "uso-ia"
VENV = DESTINO / "venv"
PYTHON = VENV / ("Scripts/python.exe" if WINDOWS else "bin/python")
PROGRAMA = DESTINO / "programa"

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
        return subprocess.run(comando, capture_output=True, text=True, encoding="utf-8", errors="replace")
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
    ajustes = json.loads(arquivo.read_text(encoding="utf-8-sig"))
    if not isinstance(ajustes, dict):
        raise ValueError("o conteúdo não é um objeto")
    return ajustes


def gravar_ajustes(arquivo, ajustes):
    alvo = arquivo.resolve()
    copia = alvo.with_name(alvo.name + ".antes-uso-ia")
    if alvo.exists() and not copia.exists():
        shutil.copy2(alvo, copia)
    provisorio = alvo.with_name(alvo.name + ".uso-ia.tmp")
    provisorio.write_text(json.dumps(ajustes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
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
    if NOSSO.search(atual):
        print("Claude Code: já estava ligado.")
        return
    comando = GUARDAR
    if atual and WINDOWS:
        ANTERIOR.write_text(atual, encoding="utf-8")
        comando = f"{GUARDAR} --anterior"
    elif atual:
        comando = f"{GUARDAR} --junto {shlex.quote(atual)}"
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
    if resto == ["--anterior"] and ANTERIOR.exists():
        resto = ["--junto", ANTERIOR.read_text(encoding="utf-8")]
    if len(resto) == 2 and resto[0] == "--junto":
        ajustes["statusLine"] = {**linha, "command": resto[1]}
    else:
        del ajustes["statusLine"]
    gravar_ajustes(arquivo, ajustes)
    print("Claude Code: linha de status como era antes.")


def tem_plasma():
    return bool(sys.platform == "linux" and shutil.which("kpackagetool6")
                and "KDE" in os.environ.get("XDG_CURRENT_DESKTOP", "KDE"))


def instalar(opcoes):
    por_coletor()
    if not opcoes.so_coletor:
        (instalar_aplicativo if opcoes.aplicativo or not tem_plasma() else instalar_widget)(opcoes)
    ligar_claude()
    if not (opcoes.so_coletor or opcoes.sem_recarregar):
        (abrir_aplicativo if opcoes.aplicativo or not tem_plasma() else mostrar_widget)(opcoes)


def por_coletor():
    COLETOR.parent.mkdir(parents=True, exist_ok=True)
    provisorio = COLETOR.with_name("uso-ia.tmp")
    shutil.copyfile(RAIZ / "coletor/uso-ia", provisorio)
    provisorio.chmod(0o755)
    provisorio.replace(COLETOR)
    if WINDOWS:
        python = sys.executable.replace(str(CASA), "%USERPROFILE%")
        COLETOR.with_suffix(".cmd").write_text(f'@"{python}" "%~dp0uso-ia" %*\n', encoding="utf-8")
    print(f"Coletor: {COLETOR}")


def instalar_widget(opcoes):
    opcoes.existia = existia = (WIDGETS / WIDGET).is_dir()
    r = rodar("kpackagetool6", "--type", "Plasma/Applet",
              "--upgrade" if existia else "--install", str(RAIZ / "plasmoide"))
    if r.returncode:
        sys.exit("O Plasma recusou o widget:\n" + (r.stderr or r.stdout))
    print("Widget: " + ("atualizado." if existia else "instalado."))


def mostrar_widget(opcoes):
    existia = opcoes.existia
    if existia:
        recarregar_plasma()
    for pedido, texto, lugar in ((opcoes.na_mesa, NA_MESA, "Área de trabalho"), (opcoes.na_barra, NA_BARRA, "Barra")):
        if pedido:
            print(f"{lugar}: " + ("pronto." if script_do_plasma(texto) else "não consegui, use o menu de widgets."))
    if not (existia or opcoes.na_mesa or opcoes.na_barra):
        print('Agora adicione "Uso de IA" pelo menu de widgets do Plasma.')


def instalar_aplicativo(opcoes):
    if sys.version_info < (3, 10):
        sys.exit("O aplicativo precisa do Python 3.10 ou mais novo.")
    fechar_aplicativo()
    if not PYTHON.exists():
        shutil.rmtree(VENV, ignore_errors=True)
        r = rodar(sys.executable, "-m", "venv", str(VENV))
        if r.returncode:
            sys.exit("Não consegui criar o ambiente do Python. No Debian e no Ubuntu, instale o python3-venv.\n" + (r.stderr or r.stdout))
    print("Aplicativo: baixando o Qt, cerca de 100 MB na primeira vez.", flush=True)
    r = rodar(str(PYTHON), "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "PySide6-Essentials>=6.8,<6.13")
    if r.returncode:
        sys.exit("Não consegui baixar o Qt:\n" + (r.stderr or r.stdout))
    shutil.rmtree(PROGRAMA, ignore_errors=True)
    for pasta in ("aplicativo", "coletor", "plasmoide"):
        shutil.copytree(RAIZ / pasta, PROGRAMA / pasta, ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
    if opcoes.abrir_junto:
        rodar_aplicativo("--abrir-junto")
    print(f"Aplicativo: instalado em {DESTINO}")


def rodar_aplicativo(*partes):
    return rodar(str(PYTHON), str(PROGRAMA / "aplicativo/uso_ia.py"), *partes)


def fechar_aplicativo():
    if PYTHON.exists() and PROGRAMA.exists():
        rodar_aplicativo("--sair")
        time.sleep(1.5)


def abrir_aplicativo(opcoes):
    python = PYTHON.with_name("pythonw.exe") if WINDOWS else PYTHON
    solto = {"creationflags": 0x00000008 | 0x00000200} if WINDOWS else {"start_new_session": True}
    subprocess.Popen([str(python), str(PROGRAMA / "aplicativo/uso_ia.py")], cwd=str(DESTINO),
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **solto)
    print("Aplicativo: aberto. O botão direito mostra as opções.")


def remover_aplicativo():
    if not DESTINO.exists():
        return
    fechar_aplicativo()
    if PYTHON.exists() and PROGRAMA.exists():
        rodar_aplicativo("--limpar")
    shutil.rmtree(DESTINO, ignore_errors=True)
    print("Aplicativo: " + ("ainda há arquivos em " + str(DESTINO) if DESTINO.exists() else "removido."))


def remover(opcoes):
    desligar_claude()
    remover_aplicativo()
    tinha_widget = (WIDGETS / WIDGET).is_dir()
    if (WIDGETS / WIDGET).is_dir():
        r = rodar("kpackagetool6", "--type", "Plasma/Applet", "--remove", WIDGET)
        print("Widget: " + ("removido." if r.returncode == 0 else "não consegui remover:\n" + r.stderr))
    for arquivo in (COLETOR, COLETOR.with_suffix(".cmd"), ANTERIOR):
        arquivo.unlink(missing_ok=True)
    shutil.rmtree(CACHE, ignore_errors=True)
    print("Coletor e leituras guardadas: removidos.")
    if tinha_widget and not opcoes.sem_recarregar:
        recarregar_plasma()


def principal():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--na-mesa", action="store_true", help="põe o widget na área de trabalho")
    p.add_argument("--na-barra", action="store_true", help="põe o widget na barra")
    p.add_argument("--aplicativo", action="store_true", help="usa a janela própria mesmo no Plasma 6")
    p.add_argument("--abrir-junto", action="store_true", help="abre o aplicativo junto com o sistema")
    p.add_argument("--so-coletor", action="store_true", help="instala só o leitor e a linha de status")
    p.add_argument("--sem-recarregar", action="store_true", help="não recarrega o Plasma nem abre o aplicativo")
    p.add_argument("--remover", action="store_true", help="desfaz a instalação")
    opcoes = p.parse_args()
    for saida in (sys.stdout, sys.stderr):
        saida.reconfigure(encoding="utf-8", errors="replace")
    (remover if opcoes.remover else instalar)(opcoes)


if __name__ == "__main__":
    principal()
