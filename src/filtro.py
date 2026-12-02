import csv
import re
from datetime import date
from pathlib import Path

import pandas as pd

import config
from src import rutas
from src.modelos import Licitacion
from src.parser import a_fila, cargar_licitaciones, guardar_csv

COLUMNAS_REVISION = ("excluir", "motivo_exclusion")
COLUMNAS_CANDIDATAS = (
    *COLUMNAS_REVISION,
    "motivo_tematica",
    "probable_falso_positivo",
    "avisos",
    *Licitacion.model_fields,
)
COLUMNAS_REPUBLICACIONES = ("motivo", "motivo_tematica", *Licitacion.model_fields)
ANCHO_MAXIMO_COLUMNA = 60


def motivo_tematica(licitacion: Licitacion) -> str:
    for cpv in licitacion.cpvs:
        if cpv.startswith(config.CPV_PREFIJOS):
            return f"CPV {cpv}"
    coincidencia = re.search(config.PALABRAS_CLAVE, licitacion.titulo, re.IGNORECASE)
    return f"palabra clave: {coincidencia.group(0)}" if coincidencia else ""


def es_tematica(licitacion: Licitacion) -> bool:
    return bool(motivo_tematica(licitacion))


def probable_falso_positivo(licitacion: Licitacion) -> bool:
    # D6: la regla de contexto solo marca para la revisión; nunca excluye
    if any(cpv.startswith(config.CPV_PREFIJOS) for cpv in licitacion.cpvs):
        return False
    return not re.search(config.PALABRAS_CLAVE_CON_CONTEXTO, licitacion.titulo, re.IGNORECASE)


def importe_admisible(licitacion: Licitacion) -> bool:
    # D2: sin importe en el XML no se puede descartar; pasa a revisión con aviso
    return licitacion.importe_sin_iva is None or licitacion.importe_sin_iva < config.IMPORTE_MAX_SIN_IVA


def motivos_republicacion(licitacion: Licitacion, dia: date) -> list[str]:
    primera, otros = licitacion.fecha_anuncio, licitacion.fechas_otros_medios
    if primera == dia:
        if otros and otros[0] < dia:
            return [f"fecha distinta según el medio: primer anuncio en otro medio el {otros[0]}"]
        return []
    if dia in licitacion.fechas_republicacion:
        return [f"republicación: primer anuncio en el perfil el {primera}"]
    if dia in otros:
        if otros[0] == dia and (primera is None or primera > dia):
            return [f"fecha distinta según el medio: anuncio en el perfil el {primera or 'sin fecha'}"]
        if primera is not None and primera < dia:
            return [f"anuncio en otro medio el día; primer anuncio en el perfil el {primera}"]
    return []


def avisos(licitacion: Licitacion, dia: date, borradas: dict[str, str]) -> str:
    lista = []
    if licitacion.importe_sin_iva is None:
        lista.append("sin importe sin IVA en el XML")
    if licitacion.estado == "ANUL":
        lista.append("estado ANUL")
    if licitacion.id_entry in borradas:
        lista.append(f"borrada del feed ({borradas[licitacion.id_entry]})")
    lista += [f"también en republicaciones.csv: {m}" for m in motivos_republicacion(licitacion, dia)]
    return "; ".join(lista)


def leer_borradas(ruta: Path) -> dict[str, str]:
    if not ruta.exists():
        return {}
    with ruta.open(encoding="utf-8", newline="") as archivo:
        return {fila["id_entry"]: fila["tipo"] for fila in csv.DictReader(archivo)}


def revision_previa(xlsx: Path) -> dict[str, dict[str, object]]:
    if not xlsx.exists():
        return {}
    hoja = pd.read_excel(xlsx, dtype=object).fillna("")
    return {fila["id_entry"]: {c: fila[c] for c in COLUMNAS_REVISION} for _, fila in hoja.iterrows()}


def fila_candidata(
    licitacion: Licitacion, dia: date, borradas: dict[str, str], revision: dict[str, dict[str, object]]
) -> dict[str, object]:
    previa = revision.get(licitacion.id_entry, {"excluir": False, "motivo_exclusion": ""})
    return {
        **previa,
        "motivo_tematica": motivo_tematica(licitacion),
        "probable_falso_positivo": probable_falso_positivo(licitacion),
        "avisos": avisos(licitacion, dia, borradas),
        **a_fila(licitacion),
    }


def guardar_xlsx(filas: list[dict[str, object]], ruta: Path) -> None:
    hoja = pd.DataFrame(filas, columns=list(COLUMNAS_CANDIDATAS))
    with pd.ExcelWriter(ruta, engine="openpyxl") as libro:
        hoja.to_excel(libro, index=False, sheet_name="candidatas")
        celdas = libro.sheets["candidatas"]
        celdas.freeze_panes = "A2"
        celdas.auto_filter.ref = celdas.dimensions
        for columna in celdas.columns:
            ancho = max(len(str(celda.value or "")) for celda in columna)
            celdas.column_dimensions[columna[0].column_letter].width = min(ancho + 2, ANCHO_MAXIMO_COLUMNA)


def filtrar(
    fecha: date,
    licitaciones_csv: Path = rutas.LICITACIONES,
    borradas_csv: Path = rutas.BORRADAS,
    candidatas_csv: Path = rutas.CANDIDATAS_CSV,
    candidatas_xlsx: Path = rutas.CANDIDATAS_XLSX,
    republicaciones_csv: Path = rutas.REPUBLICACIONES,
) -> list[Licitacion]:
    relevantes = [
        lic for lic in cargar_licitaciones(licitaciones_csv) if es_tematica(lic) and importe_admisible(lic)
    ]
    relevantes.sort(key=lambda lic: (lic.fuente, lic.organo, lic.expediente))
    candidatas = sorted(
        (lic for lic in relevantes if lic.fecha_anuncio == fecha), key=probable_falso_positivo
    )
    borradas = leer_borradas(borradas_csv)
    revision = revision_previa(candidatas_xlsx)

    filas = [fila_candidata(lic, fecha, borradas, revision) for lic in candidatas]
    guardar_csv(filas, COLUMNAS_CANDIDATAS, candidatas_csv)
    guardar_xlsx(filas, candidatas_xlsx)

    republicaciones = [
        {"motivo": "; ".join(motivos), "motivo_tematica": motivo_tematica(lic), **a_fila(lic)}
        for lic in relevantes
        if (motivos := motivos_republicacion(lic, fecha))
    ]
    guardar_csv(republicaciones, COLUMNAS_REPUBLICACIONES, republicaciones_csv)
    print(f"  {len(candidatas)} candidatas; {len(republicaciones)} en republicaciones.csv para revisión")
    return candidatas
