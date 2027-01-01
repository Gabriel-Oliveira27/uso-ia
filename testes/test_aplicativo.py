import importlib.util
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FOTOS = os.environ.get("FOTOS")
CASA = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
for nome in ("HOME", "USERPROFILE"):
    os.environ[nome] = CASA.name
for nome in ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "CODEX_HOME"):
    os.environ.pop(nome, None)

from PySide6.QtCore import QPoint, QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

espec = importlib.util.spec_from_file_location("uso_ia", RAIZ / "aplicativo/uso_ia.py")
uso_ia = importlib.util.module_from_spec(espec)
espec.loader.exec_module(uso_ia)
app = QApplication([])


def esperar(condicao, limite=6):
    fim = time.time() + limite
    while time.time() < fim:
        app.processEvents()
        if condicao():
            return True
        time.sleep(0.01)
    return False


class Aplicativo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.avisos = []
        cls.ajustes = QSettings(str(Path(CASA.name) / "ajustes.ini"), QSettings.Format.IniFormat)
        cls.app = uso_ia.abrir(cls.ajustes)
        cls.app.motor.warnings.connect(lambda lista: cls.avisos.extend(a.toString() for a in lista))
        cls.janela = cls.app.janela
        esperar(lambda: not cls.app.ponte.lendo)
        agora = time.time()
        cls.app.ponte.relogio.stop()
        cls.app.ponte.receber({
            "claude": {"cinco_horas": {"usado": 34, "renova": agora + 4900}, "semana": {"usado": 72, "renova": agora + 300000}, "atualizado": agora - 20},
            "codex": {"cinco_horas": {"usado": 92, "renova": agora + 9000}, "semana": {"usado": 18, "renova": agora + 400000}, "atualizado": agora - 1200}})

    def clicar(self):
        ponto = QPoint(60, 30)
        QTest.mouseClick(self.janela, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, ponto)

    def fotografar(self, nome):
        esperar(lambda: False, 1.2)
        foto = self.janela.grabWindow()
        self.assertFalse(foto.isNull())
        cores = {foto.pixelColor(x, y).name() for x in range(0, foto.width(), 3) for y in range(0, foto.height(), 3)}
        self.assertGreater(len(cores), 12, "a janela saiu vazia")
        if FOTOS:
            Path(FOTOS).mkdir(parents=True, exist_ok=True)
            foto.save(str(Path(FOTOS) / f"{sys.platform}-{nome}.png"))

    def test_1_fechado(self):
        self.assertTrue(self.janela.isVisible())
        self.fotografar("fechado")

    def test_2_clique_abre_e_lembra(self):
        antes = self.janela.height()
        self.clicar()
        self.assertTrue(esperar(lambda: self.janela.height() > antes * 1.8))
        self.assertTrue(self.ajustes.value("aberto", False, type=bool))
        self.fotografar("aberto")
        esperar(lambda: False, 0.5)
        self.clicar()
        self.assertTrue(esperar(lambda: self.janela.height() == antes))

    def test_3_estreito_empilha(self):
        larga, alta = self.janela.width(), self.janela.height()
        self.janela.setWidth(int(self.janela.minimumWidth()) + 8)
        self.assertTrue(esperar(lambda: self.janela.height() > alta * 1.6))
        self.fotografar("estreito")
        self.janela.setWidth(larga)
        self.assertTrue(esperar(lambda: self.janela.height() == alta))
        self.assertFalse(self.ajustes.contains("largura"))
        self.janela.setProperty("puxada", True)
        self.janela.setWidth(larga + 20)
        self.assertTrue(esperar(lambda: self.ajustes.value("largura", 0, type=int) == larga + 20))
        self.janela.setWidth(larga)
        self.janela.setProperty("puxada", False)
        self.ajustes.remove("largura")

    def test_3a_um_servico_encolhe_e_volta(self):
        area = app.primaryScreen().availableGeometry()
        larga, os_dois = self.janela.width(), self.app.ponte.valores
        self.app.ponte.receber({"claude": os_dois["claude"], "codex": {"cinco_horas": None, "semana": None, "atualizado": None}})
        self.assertTrue(esperar(lambda: self.janela.width() < larga * 0.7))
        self.assertTrue(esperar(lambda: area.right() - self.janela.x() - self.janela.width() == 24))
        self.app.ponte.receber(os_dois)
        self.assertTrue(esperar(lambda: self.janela.width() == larga))
        self.assertFalse(self.ajustes.contains("largura"))
        self.assertFalse(self.ajustes.contains("x"))

    def test_3b_tema_escuro(self):
        app.styleHints().setColorScheme(Qt.ColorScheme.Dark)
        self.fotografar("escuro")
        app.styleHints().unsetColorScheme()

    def test_4_abre_junto_com_o_sistema(self):
        inicio = uso_ia.Inicio()
        antes = inicio.ligado()
        try:
            inicio.mudar(True)
            self.assertTrue(inicio.ligado())
            inicio.mudar(False)
            self.assertFalse(inicio.ligado())
        finally:
            inicio.mudar(antes)

    def test_5_segundo_aplicativo_chama_o_primeiro(self):
        uso_ia.CANAL = f"uso-ia-teste-{os.getpid()}"
        servidor = uso_ia.ouvir(self.app)
        self.janela.hide()
        self.assertTrue(uso_ia.avisar_o_que_esta_aberto("mostrar"))
        self.assertTrue(esperar(self.janela.isVisible))
        servidor.close()

    def test_6_sem_avisos_no_qml(self):
        self.assertEqual(self.avisos, [])


if __name__ == "__main__":
    codigo = unittest.main(exit=False, verbosity=2).result.wasSuccessful()
    sys.stdout.flush()
    os._exit(0 if codigo else 1)
