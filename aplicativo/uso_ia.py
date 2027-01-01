#!/usr/bin/env python3
"""Uso de IA em janela própria, para Windows, macOS e Linux sem o Plasma 6."""
import importlib.machinery
import importlib.util
import os
import plistlib
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import Property, QObject, QSettings, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QAction, QCursor, QIcon
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

PASTA = Path(__file__).resolve().parent
RAIZ = PASTA.parent
CANAL = "uso-ia-" + (os.environ.get("USERNAME") or os.environ.get("USER") or "pessoa")
INTERVALO = 30000


def carregar_coletor():
    caminho = str(RAIZ / "coletor/uso-ia")
    leitor = importlib.machinery.SourceFileLoader("coletor_uso_ia", caminho)
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader("coletor_uso_ia", leitor))
    leitor.exec_module(modulo)
    return modulo


def comando_de_inicio():
    python = Path(sys.executable)
    sem_console = python.with_name("pythonw.exe")
    return [str(sem_console if sem_console.exists() else python), str(PASTA / "uso_ia.py")]


class Inicio:
    """Abre o aplicativo junto com o sistema, do jeito de cada um."""

    CHAVE = r"Software\Microsoft\Windows\CurrentVersion\Run"

    def __init__(self):
        casa = Path.home()
        if sys.platform == "darwin":
            self.arquivo = casa / "Library/LaunchAgents/local.uso-ia.plist"
        else:
            self.arquivo = Path(os.environ.get("XDG_CONFIG_HOME", casa / ".config")) / "autostart/uso-ia.desktop"

    def ligado(self):
        if sys.platform != "win32":
            return self.arquivo.exists()
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, self.CHAVE) as chave:
                winreg.QueryValueEx(chave, "UsoDeIA")
            return True
        except OSError:
            return False

    def mudar(self, ligar):
        if sys.platform == "win32":
            self.mudar_no_windows(ligar)
        elif not ligar:
            self.arquivo.unlink(missing_ok=True)
        else:
            self.arquivo.parent.mkdir(parents=True, exist_ok=True)
            if sys.platform == "darwin":
                self.arquivo.write_bytes(plistlib.dumps({
                    "Label": "local.uso-ia", "ProgramArguments": comando_de_inicio(), "RunAtLoad": True}))
            else:
                python, programa = comando_de_inicio()
                self.arquivo.write_text(
                    f'[Desktop Entry]\nType=Application\nName=Uso de IA\nExec="{python}" "{programa}"\n', encoding="utf-8")

    def mudar_no_windows(self, ligar):
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, self.CHAVE) as chave:
            if ligar:
                comando = " ".join(f'"{parte}"' for parte in comando_de_inicio())
                winreg.SetValueEx(chave, "UsoDeIA", 0, winreg.REG_SZ, comando)
            else:
                try:
                    winreg.DeleteValue(chave, "UsoDeIA")
                except FileNotFoundError:
                    pass


class Ponte(QObject):
    dados_mudaram = Signal()
    ajuste_mudou = Signal()
    menu_pedido = Signal()
    leitura_pronta = Signal(object)

    def __init__(self, ajustes):
        super().__init__()
        self.ajustes = ajustes
        self.coletor = carregar_coletor()
        self.valores = {}
        self.momento = time.time()
        self.lendo = False
        self.leitura_pronta.connect(self.receber)
        self.relogio = QTimer(self, interval=INTERVALO)
        self.relogio.timeout.connect(self.ler)
        self.relogio.start()
        self.ler()

    def ler(self):
        if self.lendo:
            return
        self.lendo = True
        threading.Thread(target=self.ler_no_fundo, daemon=True).start()

    def ler_no_fundo(self):
        try:
            leitura = self.coletor.leituras()
        except Exception as erro:
            print("uso-ia:", erro, file=sys.stderr)
            leitura = None
        self.leitura_pronta.emit(leitura)

    def receber(self, leitura):
        self.lendo = False
        self.momento = time.time()
        if leitura is not None:
            self.valores = leitura
        self.dados_mudaram.emit()

    def ajuste(self, nome, padrao, tipo):
        return self.ajustes.value(nome, padrao, type=tipo)

    def mudar_ajuste(self, nome, valor):
        self.ajustes.setValue(nome, valor)
        self.ajuste_mudou.emit()

    @Slot()
    def alternar(self):
        self.mudar_ajuste("aberto", not self.ajuste("aberto", False, bool))

    @Slot()
    def pedirMenu(self):
        self.menu_pedido.emit()

    @Slot(int)
    def guardarLargura(self, largura):
        self.ajustes.setValue("largura", largura)

    @Slot(int, int)
    def guardarLugar(self, x, y):
        self.ajustes.setValue("x", x)
        self.ajustes.setValue("y", y)

    dados = Property("QVariant", lambda self: self.valores, notify=dados_mudaram)
    agora = Property(float, lambda self: self.momento, notify=dados_mudaram)
    aberto = Property(bool, lambda self: self.ajuste("aberto", False, bool), notify=ajuste_mudou)
    naFrente = Property(bool, lambda self: self.ajuste("na_frente", False, bool), notify=ajuste_mudou)
    largura = Property(int, lambda self: self.ajuste("largura", 0, int), constant=True)


class Aplicativo:
    def __init__(self, ajustes):
        self.ponte = Ponte(ajustes)
        self.inicio = Inicio()
        self.motor = QQmlApplicationEngine()
        self.motor.addImportPath(str(PASTA / "pecas"))
        self.motor.setInitialProperties({"ponte": self.ponte})
        self.motor.load(QUrl.fromLocalFile(str(PASTA / "Janela.qml")))
        if not self.motor.rootObjects():
            raise SystemExit("Não consegui abrir a janela.")
        self.janela = self.motor.rootObjects()[0]
        self.menu = self.criar_menu()
        self.ponte.menu_pedido.connect(lambda: self.menu.popup(QCursor.pos()))
        self.bandeja = QSystemTrayIcon(QIcon(str(PASTA / "icone.svg")))
        self.bandeja.setToolTip("Uso de IA")
        self.bandeja.setContextMenu(self.menu)
        self.bandeja.activated.connect(self.clique_na_bandeja)
        self.bandeja.show()
        self.posicionar()
        self.janela.widthChanged.connect(self.encostar)
        self.janela.show()

    def encostar(self):
        if not (self.ponte.ajustes.contains("x") or self.janela.property("puxada")):
            self.posicionar()

    def criar_menu(self):
        menu = QMenu()
        self.acao_mostrar = QAction("Esconder", menu, triggered=self.mostrar_ou_esconder)
        frente = QAction("Sempre na frente", menu, checkable=True, checked=self.ponte.property("naFrente"))
        frente.toggled.connect(self.mudar_frente)
        junto = QAction("Abrir junto com o sistema", menu, checkable=True, checked=self.inicio.ligado())
        junto.toggled.connect(self.inicio.mudar)
        sair = QAction("Sair", menu, triggered=QApplication.quit)
        menu.addActions([self.acao_mostrar, frente, junto])
        menu.addSeparator()
        menu.addAction(sair)
        menu.aboutToShow.connect(lambda: self.acao_mostrar.setText("Esconder" if self.janela.isVisible() else "Mostrar"))
        menu.aboutToShow.connect(lambda: self.acao_mostrar.setVisible(QSystemTrayIcon.isSystemTrayAvailable()))
        return menu

    def mudar_frente(self, ligar):
        self.ponte.mudar_ajuste("na_frente", ligar)
        self.janela.show()

    def clique_na_bandeja(self, motivo):
        if motivo == QSystemTrayIcon.ActivationReason.Trigger and sys.platform != "darwin":
            self.mostrar_ou_esconder()

    def mostrar_ou_esconder(self):
        if self.janela.isVisible():
            self.janela.hide()
        else:
            self.mostrar()

    def mostrar(self):
        self.janela.show()
        self.janela.raise_()
        self.ponte.ler()

    def posicionar(self):
        ajustes = self.ponte.ajustes
        telas = QApplication.screens()
        if ajustes.contains("x"):
            x, y = ajustes.value("x", 0, type=int), ajustes.value("y", 0, type=int)
            if any(t.availableGeometry().contains(x + 40, y + 20) for t in telas):
                self.janela.setPosition(x, y)
                return
        area = QApplication.primaryScreen().availableGeometry()
        self.janela.setPosition(area.right() - self.janela.width() - 24, area.top() + 24)


def avisar_o_que_esta_aberto(recado):
    tomada = QLocalSocket()
    tomada.connectToServer(CANAL)
    if not tomada.waitForConnected(500):
        return False
    tomada.write(recado.encode())
    tomada.waitForBytesWritten(500)
    tomada.disconnectFromServer()
    return True


def ouvir(aplicativo):
    QLocalServer.removeServer(CANAL)
    servidor = QLocalServer()

    def receber():
        tomada = servidor.nextPendingConnection()
        tomada.waitForReadyRead(500)
        recado = bytes(tomada.readAll()).decode(errors="replace")
        tomada.deleteLater()
        QApplication.quit() if recado == "sair" else aplicativo.mostrar()

    servidor.newConnection.connect(receber)
    servidor.listen(CANAL)
    return servidor


def ajustes_da_pessoa():
    return QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope, "uso-ia", "aplicativo")


def abrir(ajustes=None):
    QQuickWindow.setDefaultAlphaBuffer(True)
    return Aplicativo(ajustes or ajustes_da_pessoa())


def principal():
    app = QApplication(sys.argv[:1])
    app.setApplicationName("uso-ia")
    app.setApplicationDisplayName("Uso de IA")
    app.setQuitOnLastWindowClosed(False)
    if "--abrir-junto" in sys.argv:
        Inicio().mudar(True)
        return 0
    if "--limpar" in sys.argv:
        Inicio().mudar(False)
        Path(ajustes_da_pessoa().fileName()).unlink(missing_ok=True)
        return 0
    if avisar_o_que_esta_aberto("sair" if "--sair" in sys.argv else "mostrar") or "--sair" in sys.argv:
        return 0
    aplicativo = abrir()
    servidor = ouvir(aplicativo)
    codigo = app.exec()
    servidor.close()
    return codigo


if __name__ == "__main__":
    sys.exit(principal())
