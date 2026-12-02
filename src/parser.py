import csv
import xml.etree.ElementTree as ET
from collections.abc import Iterable
from datetime import date, datetime
from pathlib import Path

from pydantic import ValidationError

from src import rutas
from src.modelos import Licitacion

NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "at": "http://purl.org/atompub/tombstones/1.0",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
    "bext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2",
}
ANUNCIO_LICITACION = "DOC_CN"
MEDIO_PERFIL = "Perfil del contratante"
SEPARADOR_LISTAS = ";"
CAMPOS_LISTA = ("cpvs", "fechas_republicacion", "fechas_otros_medios")
CAMPOS_BORRADAS = ("fuente", "id_entry", "cuando", "tipo")
CAMPOS_DESCARTADAS = ("fuente", "id_entry", "archivo", "motivo")


def texto(elemento: ET.Element, ruta: str) -> str | None:
    valor = elemento.findtext(ruta, namespaces=NS)
    return valor.strip() or None if valor else None


def importe(elemento: ET.Element, ruta: str) -> float | None:
    valor = texto(elemento, ruta)
    return float(valor) if valor else None


def url_documento(expediente: ET.Element, tipo: str) -> str | None:
    return texto(expediente, f"cac:{tipo}/cac:Attachment/cac:ExternalReference/cbc:URI")


def cpvs(expediente: ET.Element) -> list[str]:
    codigos = [
        *expediente.iterfind(
            "cac:ProcurementProject/cac:RequiredCommodityClassification/cbc:ItemClassificationCode", NS
        ),
        # D12: los CPV de los lotes cuentan aunque no estén en el proyecto global
        *expediente.iterfind(
            "cac:ProcurementProjectLot/cac:ProcurementProject/cac:RequiredCommodityClassification/"
            "cbc:ItemClassificationCode",
            NS,
        ),
    ]
    return list(dict.fromkeys(c.text.strip() for c in codigos if c.text))


def fechas_anuncio(expediente: ET.Element) -> tuple[list[date], list[date]]:
    perfil, otros = set(), set()
    for aviso in expediente.iterfind("ext:ValidNoticeInfo", NS):
        if texto(aviso, "bext:NoticeTypeCode") != ANUNCIO_LICITACION:
            continue
        for publicacion in aviso.iterfind("ext:AdditionalPublicationStatus", NS):
            destino = perfil if texto(publicacion, "bext:PublicationMediaName") == MEDIO_PERFIL else otros
            for fecha in publicacion.iterfind("ext:AdditionalPublicationDocumentReference/cbc:IssueDate", NS):
                destino.add(date.fromisoformat(fecha.text.strip()))
    return sorted(perfil), sorted(otros)


def a_licitacion(entrada: ET.Element, fuente: str) -> Licitacion:
    expediente = entrada.find("ext:ContractFolderStatus", NS)
    proyecto = "cac:ProcurementProject/cac:BudgetAmount"
    plazo = "cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod"
    perfil, otros_medios = fechas_anuncio(expediente)
    fin_plazo = texto(expediente, f"{plazo}/cbc:EndDate")
    enlace = entrada.find("atom:link", NS)
    return Licitacion(
        fuente=fuente,
        id_entry=texto(entrada, "atom:id"),
        actualizado=texto(entrada, "atom:updated"),
        expediente=texto(expediente, "cbc:ContractFolderID"),
        organo=texto(expediente, "ext:LocatedContractingParty/cac:Party/cac:PartyName/cbc:Name") or "",
        # P3: en agregadas, ProcurementProject/Name a veces es la descripción larga del objeto
        titulo=texto(entrada, "atom:title") or "",
        enlace=enlace.get("href") if enlace is not None else None,
        importe_sin_iva=importe(expediente, f"{proyecto}/cbc:TaxExclusiveAmount"),
        importe_con_iva=importe(expediente, f"{proyecto}/cbc:TotalAmount"),
        cpvs=cpvs(expediente),
        estado=texto(expediente, "bext:ContractFolderStatusCode"),
        fecha_anuncio=perfil[0] if perfil else None,
        fechas_republicacion=perfil[1:],
        fechas_otros_medios=otros_medios,
        fin_plazo_fecha=fin_plazo,
        fin_plazo_hora=texto(expediente, f"{plazo}/cbc:EndTime"),
        url_pcap=url_documento(expediente, "LegalDocumentReference"),
        url_ppt=url_documento(expediente, "TechnicalDocumentReference"),
    )


def motivo_descarte(error: ValidationError) -> str:
    return "; ".join(f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors())


def leer_entradas(ruta: Path, fuente: str) -> tuple[list[Licitacion], list[dict[str, str]]]:
    validas, descartadas = [], []
    for entrada in ET.parse(ruta).getroot().iterfind("atom:entry", NS):
        try:
            validas.append(a_licitacion(entrada, fuente))
        except ValidationError as error:
            descartadas.append(
                {
                    "fuente": fuente,
                    "id_entry": texto(entrada, "atom:id") or "",
                    "archivo": ruta.name,
                    "motivo": motivo_descarte(error),
                }
            )
    return validas, descartadas


def leer_atom(ruta: Path, fuente: str) -> list[Licitacion]:
    return leer_entradas(ruta, fuente)[0]


def a_borrada(borrada: ET.Element, fuente: str) -> dict[str, str]:
    comentario = borrada.find("at:comment", NS)
    return {
        "fuente": fuente,
        "id_entry": borrada.get("ref", ""),
        "cuando": borrada.get("when", ""),
        "tipo": comentario.get("type", "") if comentario is not None else "",
    }


def leer_borradas(ruta: Path, fuente: str) -> list[dict[str, str]]:
    raiz = ET.parse(ruta).getroot()
    return [a_borrada(borrada, fuente) for borrada in raiz.iterfind("at:deleted-entry", NS)]


def ultima_version(licitaciones: Iterable[Licitacion]) -> list[Licitacion]:
    ultimas: dict[str, Licitacion] = {}
    for licitacion in licitaciones:
        actual = ultimas.get(licitacion.id_entry)
        if actual is None or datetime.fromisoformat(licitacion.actualizado) > datetime.fromisoformat(
            actual.actualizado
        ):
            ultimas[licitacion.id_entry] = licitacion
    return list(ultimas.values())


def a_fila(licitacion: Licitacion) -> dict[str, str]:
    fila = licitacion.model_dump(mode="json")
    for campo in CAMPOS_LISTA:
        fila[campo] = SEPARADOR_LISTAS.join(fila[campo])
    return {campo: "" if valor is None else valor for campo, valor in fila.items()}


def desde_fila(fila: dict[str, str]) -> Licitacion:
    datos: dict[str, object] = {campo: valor or None for campo, valor in fila.items()}
    for campo in CAMPOS_LISTA:
        datos[campo] = fila[campo].split(SEPARADOR_LISTAS) if fila[campo] else []
    for campo in ("organo", "titulo"):
        datos[campo] = fila[campo]
    return Licitacion(**datos)


def guardar_csv(filas: Iterable[dict[str, str]], campos: Iterable[str], ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(campos))
        escritor.writeheader()
        escritor.writerows(filas)


def cargar_licitaciones(ruta: Path = rutas.LICITACIONES) -> list[Licitacion]:
    with ruta.open(encoding="utf-8", newline="") as archivo:
        return [desde_fila(fila) for fila in csv.DictReader(archivo)]


def parsear(
    raw: Path = rutas.RAW,
    salida: Path = rutas.LICITACIONES,
    borradas: Path = rutas.BORRADAS,
    descartadas: Path = rutas.DESCARTADAS,
) -> list[Licitacion]:
    todas, eliminadas, invalidas = [], [], []
    for carpeta in sorted(p for p in raw.iterdir() if p.is_dir()):
        for ruta in sorted(carpeta.glob("*.atom")):
            validas, descartes = leer_entradas(ruta, carpeta.name)
            todas += validas
            invalidas += descartes
            eliminadas += leer_borradas(ruta, carpeta.name)
    licitaciones = ultima_version(todas)
    guardar_csv(map(a_fila, licitaciones), Licitacion.model_fields, salida)
    guardar_csv(eliminadas, CAMPOS_BORRADAS, borradas)
    guardar_csv(invalidas, CAMPOS_DESCARTADAS, descartadas)
    print(
        f"  {len(todas)} entradas, {len(licitaciones)} licitaciones (última versión); "
        f"{len(eliminadas)} borradas; {len(invalidas)} descartadas por no cumplir el contrato"
    )
    return licitaciones
