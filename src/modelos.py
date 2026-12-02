from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

NO_CONSTA = "No consta"


class _Estricto(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Licitacion(_Estricto):
    fuente: Literal["plataforma", "agregadas"]
    id_entry: str = Field(min_length=1)
    actualizado: str
    expediente: str = Field(min_length=1)
    organo: str
    titulo: str
    enlace: str | None = None
    importe_sin_iva: float | None = Field(default=None, ge=0)
    importe_con_iva: float | None = Field(default=None, ge=0)
    cpvs: list[str] = []
    estado: str | None = None
    # primera IssueDate de DOC_CN en el Perfil del contratante, no <updated>, que cambia con cada modificación (D5, D11)
    fecha_anuncio: date | None = None
    fechas_republicacion: list[date] = []
    fechas_otros_medios: list[date] = []
    fin_plazo_fecha: date | None = None
    fin_plazo_hora: str | None = None
    url_pcap: str | None = None
    url_ppt: str | None = None


class CuantoPagan(_Estricto):
    sin_iva: str
    con_iva: str
    duracion: str
    prorrogas: str
    forma_pago: str


class CriterioBaremo(_Estricto):
    criterio: str
    puntos: str
    como_se_calcula: str


class Cierre(_Estricto):
    fecha_hora: str
    donde: str


class Paginas(_Estricto):
    importe: str
    cierre: str
    formula: str


class Extraccion(_Estricto):
    expediente: str = Field(min_length=1)
    que_piden: str = Field(min_length=1)
    cuanto_pagan: CuantoPagan
    baremo: list[CriterioBaremo]
    formula_precio: str
    baja_temeraria: str
    cierre: Cierre
    paginas: Paginas
    verificado: bool = False
    notas: str = ""
