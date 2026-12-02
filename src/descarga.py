import shutil
import zipfile
from datetime import date
from pathlib import Path

import requests

import config
from src import rutas

# P2: el WAF de PLACSP responde 200 con una página "Request Rejected" a User-Agent de librerías, y corta los HEAD
CABECERAS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}
TIMEOUT = (30, 300)
TROZO = 1 << 20


class DescargaRechazada(RuntimeError):
    pass


def url_zip(fuente: str, fecha: date) -> str:
    return config.FUENTES[fuente].format(mes=fecha.strftime("%Y%m"))


def descargar_zip(url: str, destino: Path) -> Path:
    if zipfile.is_zipfile(destino):
        print(f"  ya descargado: {destino.name}")
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".part")
    with requests.get(url, headers=CABECERAS, stream=True, timeout=TIMEOUT) as respuesta:
        respuesta.raise_for_status()
        with parcial.open("wb") as archivo:
            for trozo in respuesta.iter_content(TROZO):
                archivo.write(trozo)
    if not zipfile.is_zipfile(parcial):
        inicio = parcial.read_bytes()[:200]
        parcial.unlink()
        raise DescargaRechazada(f"{url} no ha devuelto un ZIP: {inicio!r}")
    parcial.replace(destino)
    print(f"  descargado: {destino.name} ({destino.stat().st_size:,} B)")
    return destino


def extraer_atoms(zip_mensual: Path, carpeta: Path) -> list[Path]:
    if carpeta.exists():
        shutil.rmtree(carpeta)
    carpeta.mkdir(parents=True)
    with zipfile.ZipFile(zip_mensual) as archivo_zip:
        for nombre in archivo_zip.namelist():
            if nombre.endswith(".atom"):
                (carpeta / Path(nombre).name).write_bytes(archivo_zip.read(nombre))
    return sorted(carpeta.glob("*.atom"))


def descargar(fecha: date, raw: Path = rutas.RAW) -> dict[str, list[Path]]:
    atoms_por_fuente = {}
    for fuente in config.FUENTES:
        zip_mensual = descargar_zip(url_zip(fuente, fecha), raw / f"{fuente}_{fecha:%Y%m}.zip")
        atoms_por_fuente[fuente] = extraer_atoms(zip_mensual, raw / fuente)
        print(f"  {fuente}: {len(atoms_por_fuente[fuente])} archivos .atom")
    return atoms_por_fuente
