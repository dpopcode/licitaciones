from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
RAW = DATOS / "raw"
LICITACIONES = DATOS / "licitaciones.csv"
BORRADAS = DATOS / "borradas.csv"
DESCARTADAS = DATOS / "descartadas.csv"
CANDIDATAS_CSV = DATOS / "candidatas.csv"
CANDIDATAS_XLSX = DATOS / "candidatas.xlsx"
REPUBLICACIONES = DATOS / "republicaciones.csv"
