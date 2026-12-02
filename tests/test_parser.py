import shutil
from datetime import date
from pathlib import Path

import pytest

from src.parser import cargar_licitaciones, leer_atom, leer_borradas, leer_entradas, parsear, ultima_version

RAIZ = Path(__file__).resolve().parent.parent
MUESTRAS = RAIZ / "exploracion" / "muestras"
PLATAFORMA = next(MUESTRAS.glob("plataforma_*.atom"))
AGREGADAS_DIC = next(MUESTRAS.glob("agregadas_*_20261201_*.atom"))
AGREGADAS_NOV = next(MUESTRAS.glob("agregadas_*_20261110_*.atom"))
CPV_SOLO_EN_LOTE = RAIZ / "tests" / "fixtures" / "cpv_72_solo_en_lote.atom"
SIN_EXPEDIENTE = RAIZ / "tests" / "fixtures" / "sin_expediente.atom"
DIA = date(2026, 11, 24)


def buscar(licitaciones, numero: str):
    (encontrada,) = [lic for lic in licitaciones if lic.id_entry.endswith(f"/{numero}")]
    return encontrada


@pytest.fixture(scope="module")
def plataforma():
    return leer_atom(PLATAFORMA, "plataforma")


@pytest.fixture(scope="module")
def agregadas():
    return leer_atom(AGREGADAS_DIC, "agregadas")


def test_campos_basicos_de_plataforma(plataforma):
    lic = buscar(plataforma, "20787996")
    assert lic.fuente == "plataforma"
    assert lic.actualizado == "2026-11-24T11:16:58.170+01:00"
    assert lic.expediente == "CP00155/2026"
    assert lic.organo.startswith("Secretaría General de ASEPEYO")
    assert lic.titulo.startswith("Servicio de publicación de ofertas de trabajo")
    assert lic.enlace.startswith("https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion")
    assert (lic.importe_sin_iva, lic.importe_con_iva) == (53170.0, 64335.7)
    assert lic.cpvs == ["72400000"]
    assert lic.estado == "PUB"
    assert (lic.fin_plazo_fecha, lic.fin_plazo_hora) == (date(2026, 12, 3), "14:00:00")
    assert "GetDocumentByIdServlet" in lic.url_pcap
    assert "GetDocumentByIdServlet" in lic.url_ppt


def test_fecha_anuncio_es_la_primera_del_perfil(plataforma):
    lic = buscar(plataforma, "20787996")
    assert lic.fecha_anuncio == date(2026, 10, 27)
    assert lic.fechas_republicacion == [DIA]
    assert lic.fechas_otros_medios == [DIA]


def test_agregadas_sin_importe_con_iva_y_con_republicaciones(agregadas):
    lic = buscar(agregadas, "20701550")
    assert lic.organo == "Ayuntamiento de Basauri-Alcalde"
    assert lic.importe_sin_iva == 8122.51
    assert lic.importe_con_iva is None
    assert lic.fecha_anuncio == date(2026, 10, 15)
    assert lic.fechas_republicacion == [date(2026, 10, 30), date(2026, 11, 2), date(2026, 11, 3), DIA]
    assert lic.url_pcap.startswith("https://www.contratacion.euskadi.eus/")


def test_cpvs_de_lotes_sin_duplicados(plataforma):
    assert buscar(plataforma, "20571689").cpvs == ["32320000", "32000000", "32520000"]


def test_cpv_72_solo_en_un_lote_se_recoge():
    (lic,) = leer_atom(CPV_SOLO_EN_LOTE, "plataforma")
    assert lic.cpvs == ["64200000", "64000000", "72315200"]


def test_recuento_de_anuncios_del_dia_coincide_con_la_exploracion(plataforma):
    con_el_dia = [
        lic
        for lic in plataforma
        if lic.fecha_anuncio == DIA or DIA in lic.fechas_republicacion or DIA in lic.fechas_otros_medios
    ]
    assert len(con_el_dia) == 87


def test_ultima_version_se_queda_con_la_mas_reciente():
    licitaciones = leer_atom(AGREGADAS_NOV, "agregadas")
    ultimas = ultima_version(licitaciones)
    assert (len(licitaciones), len(ultimas)) == (361, 357)
    assert buscar(ultimas, "20840578").actualizado == "2026-11-09T10:04:39.104+01:00"


def test_ultima_version_no_depende_del_orden():
    licitaciones = leer_atom(AGREGADAS_NOV, "agregadas")
    assert buscar(ultima_version(reversed(licitaciones)), "20840578").actualizado.startswith("2026-11-09T10")


def test_borradas():
    assert leer_borradas(PLATAFORMA, "plataforma") == [
        {
            "fuente": "plataforma",
            "id_entry": "https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/21009695",
            "cuando": "2026-11-24T11:56:12.502+01:00",
            "tipo": "ANULADA",
        }
    ]
    assert len(leer_borradas(AGREGADAS_NOV, "agregadas")) == 139


def test_parsear_escribe_csv_que_se_recupera_igual(tmp_path):
    for fuente, muestra in (("plataforma", PLATAFORMA), ("agregadas", AGREGADAS_DIC)):
        (tmp_path / "raw" / fuente).mkdir(parents=True)
        shutil.copy(muestra, tmp_path / "raw" / fuente)
    shutil.copy(SIN_EXPEDIENTE, tmp_path / "raw" / "agregadas")
    salida, borradas, descartadas = (
        tmp_path / f"{nombre}.csv" for nombre in ("lic", "borradas", "descartadas")
    )

    licitaciones = parsear(tmp_path / "raw", salida, borradas, descartadas)

    assert len(licitaciones) == len({lic.id_entry for lic in licitaciones})
    assert {lic.fuente for lic in licitaciones} == {"plataforma", "agregadas"}
    assert cargar_licitaciones(salida) == licitaciones
    assert len(borradas.read_text(encoding="utf-8").splitlines()) == 1 + 1 + 157
    assert "/20826941" in descartadas.read_text(encoding="utf-8")


def test_entrada_sin_expediente_se_descarta_con_motivo():
    validas, descartadas = leer_entradas(SIN_EXPEDIENTE, "agregadas")
    assert validas == []
    assert descartadas == [
        {
            "fuente": "agregadas",
            "id_entry": "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20826941",
            "archivo": "sin_expediente.atom",
            "motivo": "expediente: Input should be a valid string",
        }
    ]
