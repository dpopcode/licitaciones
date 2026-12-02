from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
RAW = DATOS / "raw"
LICITACIONES = DATOS / "licitaciones.csv"
BORRADAS = DATOS / "borradas.csv"
DESCARTADAS = DATOS / "descartadas.csv"
