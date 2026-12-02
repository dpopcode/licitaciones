import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

import config
from src import pipeline

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture
def ejecutados(monkeypatch):
    registro = []
    for nombre in pipeline.PASOS:
        monkeypatch.setitem(
            pipeline.PASOS, nombre, lambda fecha, nombre=nombre: registro.append((nombre, fecha))
        )
    return registro


def test_todo_ejecuta_los_pasos_en_orden(ejecutados):
    assert pipeline.main(["--fecha", "2026-11-24"]) == 0
    assert ejecutados == [(nombre, date(2026, 11, 24)) for nombre in pipeline.PASOS]


def test_un_paso_suelto(ejecutados, capsys):
    assert pipeline.main(["--paso", "filtrar", "--fecha", "2026-11-24"]) == 0
    assert ejecutados == [("filtrar", date(2026, 11, 24))]
    assert "[filtrar] 2026-11-24" in capsys.readouterr().out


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
        [sys.executable, "-m", "src.pipeline", "--fecha", "2026-11-24", "--paso", "web"],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        check=False,
    )
    assert resultado.returncode == 0, resultado.stderr
    assert "[web] 2026-11-24" in resultado.stdout
