import json
import os
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

MUESTRAS_DIR = Path(r"C:\Licitaciones\exploracion\muestras")
TEMP_DIR = Path(os.environ["TEMP"]) / "licitaciones_ag001"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cac-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
    "cbc-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2",
    "at": "http://purl.org/atompub/tombstones/1.0",
}


def inspeccionar_muestra(ruta: Path) -> dict:
    root = ET.parse(ruta).getroot()
    entries = root.findall("atom:entry", NS)
    deleted = root.findall("at:deleted-entry", NS)

    faltantes = Counter()
    estados = Counter()
    medias_doc_cn = Counter()
    multi_doc_cn = 0
    multi_pub_en_doc_cn = 0
    ejemplos = {}
    por_id = defaultdict(list)

    for entry in entries:
        id_entry = entry.findtext("atom:id", "", NS).strip()
        updated = entry.findtext("atom:updated", "", NS).strip()
        title = entry.findtext("atom:title", "", NS).strip()
        links = [el.attrib for el in entry.findall("atom:link", NS)]
        cfs = entry.find("cac-place-ext:ContractFolderStatus", NS)
        estado = cfs.findtext("cbc-place-ext:ContractFolderStatusCode", "", NS) if cfs is not None else ""
        estados[estado] += 1
        por_id[id_entry].append((updated, estado, entry))

        if cfs is None:
            continue

        pp = cfs.find("cac:ProcurementProject", NS)
        tax_excl = pp.findtext("cac:BudgetAmount/cbc:TaxExclusiveAmount", "", NS) if pp is not None else ""
        total_amt = pp.findtext("cac:BudgetAmount/cbc:TotalAmount", "", NS) if pp is not None else ""
        end_date = cfs.findtext("cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndDate", "", NS)
        end_time = cfs.findtext("cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndTime", "", NS)
        if not tax_excl:
            faltantes["sin_TaxExclusiveAmount"] += 1
            ejemplos.setdefault("sin_TaxExclusiveAmount", (id_entry, estado))
        if not total_amt:
            faltantes["sin_TotalAmount"] += 1
            ejemplos.setdefault("sin_TotalAmount", (id_entry, estado))
        if not end_date:
            faltantes["sin_EndDate"] += 1
            ejemplos.setdefault("sin_EndDate", (id_entry, estado))
        if not end_time:
            faltantes["sin_EndTime"] += 1
            ejemplos.setdefault("sin_EndTime", (id_entry, estado))

        pcap = cfs.findall("cac:LegalDocumentReference", NS)
        ppt = cfs.findall("cac:TechnicalDocumentReference", NS)
        add_docs = cfs.findall("cac:AdditionalDocumentReference", NS)
        if not pcap:
            faltantes["sin_LegalDocumentReference"] += 1
        if not ppt:
            faltantes["sin_TechnicalDocumentReference"] += 1
        if len(pcap) > 1:
            faltantes["multi_LegalDocumentReference"] += 1
            ejemplos.setdefault("multi_pcap", id_entry)
        if len(ppt) > 1:
            faltantes["multi_TechnicalDocumentReference"] += 1
            ejemplos.setdefault("multi_ppt", id_entry)
        if add_docs:
            faltantes["con_AdditionalDocumentReference"] += 1
            ejemplos.setdefault("con_AdditionalDocumentReference", id_entry)
        if len(links) > 1:
            faltantes["multi_link"] += 1

        doc_cns = [
            n
            for n in cfs.findall("cac-place-ext:ValidNoticeInfo", NS)
            if n.findtext("cbc-place-ext:NoticeTypeCode", "", NS).strip() == "DOC_CN"
        ]
        if len(doc_cns) > 1:
            multi_doc_cn += 1
            ejemplos.setdefault("multi_doc_cn", id_entry)
        for n in doc_cns:
            pubs = n.findall("cac-place-ext:AdditionalPublicationStatus", NS)
            if len(pubs) > 1:
                multi_pub_en_doc_cn += 1
                ejemplos.setdefault("multi_pub_en_doc_cn", id_entry)
            for pub in pubs:
                media = pub.findtext("cbc-place-ext:PublicationMediaName", "", NS).strip()
                medias_doc_cn[media] += 1

        lotes = cfs.findall("cac:ProcurementProjectLot", NS)
        if lotes and "ejemplo_lotes" not in ejemplos:
            ejemplos["ejemplo_lotes"] = {
                "id_entry": id_entry,
                "num_lotes": len(lotes),
                "total_tax_excl": tax_excl,
                "total_cpvs": [
                    c.text
                    for c in cfs.findall(
                        "cac:ProcurementProject/cac:RequiredCommodityClassification/cbc:ItemClassificationCode",
                        NS,
                    )
                ],
                "lote_1_xml": ET.tostring(lotes[0], encoding="unicode")[:1500],
            }

        if pp is not None:
            pp_name = pp.findtext("cbc:Name", "", NS).strip()
            if pp_name != title and "title_vs_name" not in ejemplos:
                ejemplos["title_vs_name"] = {
                    "id_entry": id_entry,
                    "title": title,
                    "pp_name": pp_name,
                }

    duplicados = {k: [(u, est) for u, est, _ in v] for k, v in por_id.items() if len(v) > 1}

    return {
        "archivo": ruta.name,
        "entries": len(entries),
        "deleted": len(deleted),
        "estados": dict(estados),
        "faltantes": dict(faltantes),
        "medias_doc_cn": dict(medias_doc_cn),
        "multi_doc_cn": multi_doc_cn,
        "multi_pub_en_doc_cn": multi_pub_en_doc_cn,
        "ids_duplicados": duplicados,
        "ejemplos": ejemplos,
        "primer_deleted": ET.tostring(deleted[0], encoding="unicode") if deleted else None,
    }


def main() -> None:
    resultados = [inspeccionar_muestra(p) for p in sorted(MUESTRAS_DIR.glob("*.atom"))]
    salida = TEMP_DIR / "detalle_muestras.json"
    salida.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in resultados:
        print(f"=== {r['archivo']} ===")
        print("entries:", r["entries"], "deleted:", r["deleted"])
        print("estados:", r["estados"])
        print("faltantes:", r["faltantes"])
        print(
            "medias_doc_cn:",
            r["medias_doc_cn"],
            "multi_doc_cn:",
            r["multi_doc_cn"],
            "multi_pub:",
            r["multi_pub_en_doc_cn"],
        )
        print("ids_duplicados:", r["ids_duplicados"])
        print("ejemplos keys:", list(r["ejemplos"].keys()))


if __name__ == "__main__":
    main()
