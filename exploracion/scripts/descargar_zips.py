import os
import zipfile
from pathlib import Path

import requests

DESTINO = Path(os.environ["TEMP"]) / "licitaciones_ag001"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}
FUENTES = {
    "plataforma": (
        "https://contrataciondelsectorpublico.gob.es/sindicacion/"
        "sindicacion_643/licitacionesPerfilesContratanteCompleto3_202611.zip"
    ),
    "agregadas": (
        "https://contrataciondelsectorpublico.gob.es/sindicacion/"
        "sindicacion_1044/PlataformasAgregadasSinMenores_202611.zip"
    ),
}


def descargar_y_extraer(nombre: str, url: str) -> None:
    carpeta = DESTINO / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta_zip = DESTINO / f"{nombre}_202611.zip"

    # PLACSP rechaza User-Agent por defecto o peticiones HEAD con cierre de conexión
    with requests.get(url, headers=HEADERS, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(ruta_zip, "wb") as f:
            for trozo in resp.iter_content(chunk_size=1024 * 1024):
                if trozo:
                    f.write(trozo)

    with zipfile.ZipFile(ruta_zip, "r") as zf:
        zf.extractall(carpeta)

    archivos = sorted(carpeta.glob("*.atom"))
    print(f"{nombre}: zip={ruta_zip.stat().st_size:,} bytes, atoms={len(archivos)}")


if __name__ == "__main__":
    for nombre, url in FUENTES.items():
        descargar_y_extraer(nombre, url)
