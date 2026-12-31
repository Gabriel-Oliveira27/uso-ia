"""Instala o aplicativo de verdade, confere se ele abre, fotografa a tela e remove. Só para máquina de teste."""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FOTOS = Path(os.environ.get("FOTOS", "fotos"))
sys.path.insert(0, str(RAIZ))
import instalar

if not os.environ.get("CI"):
    sys.exit("Este teste mexe na sua instalação. Ele só roda no GitHub.")


def rodar(*partes):
    r = subprocess.run([sys.executable, str(RAIZ / "instalar.py"), *partes], capture_output=True, text=True, encoding="utf-8")
    print(r.stdout, r.stderr)
    assert r.returncode == 0, "o instalador falhou"


def aberto():
    codigo = "import sys; sys.path.insert(0, sys.argv[1]); import uso_ia; from PySide6.QtCore import QCoreApplication; " \
             "a = QCoreApplication([]); sys.exit(0 if uso_ia.avisar_o_que_esta_aberto('mostrar') else 3)"
    return subprocess.run([str(instalar.PYTHON), "-c", codigo, str(instalar.PROGRAMA / "aplicativo")]).returncode == 0


def esperar(condicao, limite=30):
    fim = time.time() + limite
    while time.time() < fim:
        if condicao():
            return True
        time.sleep(0.5)
    return False


claude = Path.home() / ".claude"
claude.mkdir(exist_ok=True)
agora = int(time.time())
instalar.COLETOR.parent.mkdir(parents=True, exist_ok=True)
rodar("--aplicativo", "--abrir-junto")
entrada = {"session_id": "a", "cost": {"total_api_duration_ms": 1}, "rate_limits": {
    "five_hour": {"used_percentage": 34, "resets_at": agora + 4900}, "seven_day": {"used_percentage": 72, "resets_at": agora + 300000}}}
subprocess.run([sys.executable, str(instalar.COLETOR), "guardar"], input=json.dumps(entrada).encode(), check=True)
assert esperar(aberto), "o aplicativo não respondeu"
print("aplicativo aberto e respondendo")
time.sleep(4)
FOTOS.mkdir(exist_ok=True)
try:
    from PIL import ImageGrab
    ImageGrab.grab().save(FOTOS / f"{sys.platform}-tela.png")
except Exception as erro:
    print("sem foto da tela:", erro)
rodar("--aplicativo")
assert esperar(aberto), "o aplicativo não voltou depois de atualizar"
print("atualizou e reabriu")
rodar("--remover")
assert not instalar.DESTINO.exists(), "sobrou arquivo do aplicativo"
assert "statusLine" not in json.loads((claude / "settings.json").read_text(encoding="utf-8"))
print("removeu tudo")
