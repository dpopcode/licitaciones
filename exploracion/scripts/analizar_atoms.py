import json
import os
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(os.environ["TEMP"]) / "licitaciones_ag001"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "cbc": "urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2",
    "cac": "urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2",
    "cac-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2",
    "cbc-place-ext": "urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2",
    "at": "http://purl.org/atompub/tombstones/1.0",
}
FECHA_OBJETIVO = "2026-11-24"
PREFIJOS_CPV = ("72", "48")


def extraer_cpvs(cfs: ET.Element) -> list[str]:
    cpvs = []
    for elem in cfs.findall(".//cac:RequiredCommodityClassification/cbc:ItemClassificationCode", NS):
        if elem.text and elem.text.strip():
            cpvs.append(elem.text.strip())
    return list(dict.fromkeys(cpvs))


def fechas_doc_cn(cfs: ET.Element) -> list[str]:
    fechas = []
    for notice in cfs.findall("cac-place-ext:ValidNoticeInfo", NS):
        if notice.findtext("cbc-place-ext:NoticeTypeCode", "", NS).strip() != "DOC_CN":
            continue
        for pub in notice.findall("cac-place-ext:AdditionalPublicationStatus", NS):
            for doc in pub.findall("cac-place-ext:AdditionalPublicationDocumentReference", NS):
                fecha = doc.findtext("cbc:IssueDate", "", NS).strip()
                if fecha:
                    fechas.append(fecha)
    return fechas


def analizar_fuente(fuente: str) -> dict:
    carpeta = BASE / fuente
    archivos = sorted(carpeta.glob("*.atom"))
    resumen_archivos = []
    notice_types = Counter()
    entradas_24 = []
    por_id = defaultdict(list)
    total_entries = 0
    total_deleted = 0

    for ruta in archivos:
        root = ET.parse(ruta).getroot()
        entries = root.findall("atom:entry", NS)
        deleted = root.findall("at:deleted-entry", NS)
        total_entries += len(entries)
        total_deleted += len(deleted)

        ids_en_archivo = Counter()
        doc_cn_24 = 0
        lotes_en_archivo = 0

        for entry in entries:
            id_entry = entry.findtext("atom:id", "", NS).strip()
            updated = entry.findtext("atom:updated", "", NS).strip()
            ids_en_archivo[id_entry] += 1
            por_id[id_entry].append((ruta.name, updated))

            cfs = entry.find("cac-place-ext:ContractFolderStatus", NS)
            if cfs is None:
                continue

            for notice in cfs.findall("cac-place-ext:ValidNoticeInfo", NS):
                ntc = notice.findtext("cbc-place-ext:NoticeTypeCode", "", NS).strip()
                if ntc:
                    notice_types[ntc] += 1

            if cfs.findall("cac:ProcurementProjectLot", NS):
                lotes_en_archivo += 1

            fechas = fechas_doc_cn(cfs)
            if FECHA_OBJETIVO in fechas:
                doc_cn_24 += 1
                cpvs = extraer_cpvs(cfs)
                pp = cfs.find("cac:ProcurementProject", NS)
                tax_excl = (
                    pp.findtext("cac:BudgetAmount/cbc:TaxExclusiveAmount", "", NS) if pp is not None else ""
                )
                total_amt = pp.findtext("cac:BudgetAmount/cbc:TotalAmount", "", NS) if pp is not None else ""
                end_date = cfs.findtext(
                    "cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndDate",
                    "",
                    NS,
                )
                end_time = cfs.findtext(
                    "cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndTime",
                    "",
                    NS,
                )
                entradas_24.append(
                    {
                        "archivo": ruta.name,
                        "id_entry": id_entry,
                        "updated": updated,
                        "expediente": cfs.findtext("cbc:ContractFolderID", "", NS),
                        "cpvs": cpvs,
                        "cpv_72_48": any(c.startswith(PREFIJOS_CPV) for c in cpvs),
                        "tax_excl": tax_excl,
                        "total_amt": total_amt,
                        "end_date": end_date,
                        "end_time": end_time,
                        "tiene_lotes": bool(cfs.findall("cac:ProcurementProjectLot", NS)),
                    }
                )

        dups_archivo = sum(1 for c in ids_en_archivo.values() if c > 1)
        resumen_archivos.append(
            {
                "nombre": ruta.name,
                "bytes": ruta.stat().st_size,
                "entries": len(entries),
                "deleted": len(deleted),
                "doc_cn_24": doc_cn_24,
                "con_lotes": lotes_en_archivo,
                "ids_duplicados": dups_archivo,
            }
        )

    dups_global = {k: v for k, v in por_id.items() if len(v) > 1}
    ids_unicos_24 = {}
    for e in entradas_24:
        prev = ids_unicos_24.get(e["id_entry"])
        if prev is None or e["updated"] > prev["updated"]:
            ids_unicos_24[e["id_entry"]] = e

    return {
        "fuente": fuente,
        "num_archivos": len(archivos),
        "total_entries": total_entries,
        "total_deleted": total_deleted,
        "notice_types": dict(notice_types.most_common()),
        "doc_cn_24_entradas": len(entradas_24),
        "doc_cn_24_unicos": len(ids_unicos_24),
        "doc_cn_24_cpv_72_48_entradas": sum(1 for e in entradas_24 if e["cpv_72_48"]),
        "doc_cn_24_cpv_72_48_unicos": sum(1 for e in ids_unicos_24.values() if e["cpv_72_48"]),
        "ids_multiversion_mes": len(dups_global),
        "archivos": resumen_archivos,
        "muestra_24_unicos": list(ids_unicos_24.values()),
    }


def main() -> None:
    resultado = {f: analizar_fuente(f) for f in ("plataforma", "agregadas")}
    salida = BASE / "resumen_analisis.json"
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8")

    for f, datos in resultado.items():
        print(f"=== {f} ===")
        for k in (
            "num_archivos",
            "total_entries",
            "total_deleted",
            "doc_cn_24_entradas",
            "doc_cn_24_unicos",
            "doc_cn_24_cpv_72_48_entradas",
            "doc_cn_24_cpv_72_48_unicos",
            "ids_multiversion_mes",
        ):
            print(f"  {k}: {datos[k]}")
        print(f"  notice_types: {datos['notice_types']}")
        candidatos_24 = sorted(
            [a for a in datos["archivos"] if a["doc_cn_24"] > 0],
            key=lambda x: x["bytes"],
        )
        print("  top 5 smallest with doc_cn_24:", candidatos_24[:5])
        candidatos_rareza = sorted(
            [
                a
                for a in datos["archivos"]
                if a["deleted"] > 0 or a["con_lotes"] > 0 or a["ids_duplicados"] > 0
            ],
            key=lambda x: x["bytes"],
        )
        print("  top 5 smallest with rareza:", candidatos_rareza[:5])


if __name__ == "__main__":
    main()
