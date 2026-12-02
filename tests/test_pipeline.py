import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

import config
from src import pipeline

RAIZ = Path(__file__).resolve().parent.parent


def test_todo_ejecuta_los_pasos_en_orden(capsys):
    assert pipeline.main(["--fecha", "2026-11-24"]) == 0
    cabeceras = [linea for linea in capsys.readouterr().out.splitlines() if linea.startswith("[")]
    assert cabeceras == [f"[{nombre}] 2026-11-24" for nombre in pipeline.PASOS]


def test_un_paso_suelto(capsys):
    assert pipeline.main(["--paso", "filtrar", "--fecha", "2026-11-24"]) == 0
    salida = capsys.readouterr().out
    assert "[filtrar] 2026-11-24" in salida
    assert "[descargar]" not in salida


def test_fecha_por_defecto_es_la_de_config(monkeypatch):
    recibidas = []
    monkeypatch.setitem(pipeline.PASOS, "web", recibidas.append)
    pipeline.main(["--paso", "web"])
    assert recibidas == [date.fromisoformat(config.FECHA)]


@pytest.mark.parametrize(
    "argumentos",
    [["--fecha", "24/11/2026"], ["--fecha", "2026-02-30"], ["--paso", "inexistente"]],
)
def test_argumentos_invalidos_terminan_con_error(argumentos, capsys):
    with pytest.raises(SystemExit) as salida:
        pipeline.main(argumentos)
    assert salida.value.code == 2


def test_se_ejecuta_como_modulo():
    resultado = subprocess.run(
        [sys.executable, "-m", "src.pipeline", "--fecha", "2026-11-24"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    assert "[web] 2026-11-24" in resultado.stdout
