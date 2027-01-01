import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
WINDOWS = sys.platform == "win32"
PLASMA = bool(sys.platform == "linux" and shutil.which("kpackagetool6"))
RESUMO = "5h 12% | semana 30%" if WINDOWS else "5h 12% · semana 30%"
CONCHAS = [["sh", "-c"]]
if WINDOWS:
    CONCHAS = [["powershell", "-NoProfile", "-Command"], [r"C:\Program Files\Git\bin\bash.exe", "-c"]]


class Projeto(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self.pasta.cleanup)
        self.casa = Path(self.pasta.name)
        fora = ("XDG_", "CLAUDE_", "CODEX_")
        self.ambiente = {k: v for k, v in os.environ.items() if not k.startswith(fora)}
        unidade, resto = os.path.splitdrive(str(self.casa))
        self.ambiente.update(HOME=str(self.casa), USERPROFILE=str(self.casa), HOMEDRIVE=unidade, HOMEPATH=resto,
                             LOCALAPPDATA=str(self.casa / "AppData/Local"), PYTHONUTF8="1", XDG_CURRENT_DESKTOP="KDE")
        self.ajustes = self.casa / ".claude/settings.json"

    def rodar(self, *comando, entrada=None):
        return subprocess.run(comando, env=self.ambiente, input=entrada, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)

    def coletor(self, *partes, entrada=None):
        return self.rodar(sys.executable, str(RAIZ / "coletor/uso-ia"), *partes, entrada=entrada)

    def instalar(self, *partes):
        extra = [] if PLASMA else ["--so-coletor"]
        return self.rodar(sys.executable, "-B", str(RAIZ / "instalar.py"), "--sem-recarregar", *extra, *partes)

    def leitura(self):
        return json.loads(self.coletor("ler").stdout)

    def status(self, usado, sessao="a", marca=1, renova=None):
        fim = renova or int(time.time()) + 3600
        return json.dumps({"session_id": sessao, "cost": {"total_api_duration_ms": marca}, "rate_limits": {
            "five_hour": {"used_percentage": usado, "resets_at": fim},
            "seven_day": {"used_percentage": 30, "resets_at": fim + 90000}}})

    def escrever_ajustes(self, texto):
        self.ajustes.parent.mkdir()
        self.ajustes.write_text(texto)

    def test_claude(self):
        self.assertEqual(self.coletor("guardar", entrada=self.status(12)).stdout.strip(), RESUMO)
        self.assertEqual(self.leitura()["claude"]["cinco_horas"]["usado"], 12)

    def test_sessao_parada_nao_volta_o_numero(self):
        fim = int(time.time()) + 3600
        self.coletor("guardar", entrada=self.status(40, "nova", 9, fim))
        self.coletor("guardar", entrada=self.status(10, "parada", 1, fim))
        self.assertEqual(self.leitura()["claude"]["cinco_horas"]["usado"], 40)

    def test_codex(self):
        pasta = self.casa / ".codex/sessions/2026/01/01"
        pasta.mkdir(parents=True)
        fim = int(time.time()) + 900
        registro = {"timestamp": "2026-01-01T10:00:00Z", "payload": {"rate_limits": {
            "primary": {"used_percent": 21, "window_minutes": 300, "resets_at": fim},
            "secondary": {"used_percent": 7, "window_minutes": 10080, "resets_at": fim}}}}
        (pasta / "a.jsonl").write_text(json.dumps(registro) + "\nlinha quebrada\n")
        self.assertEqual(self.leitura()["codex"]["cinco_horas"]["usado"], 21)
        self.assertEqual(self.leitura()["codex"]["semana"]["usado"], 7)

    def test_sem_nada(self):
        self.assertIsNone(self.leitura()["claude"]["atualizado"])
        self.assertEqual(self.coletor("guardar", entrada="x").returncode, 0)
        self.assertEqual(self.coletor("guardar", entrada="[1]").returncode, 0)

    def test_instala_e_remove(self):
        self.escrever_ajustes('{"model": "x"}')
        for _ in range(2):
            r = self.instalar()
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((self.casa / ".local/share/plasma/plasmoids/local.uso-ia/metadata.json").exists(), PLASMA)
        comando = json.loads(self.ajustes.read_text())["statusLine"]["command"]
        for concha in CONCHAS:
            with self.subTest(concha=concha[0]):
                r = self.rodar(*concha, comando, entrada=self.status(12))
                self.assertEqual(r.stdout.strip(), RESUMO, r.stderr)
        self.assertEqual(self.instalar("--remover").returncode, 0)
        self.assertEqual(json.loads(self.ajustes.read_text()), {"model": "x"})
        self.assertFalse((self.casa / ".local/bin/uso-ia").exists())
        self.assertFalse((self.casa / ".local/share/plasma/plasmoids/local.uso-ia").exists())

    @unittest.skipUnless(WINDOWS, "só no Windows")
    def test_mantem_a_linha_de_status_no_windows(self):
        antes = {"statusLine": {"type": "command", "command": "echo 'minha linha'"}}
        self.escrever_ajustes(json.dumps(antes))
        self.instalar()
        comando = json.loads(self.ajustes.read_text())["statusLine"]["command"]
        for numero, concha in enumerate(CONCHAS, 1):
            with self.subTest(concha=concha[0]):
                r = self.rodar(*concha, comando, entrada=self.status(12 + numero, marca=numero))
                self.assertEqual(r.stdout.strip(), "minha linha", r.stderr)
                self.assertEqual(self.leitura()["claude"]["cinco_horas"]["usado"], 12 + numero)
        self.instalar("--remover")
        self.assertEqual(json.loads(self.ajustes.read_text()), antes)

    @unittest.skipIf(WINDOWS, "usa o sh")
    def test_mantem_a_linha_de_status_da_pessoa(self):
        antes = {"statusLine": {"type": "command", "command": "printf 'eu: '; wc -c | tr -d ' '", "padding": 1}}
        self.escrever_ajustes(json.dumps(antes))
        self.instalar()
        depois = json.loads(self.ajustes.read_text())["statusLine"]
        self.assertEqual(depois["padding"], 1)
        entrada = self.status(12)
        resposta = self.rodar("sh", "-c", depois["command"], entrada=entrada).stdout.strip()
        self.assertEqual(resposta, f"eu: {len(entrada)}")
        self.assertEqual(self.leitura()["claude"]["cinco_horas"]["usado"], 12)
        self.instalar("--remover")
        self.assertEqual(json.loads(self.ajustes.read_text()), antes)

    def test_nao_mexe_em_ajuste_quebrado(self):
        self.escrever_ajustes("{quebrado")
        self.assertIn("Não mexi", self.instalar().stdout)
        self.assertEqual(self.ajustes.read_text(), "{quebrado")


if __name__ == "__main__":
    unittest.main()
