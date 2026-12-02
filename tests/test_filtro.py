import csv
from datetime import date

import pandas as pd
import pytest

from src import filtro
from src.modelos import Licitacion
from src.parser import a_fila, guardar_csv

DIA = date(2026, 11, 24)


def licitacion(numero: str = "1", **cambios) -> Licitacion:
    datos = {
        "fuente": "plataforma",
        "id_entry": f"https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/{numero}",
        "actualizado": "2026-11-24T10:00:00.000+01:00",
        "expediente": f"EXP-{numero}",
        "organo": "Ayuntamiento",
        "titulo": "Servicio de limpieza",
        "importe_sin_iva": 50_000,
        "cpvs": ["72400000"],
        "fecha_anuncio": DIA,
    }
    return Licitacion(**(datos | cambios))


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({"cpvs": ["90000000", "48000000"]}, "CPV 48000000"),
        ({"cpvs": ["90000000"], "titulo": "Desarrollo de una App municipal"}, "palabra clave: Desarrollo"),
        (
            {"cpvs": ["90000000"], "titulo": "Mantenimiento de la sede electrónica"},
            "palabra clave: sede electrónica",
        ),
        ({"cpvs": ["90000000"], "titulo": "Suministro de mapas"}, ""),
        ({"cpvs": ["90000000"], "titulo": "Compra de una impresora con IA"}, "palabra clave: IA"),
        ({"cpvs": ["90000000"], "titulo": "Material de ofIAcina"}, ""),
    ],
)
def test_motivo_tematica(cambios, esperado):
    assert filtro.motivo_tematica(licitacion(**cambios)) == esperado


@pytest.mark.parametrize(
    ("importe", "admisible"), [(69_999.99, True), (70_000, False), (120_000, False), (None, True)]
)
def test_importe_admisible(importe, admisible):
    assert filtro.importe_admisible(licitacion(importe_sin_iva=importe)) is admisible


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({}, []),
        (
            {"fechas_otros_medios": [date(2026, 11, 20)]},
            ["fecha distinta según el medio: primer anuncio en otro medio el 2026-11-20"],
        ),
        ({"fechas_otros_medios": [DIA]}, []),
        (
            {
                "fecha_anuncio": date(2026, 10, 27),
                "fechas_republicacion": [DIA],
                "fechas_otros_medios": [DIA],
            },
            ["republicación: primer anuncio en el perfil el 2026-10-27"],
        ),
        (
            {"fecha_anuncio": date(2026, 10, 27), "fechas_otros_medios": [DIA]},
            ["anuncio en otro medio el día; primer anuncio en el perfil el 2026-10-27"],
        ),
        (
            {"fecha_anuncio": date(2026, 11, 25), "fechas_otros_medios": [DIA]},
            ["fecha distinta según el medio: anuncio en el perfil el 2026-11-25"],
        ),
        ({"fecha_anuncio": date(2026, 11, 20), "fechas_republicacion": [date(2026, 11, 23)]}, []),
    ],
)
def test_motivos_republicacion(cambios, esperado):
    assert filtro.motivos_republicacion(licitacion(**cambios), DIA) == esperado


@pytest.mark.parametrize(
    ("cambios", "esperado"),
    [
        ({}, False),
        ({"cpvs": ["90000000"], "titulo": "Desarrollo de una aplicación de citas"}, False),
        ({"cpvs": ["90000000"], "titulo": "Plataforma de gestión de expedientes"}, False),
        ({"cpvs": ["90000000"], "titulo": "Suministro de una plataforma para la gestión de clubs"}, False),
        ({"cpvs": ["90000000"], "titulo": "Fondo Europeo de Desarrollo Regional"}, True),
        ({"cpvs": ["90000000"], "titulo": "Alquiler de plataformas elevadoras"}, True),
        ({"cpvs": ["72000000"], "titulo": "Fondo Europeo de Desarrollo Regional"}, False),
    ],
)
def test_probable_falso_positivo(cambios, esperado):
    assert filtro.probable_falso_positivo(licitacion(**cambios)) is esperado


def test_la_regla_de_contexto_no_excluye():
    sin_contexto = licitacion(cpvs=["90000000"], titulo="Alquiler de plataformas elevadoras")
    assert filtro.es_tematica(sin_contexto)


@pytest.fixture
def entorno(tmp_path):
    licitaciones = [
        licitacion("1"),
        licitacion("2", importe_sin_iva=70_000),
        licitacion("3", cpvs=["90000000"]),
        licitacion("4", fecha_anuncio=date(2026, 10, 1), fechas_republicacion=[DIA]),
        licitacion("5", fecha_anuncio=date(2026, 11, 23)),
        licitacion("6", fuente="agregadas", importe_sin_iva=None, estado="ANUL"),
        licitacion("7", fechas_otros_medios=[date(2026, 11, 20)]),
        licitacion(
            "8", fuente="agregadas", cpvs=["90000000"], titulo="Obras cofinanciadas por el FEDER (Desarrollo)"
        ),
    ]
    rutas = {
        "licitaciones_csv": tmp_path / "licitaciones.csv",
        "borradas_csv": tmp_path / "borradas.csv",
        "candidatas_csv": tmp_path / "candidatas.csv",
        "candidatas_xlsx": tmp_path / "candidatas.xlsx",
        "republicaciones_csv": tmp_path / "republicaciones.csv",
    }
    guardar_csv(map(a_fila, licitaciones), Licitacion.model_fields, rutas["licitaciones_csv"])
    guardar_csv(
        [{"fuente": "agregadas", "id_entry": licitaciones[5].id_entry, "cuando": "", "tipo": "ANULADA"}],
        ("fuente", "id_entry", "cuando", "tipo"),
        rutas["borradas_csv"],
    )
    return rutas


def leer_csv(ruta):
    with ruta.open(encoding="utf-8", newline="") as archivo:
        return list(csv.DictReader(archivo))


def numeros(filas):
    return [fila["id_entry"].rsplit("/", 1)[1] for fila in filas]


def test_filtrar_separa_candidatas_y_republicaciones(entorno):
    candidatas = filtro.filtrar(DIA, **entorno)

    assert [lic.expediente for lic in candidatas] == ["EXP-6", "EXP-1", "EXP-7", "EXP-8"]
    filas = leer_csv(entorno["candidatas_csv"])
    assert numeros(filas) == ["6", "1", "7", "8"]
    assert [fila["probable_falso_positivo"] for fila in filas] == ["False", "False", "False", "True"]
    assert filas[0]["avisos"] == "sin importe sin IVA en el XML; estado ANUL; borrada del feed (ANULADA)"
    assert filas[2]["avisos"].startswith("también en republicaciones.csv: fecha distinta según el medio")
    assert numeros(leer_csv(entorno["republicaciones_csv"])) == ["4", "7"]
    assert list(pd.read_excel(entorno["candidatas_xlsx"]).columns) == list(filtro.COLUMNAS_CANDIDATAS)


def test_volver_a_filtrar_conserva_la_revision_humana(entorno):
    filtro.filtrar(DIA, **entorno)
    hoja = pd.read_excel(entorno["candidatas_xlsx"], dtype=object)
    hoja.loc[hoja["expediente"] == "EXP-1", ["excluir", "motivo_exclusion"]] = [True, "no es software"]
    hoja.to_excel(entorno["candidatas_xlsx"], index=False)

    filtro.filtrar(DIA, **entorno)

    revisada = pd.read_excel(entorno["candidatas_xlsx"]).set_index("expediente")
    assert bool(revisada.loc["EXP-1", "excluir"]) is True
    assert revisada.loc["EXP-1", "motivo_exclusion"] == "no es software"
    assert bool(revisada.loc["EXP-7", "excluir"]) is False
