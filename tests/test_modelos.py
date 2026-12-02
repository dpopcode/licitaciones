from datetime import date

import pytest
from pydantic import ValidationError

from src.modelos import NO_CONSTA, Extraccion, Licitacion


def licitacion(**cambios) -> dict:
    datos = {
        "fuente": "plataforma",
        "id_entry": "https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/20787996",
        "actualizado": "2026-11-24T11:16:58.170+01:00",
        "expediente": "CP00155/2026",
        "organo": "Secretaría General de ASEPEYO",
        "titulo": "Servicio de publicación de ofertas de trabajo",
    }
    return datos | cambios


def extraccion(**cambios) -> dict:
    datos = {
        "expediente": "CP00155/2026",
        "que_piden": "Publicación de ofertas de empleo en un portal.",
        "cuanto_pagan": {
            "sin_iva": "53.170,00 €",
            "con_iva": "64.335,70 €",
            "duracion": "12 meses",
            "prorrogas": NO_CONSTA,
            "forma_pago": "Mensual",
        },
        "baremo": [{"criterio": "Precio", "puntos": "60", "como_se_calcula": "Fórmula proporcional"}],
        "formula_precio": "P = 60 × (Omin / Oi)",
        "baja_temeraria": "Art. 149 LCSP",
        "cierre": {"fecha_hora": "2026-12-03 14:00", "donde": "PLACSP"},
        "paginas": {"importe": "PCAP p. 3", "cierre": "PCAP p. 5", "formula": "PCAP p. 12"},
    }
    return datos | cambios


class TestLicitacion:
    def test_minima_valida_con_valores_por_defecto(self):
        modelo = Licitacion(**licitacion())
        assert modelo.enlace is None
        assert modelo.importe_sin_iva is None
        assert modelo.cpvs == []
        assert modelo.fecha_anuncio is None
        assert modelo.estado is None
        assert modelo.fechas_republicacion == []
        assert modelo.fechas_otros_medios == []

    def test_completa_valida(self):
        modelo = Licitacion(
            **licitacion(
                fuente="agregadas",
                enlace="https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion",
                importe_sin_iva=53170,
                importe_con_iva=64335.7,
                cpvs=["72400000"],
                estado="PUB",
                fecha_anuncio="2026-11-24",
                fechas_republicacion=["2026-11-30"],
                fechas_otros_medios=["2026-11-25"],
                fin_plazo_fecha="2026-12-03",
                fin_plazo_hora="14:00:00",
                url_pcap="https://example.org/pcap.pdf",
                url_ppt="https://example.org/ppt.pdf",
            )
        )
        assert modelo.fecha_anuncio == date(2026, 11, 24)
        assert modelo.fin_plazo_fecha == date(2026, 12, 3)
        assert modelo.fechas_republicacion == [date(2026, 11, 30)]
        assert modelo.importe_sin_iva == 53170.0

    def test_recorta_espacios(self):
        assert Licitacion(**licitacion(titulo="  Portal web  ")).titulo == "Portal web"

    @pytest.mark.parametrize(
        "cambios",
        [
            {"fuente": "boe"},
            {"id_entry": ""},
            {"expediente": "   "},
            {"importe_sin_iva": -1},
            {"importe_con_iva": -0.01},
            {"fecha_anuncio": "24/11/2026"},
            {"fechas_republicacion": ["no es fecha"]},
            {"cpvs": "72400000"},
            {"campo_desconocido": "x"},
        ],
    )
    def test_invalida(self, cambios):
        with pytest.raises(ValidationError):
            Licitacion(**licitacion(**cambios))

    @pytest.mark.parametrize("campo", ["fuente", "id_entry", "actualizado", "expediente", "organo", "titulo"])
    def test_campo_obligatorio(self, campo):
        datos = licitacion()
        del datos[campo]
        with pytest.raises(ValidationError):
            Licitacion(**datos)


class TestExtraccion:
    def test_valida_sin_verificar_por_defecto(self):
        modelo = Extraccion(**extraccion())
        assert modelo.verificado is False
        assert modelo.notas == ""
        assert modelo.baremo[0].puntos == "60"

    def test_desde_json(self):
        modelo = Extraccion.model_validate_json(Extraccion(**extraccion(verificado=True)).model_dump_json())
        assert modelo.verificado is True

    def test_baremo_vacio_es_valido(self):
        assert Extraccion(**extraccion(baremo=[])).baremo == []

    @pytest.mark.parametrize(
        "cambios",
        [
            {"expediente": ""},
            {"que_piden": "  "},
            {"baremo": [{"criterio": "Precio", "puntos": "60"}]},
            {"cierre": {"fecha_hora": "2026-12-03 14:00"}},
            {
                "paginas": {
                    "importe": "PCAP p. 3",
                    "cierre": "PCAP p. 5",
                    "formula": "PCAP p. 12",
                    "extra": "x",
                }
            },
            {"campo_desconocido": "x"},
        ],
    )
    def test_invalida(self, cambios):
        with pytest.raises(ValidationError):
            Extraccion(**extraccion(**cambios))

    @pytest.mark.parametrize("campo", ["sin_iva", "con_iva", "duracion", "prorrogas", "forma_pago"])
    def test_cuanto_pagan_exige_todos_los_campos(self, campo):
        datos = extraccion()
        del datos["cuanto_pagan"][campo]
        with pytest.raises(ValidationError):
            Extraccion(**datos)
