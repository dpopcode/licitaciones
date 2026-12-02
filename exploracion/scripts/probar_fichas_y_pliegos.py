import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

TEMP = Path(os.environ["TEMP"]) / "licitaciones_ag001"
MUESTRAS = Path(r"C:\Licitaciones\exploracion\muestras")
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cac-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
    "cbc-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2",
}
HEADERS_NAVEGADOR = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
}

OBJETIVOS = {
    "plataforma": [
        "https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/21009773",
        "https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/20787996",
        "https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/21009671",
    ],
    "agregadas": [
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20825532",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20997641",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20997507",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20858411",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20997471",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20733973",
        "https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20997720",
    ],
}


def localizar_entradas() -> list[dict]:
    buscados = {u: f for f, ids in OBJETIVOS.items() for u in ids}
    encontrados = {}

    archivos = [
        (
            "plataforma",
            MUESTRAS / "plataforma_licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom",
        )
    ]
    archivos.extend(("agregadas", p) for p in sorted((TEMP / "agregadas").glob("*.atom")))

    for fuente, ruta in archivos:
        root = ET.parse(ruta).getroot()
        for entry in root.findall("atom:entry", NS):
            eid = entry.findtext("atom:id", "", NS).strip()
            if eid not in buscados or eid in encontrados:
                continue
            cfs = entry.find("cac-place-ext:ContractFolderStatus", NS)
            encontrados[eid] = {
                "fuente": fuente,
                "archivo": ruta.name,
                "id_entry": eid,
                "expediente": cfs.findtext("cbc:ContractFolderID", "", NS),
                "titulo": entry.findtext("atom:title", "", NS).strip(),
                "enlace": entry.find("atom:link", NS).attrib.get("href", ""),
                "url_pcap": cfs.findtext(
                    "cac:LegalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI",
                    "",
                    NS,
                ),
                "url_ppt": cfs.findtext(
                    "cac:TechnicalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI",
                    "",
                    NS,
                ),
            }
    return [encontrados[u] for ids in OBJETIVOS.values() for u in ids if u in encontrados]


def probar_url(url: str, headers: dict | None = None, max_bytes: int = 4096) -> dict:
    if not url:
        return {"estado": "sin_url"}
    try:
        with requests.get(url, headers=headers or {}, stream=True, allow_redirects=True, timeout=30) as r:
            chunk = next(r.iter_content(max_bytes), b"")
            title_match = re.search(rb"<title[^>]*>(.*?)</title>", chunk, re.IGNORECASE | re.DOTALL)
            return {
                "status": r.status_code,
                "url_final": r.url,
                "redirecciones": len(r.history),
                "content_type": r.headers.get("Content-Type", ""),
                "content_length": r.headers.get("Content-Length", ""),
                "cookies": list(r.cookies.keys()),
                "es_pdf": chunk.startswith(b"%PDF"),
                "es_zip": chunk.startswith(b"PK\x03\x04"),
                "inicio_hex": chunk[:16].hex(),
                "inicio_texto": chunk[:200].decode("utf-8", errors="replace"),
                "html_title": (
                    title_match.group(1).decode("utf-8", errors="replace").strip() if title_match else ""
                ),
            }
    except requests.RequestException as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def inspeccionar_ficha_html(url: str) -> dict:
    try:
        r = requests.get(url, headers=HEADERS_NAVEGADOR, allow_redirects=True, timeout=30)
        texto = r.text
        titulo = re.search(r"<title[^>]*>(.*?)</title>", texto, re.IGNORECASE | re.DOTALL)
        enlaces_doc = re.findall(
            r'href=["\']([^"\']*(?:GetDocument|descarga|pliego|pdf|document)[^"\']*)["\']',
            texto,
            re.IGNORECASE,
        )
        tiene_pcap = bool(re.search(r"pliego.*administrativ|PCAP", texto, re.IGNORECASE))
        tiene_ppt = bool(re.search(r"prescripciones\s+t[eé]cnicas|PPT", texto, re.IGNORECASE))
        return {
            "status": r.status_code,
            "url_final": r.url,
            "bytes": len(r.content),
            "title": titulo.group(1).strip() if titulo else "",
            "menciona_pcap": tiene_pcap,
            "menciona_ppt": tiene_ppt,
            "num_enlaces_doc": len(enlaces_doc),
            "muestra_enlaces_doc": enlaces_doc[:4],
            "es_spa_vacio": len(texto.strip()) < 2500
            and ("<app-root" in texto or 'id="app"' in texto or 'id="root"' in texto),
        }
    except requests.RequestException as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def main() -> None:
    entradas = localizar_entradas()
    resultados = []
    for item in entradas:
        res = {
            **item,
            "ficha_sin_ua": probar_url(item["enlace"], headers=None),
            "ficha_con_ua": inspeccionar_ficha_html(item["enlace"]),
            "pcap_sin_ua": probar_url(item["url_pcap"], headers=None),
            "pcap_con_ua": probar_url(item["url_pcap"], headers=HEADERS_NAVEGADOR),
            "ppt_sin_ua": probar_url(item["url_ppt"], headers=None),
            "ppt_con_ua": probar_url(item["url_ppt"], headers=HEADERS_NAVEGADOR),
        }
        resultados.append(res)
        print(
            item["fuente"],
            item["id_entry"].rsplit("/", 1)[-1],
            "| ficha:",
            res["ficha_con_ua"].get("status", res["ficha_con_ua"].get("error")),
            "| pcap_ua:",
            res["pcap_con_ua"].get("status", res["pcap_con_ua"].get("estado")),
            "pdf=",
            res["pcap_con_ua"].get("es_pdf"),
            "| ppt_ua:",
            res["ppt_con_ua"].get("status", res["ppt_con_ua"].get("estado")),
            "pdf=",
            res["ppt_con_ua"].get("es_pdf"),
        )

    salida = TEMP / "resultados_fichas_web.json"
    salida.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
