# Mapeo de campos XML de PLACSP (`src/modelos.py` → `Licitacion`)

## Espacios de nombres declarados en `<feed>`

Extraídos literalmente del elemento raíz `<feed>` de las muestras (idénticos en `plataforma` y `agregadas`):

```xml
xmlns="http://www.w3.org/2005/Atom"
xmlns:cbc="urn:dgpe:names:draft:codice:schema:xsd:CommonBasicComponents-2"
xmlns:cac="urn:dgpe:names:draft:codice:schema:xsd:CommonAggregateComponents-2"
xmlns:cac-place-ext="urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonAggregateComponents-2"
xmlns:cbc-place-ext="urn:dgpe:names:draft:codice-place-ext:schema:xsd:CommonBasicComponents-2"
xmlns:at="http://purl.org/atompub/tombstones/1.0"
xmlns:ns7="urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2"
```

En las rutas XPath siguientes se usa `atom:` para el espacio por defecto `http://www.w3.org/2005/Atom`.

---

## Tabla de mapeo (`Licitacion`)

> Nota: `Licitacion` en `src/modelos.py` define **15 campos** (`fuente`, `id_entry`, `actualizado`, `expediente`, `organo`, `titulo`, `enlace`, `importe_sin_iva`, `importe_con_iva`, `cpvs`, `fecha_anuncio`, `fin_plazo_fecha`, `fin_plazo_hora`, `url_pcap`, `url_ppt`). Todos quedan cubiertos abajo.

| Campo de `Licitacion` | Ruta XML real (relativa a `atom:entry`) | Ejemplo real (`plataforma` / `agregadas`, con archivo e `id_entry`) | Notas |
|---|---|---|---|
| `fuente` | No está en un nodo de `<entry>`; se deduce de la URL de descarga o de `/atom:feed/atom:id` (`sindicacion_643` vs `sindicacion_1044`) o del prefijo de `atom:id` | `"plataforma"` (`plataforma_licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom`, `.../licitacionesPerfilContratante/20787996`) · `"agregadas"` (`agregadas_PlataformasAgregadasSinMenores_20261201_030043_1.atom`, `.../PlataformasAgregadasSinMenores/20701550`) | En `plataforma`, `atom:id` contiene `/licitacionesPerfilContratante/`; en `agregadas`, `/PlataformasAgregadasSinMenores/`. |
| `id_entry` | `atom:id` | `https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/20787996` (`plataforma_..._205008_13.atom`) · `https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20701550` (`agregadas_..._20261201_030043_1.atom`) | Identificador único de la licitación en PLACSP; se repite cuando hay versiones actualizadas. |
| `actualizado` | `atom:updated` | `2026-11-24T11:16:58.170+01:00` (`plataforma_..._205008_13.atom`, `.../20787996`) | Marca temporal de la última modificación de esa versión de la entrada (no es la fecha del anuncio inicial). |
| `expediente` | `cac-place-ext:ContractFolderStatus/cbc:ContractFolderID` | `CP00155/2026` (`plataforma_..._205008_13.atom`, `.../20787996`) · `79/26` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | También aparece resumido en `atom:summary` tras `Id licitación: `. |
| `organo` | `cac-place-ext:ContractFolderStatus/cac-place-ext:LocatedContractingParty/cac:Party/cac:PartyName/cbc:Name` | `Secretaría General de ASEPEYO. Mutua Colaboradora con la Seguridad Social, num. 151` (`plataforma_..._205008_13.atom`, `.../20787996`) · `Ayuntamiento de Basauri-Alcalde` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | En `agregadas`, además existe `.../cac:Party/cac:AgentParty/cac:PartyName/cbc:Name` con la plataforma autonómica agregadora (ej. `Gobierno Vasco`). |
| `titulo` | `atom:title` (alternativa: `cac-place-ext:ContractFolderStatus/cac:ProcurementProject/cbc:Name`) | `Servicio de publicación de ofertas de trabajo y búsqueda en base de datos de candidatos a través de portal de empleo para ASEPEYO` (`plataforma_..._205008_13.atom`, `.../20787996`) | En `agregadas`, `atom:title` y `ProcurementProject/cbc:Name` a veces difieren (`agregadas_..._20261201_030043_1.atom`, `.../20858431`: `atom:title` tiene el título corto del contrato y `cbc:Name` una descripción larga). Conviene usar `atom:title`. |
| `enlace` | `atom:link/@href` | `https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=OoYQZ5dHzvx9Zh%2FyRJgM8w%3D%3D` (`plataforma_..._205008_13.atom`, `.../20787996`) · `https://www.contratacion.euskadi.eus/webkpe00-kpeperfi/es/contenidos/anuncio_contratacion/expjaso750227/es_doc/index.html` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Solo hay un `<atom:link>` por `<entry>` en las muestras. En `plataforma` apunta a PLACSP; en `agregadas` apunta al portal autonómico de origen. |
| `importe_sin_iva` | `cac-place-ext:ContractFolderStatus/cac:ProcurementProject/cac:BudgetAmount/cbc:TaxExclusiveAmount` | `53170` (`plataforma_..._205008_13.atom`, `.../20787996`) · `8122.51` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Atributo `currencyID="EUR"`. Si hay lotes, cada `cac:ProcurementProjectLot` en `plataforma` puede llevar su propio `BudgetAmount/cbc:TaxExclusiveAmount`. En concesiones de `agregadas` puede faltar (solo viene `EstimatedOverallContractAmount`). |
| `importe_con_iva` | `cac-place-ext:ContractFolderStatus/cac:ProcurementProject/cac:BudgetAmount/cbc:TotalAmount` | `64335.7` (`plataforma_..._205008_13.atom`, `.../20787996`) · **Ausente (`None`)** en `agregadas` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | En `plataforma` está presente en el 100 % de las entradas del mes; en `agregadas` falta en el 100 % (24.245/24.245 entradas). |
| `cpvs` | `cac-place-ext:ContractFolderStatus/cac:ProcurementProject/cac:RequiredCommodityClassification/cbc:ItemClassificationCode` (y en lotes: `cac:ProcurementProjectLot/cac:ProcurementProject/cac:RequiredCommodityClassification/cbc:ItemClassificationCode`) | `['72400000']` (`plataforma_..._205008_13.atom`, `.../20787996`) · Lotes con CPV distinto al padre: padre `['32320000']`, lotes `['32520000', '32000000']` (`plataforma_..._205008_13.atom`, `.../20571689`) | Conviene recoger los `ItemClassificationCode` tanto del `ProcurementProject` global como de todos los `ProcurementProjectLot`, deduplicando en orden. |
| `fecha_anuncio` | `cac-place-ext:ContractFolderStatus/cac-place-ext:ValidNoticeInfo[cbc-place-ext:NoticeTypeCode='DOC_CN']/cac-place-ext:AdditionalPublicationStatus/cac-place-ext:AdditionalPublicationDocumentReference/cbc:IssueDate` | `2026-11-24` (junto con `2026-10-27` en el mismo expediente; `plataforma_..._205008_13.atom`, `.../20787996`) · `2026-11-24` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`, quinto bloque `DOC_CN`) | Puede haber múltiples `ValidNoticeInfo` con `DOC_CN` y múltiples `AdditionalPublicationStatus` (`Perfil del contratante`, `DOUE`, `BOE`, `BOCM`). Ver sección "Rarezas". |
| `fin_plazo_fecha` | `cac-place-ext:ContractFolderStatus/cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndDate` | `2026-12-03` (`plataforma_..._205008_13.atom`, `.../20787996`) · `2026-11-02` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Falta ocasionalmente (sobre todo en estados `RES`/`ADJ`/`PRE` o procedimientos negociados sin publicidad). |
| `fin_plazo_hora` | `cac-place-ext:ContractFolderStatus/cac:TenderingProcess/cac:TenderSubmissionDeadlinePeriod/cbc:EndTime` | `14:00:00` (`plataforma_..._205008_13.atom`, `.../20787996`) · `18:00:00` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Formato `HH:MM:SS` sin sufijo de zona horaria; cuando aparece, `cbc:Description` indica `Hora peninsular`. Falta siempre que falta `EndDate`. |
| `url_pcap` | `cac-place-ext:ContractFolderStatus/cac:LegalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI` | `https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?cifrado=...` (`plataforma_..._205008_13.atom`, `.../20787996`, `cbc:ID` = `e4tRr...` / `.pdf`) · `https://www.contratacion.euskadi.eus/ac70cPublicidadWar/downloadDokusiREST/descargaFicheroPublicadoPorIdFichero?idFichero=14035775&R01HNoPortal=true` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Falta en entradas `PRE` o sin pliego publicado, y en el 100 % de las entradas de Andalucía, Galicia, Navarra y La Rioja en `agregadas`. |
| `url_ppt` | `cac-place-ext:ContractFolderStatus/cac:TechnicalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI` | `https://contrataciondelestado.es/FileSystem/servlet/GetDocumentByIdServlet?cifrado=...` (`plataforma_..._205008_13.atom`, `.../20787996`) · `https://www.contratacion.euskadi.eus/ac70cPublicidadWar/downloadDokusiREST/descargaFicheroPublicadoPorIdFichero?idFichero=14035776&R01HNoPortal=true` (`agregadas_..._20261201_030043_1.atom`, `.../20701550`) | Misma casuística que `url_pcap`. En ambos puede haber archivos `.zip`, `.docx` o `.rar` además de `.pdf`. |

---

## Rarezas

### 1. ¿Dónde está el `IssueDate` del anuncio `DOC_CN` y qué otros tipos de documento/anuncio aparecen?
Está en:
`cac-place-ext:ContractFolderStatus/cac-place-ext:ValidNoticeInfo` cuando `cbc-place-ext:NoticeTypeCode` es `DOC_CN`, bajando por `cac-place-ext:AdditionalPublicationStatus/cac-place-ext:AdditionalPublicationDocumentReference/cbc:IssueDate`.

Dos detalles importantes observados en las muestras:
- **Múltiples `DOC_CN` y múltiples medios en la misma entrada:** en `plataforma_licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom` (`.../20787996`), hay dos `ValidNoticeInfo` con `DOC_CN`: uno para `DOUE` (`2026-11-24`) y otro para `Perfil del contratante` con **dos** `AdditionalPublicationDocumentReference` (`2026-10-27` y `2026-11-24`). En `agregadas_PlataformasAgregadasSinMenores_20261201_030043_1.atom` (`.../20701550`), aparecen cinco bloques `DOC_CN` (`2026-10-15`, `2026-10-30`, `2026-11-02`, `2026-11-03` y `2026-11-24`) porque el portal de origen republica modificaciones como nuevos `DOC_CN`.
- **Fechas distintas entre medios:** dentro de un mismo `DOC_CN`, `DOUE` o `BOE`/`BOCM` suelen tener un `IssueDate` distinto al de `Perfil del contratante` (ej. `plataforma_..._205008_13.atom`, `.../20906490`: `BOE` `2026-11-19`, `DOUE` `2026-11-13`; `agregadas_..._20261201_030043_1.atom`, `.../20891215`: `Perfil del contratante` `2026-11-11`, `DOUE` `2026-11-12`).
- **Otros `NoticeTypeCode` vistos en el mes completo (`202611`):**
  - `plataforma`: `DOC_CN` (63.976), `DOC_CD` (50.078, pliegos/documentación), `DOC_CAN_ADJ` (29.798, adjudicación), `DOC_FORM` (18.784, formalización), `DOC_PIN` (3.794, anuncio previo), `DOC_MOD` (2.519, modificación), `DOC_PIN_RTL` (1.307), `DESISTIMIENTO` (279), `DOC_CCN` (159, corrección/rectificación), `RENUNCIA` (45), `DOC_DESC` (6), `DOC_ATPV` (3).
  - `agregadas`: `DOC_CN` (47.242), `DOC_CAN_ADJ` (18.760), `DOC_FORM` (14.432), `DOC_MOD` (1.417), `DOC_PIN` (392), `DESISTIMIENTO` (120), `ANUL_CN` (31), `ANUL_CAN_ADJ` (24), `RENUNCIA` (14), `ANUL_FORM` (5), `ANUL_PIN` (3).

### 2. ¿Qué pasa cuando hay lotes? ¿Dónde están el importe sin IVA y los CPV de cada lote y del total?
Depende de la fuente:
- **En `plataforma`:** los lotes van en `cac:ProcurementProjectLot` (71/499 entradas en la muestra). Cada lote tiene su propio `<cac:ProcurementProject>` con `<cac:BudgetAmount><cbc:TaxExclusiveAmount>` y `<cbc:TotalAmount>`, además de su `<cac:RequiredCommodityClassification><cbc:ItemClassificationCode>`.
  - Ejemplo 1 (`plataforma_..._205008_13.atom`, `.../20571689`, 5 lotes): el `ProcurementProject` global solo declara el CPV `32320000`, mientras que los lotes contienen CPVs distintos (`32000000`, `32520000`) que **no están** en el nodo global (5 de las 71 entradas con lotes de la muestra tienen CPVs solo a nivel de lote).
  - Ejemplo 2 (`plataforma_..._205008_13.atom`, `.../19879772`, 3 lotes): el `ProcurementProject` global declara `TaxExclusiveAmount = 175000`, mientras que el lote 1 declara `195000` y el lote 2 declara `180000` (el nodo global no siempre coincide con la suma de los lotes).
- **En `agregadas`:** los lotes en `cac:ProcurementProjectLot` (96/343 en `agregadas_..._20261201_030043_1.atom`, 103/361 en `agregadas_..._20261110_030036_1.atom`) **solo** traen `<cbc:ID schemeName="ID_LOTE">` y `<cac:ProcurementProject><cbc:Name>`. En ninguna entrada de las muestras de `agregadas` aparece importe ni CPV dentro de `ProcurementProjectLot`; ambos solo figuran en el `ProcurementProject` global.

### 3. ¿Puede faltar `TaxExclusiveAmount`, `EndDate` o `EndTime`? ¿Con qué frecuencia?
Sí, con comportamiento distinto por campo:
- **`TotalAmount` (`importe_con_iva`):** en `plataforma` no falta nunca en la muestra (0/499) ni en el mes (0/60.554); en `agregadas` falta en el **100 %** (343/343 en `agregadas_..._20261201_030043_1.atom`, 361/361 en `agregadas_..._20261110_030036_1.atom` y 24.245/24.245 en todo el mes).
- **`TaxExclusiveAmount` (`importe_sin_iva`):** en las 3 muestras no falta ninguna vez (0/499, 0/343, 0/361), y en `plataforma` tampoco en todo el mes (0/60.554). Sin embargo, en `agregadas` sí falta en **31 de 24.245 entradas (0,13 %)** del mes (ej. concesiones de servicios que solo informan `EstimatedOverallContractAmount`, como `PlataformasAgregadasSinMenores_20261104_030039.atom`, `.../20831463`, donde `<cac:BudgetAmount>` contiene únicamente `<cbc:EstimatedOverallContractAmount currencyID="EUR">971134.75</cbc:EstimatedOverallContractAmount>`).
- **`EndDate` y `EndTime` (`fin_plazo_fecha`, `fin_plazo_hora`):** faltan siempre juntos (cuando falta uno falta el otro). Frecuencia en las muestras:
  - `plataforma_..._205008_13.atom`: **46 / 499 (9,2 %)** (ej. `.../21009646`, estado `RES`, `ProcedureCode = 1`). En todo el mes de `plataforma`: 4.338 / 60.554 (7,2 %).
  - `agregadas_..._20261201_030043_1.atom`: **36 / 343 (10,5 %)** (ej. `.../21030611`, estado `ADJ`, `ProcedureCode = 3`). En todo el mes de `agregadas`: 2.244 / 24.245 (9,3 %).
  - `agregadas_..._20261110_030036_1.atom`: **30 / 361 (8,3 %)** (ej. `.../20870908`, estado `RES`, `ProcedureCode = 1`).

### 4. ¿Cómo aparecen varias versiones de la misma licitación y cómo se reconoce la última?
Una misma licitación mantiene exactamente el mismo `<atom:id>` y vuelve a publicarse como un nuevo `<atom:entry>` (en el mismo archivo `.atom` o en archivos de días distintos) cada vez que cambia su estado, sus documentos o se corrige algún dato.
- **Cómo reconocer la última:** comparando `<atom:updated>` (timestamp ISO 8601 ordenable lexicográficamente). Además, los feeds vienen ordenados de más reciente a más antiguo, por lo que la primera aparición al recorrer los archivos desde el feed principal suele ser la más reciente, aunque es más seguro deduplicar explícitamente quedándose con el mayor `atom:updated`.
- **Ejemplo real:** en `agregadas_PlataformasAgregadasSinMenores_20261110_030036_1.atom`, `https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/20840578` aparece 2 veces:
  1. Versión más reciente: `<atom:updated>2026-11-09T10:04:39.104+01:00</atom:updated>`, con nuevo `<atom:link>` (`.../300932581`) y nuevas URLs de descarga en `LegalDocumentReference`/`TechnicalDocumentReference`.
  2. Versión anterior: `<atom:updated>2026-11-06T18:00:26.970+01:00</atom:updated>`, con el enlace previo (`.../300931529`).

### 5. ¿Cómo son las entradas borradas?
Aparecen como elementos `<at:deleted-entry>` (espacio de nombres `http://purl.org/atompub/tombstones/1.0`) hijos directos de `<feed>`, situados normalmente al principio del archivo antes de los `<entry>`. Llevan los atributos `ref` (el `id_entry` borrado), `when` (timestamp ISO) y un hijo `<at:comment type="..."/>`.
- **Ejemplo en `plataforma`** (`plataforma_..._205008_13.atom`, 1 borrada):
  ```xml
  <at:deleted-entry ref="https://contrataciondelestado.es/sindicacion/licitacionesPerfilContratante/21009695" when="2026-11-24T11:56:12.502+01:00">
      <at:comment type="ANULADA"/>
  </at:deleted-entry>
  ```
- **Ejemplo en `agregadas`** (`agregadas_..._20261110_030036_1.atom`, 139 borradas, todas `CERRADA`):
  ```xml
  <at:deleted-entry ref="https://contrataciondelestado.es/sindicacion/PlataformasAgregadasSinMenores/8503460" when="2026-11-09T00:00:54.376+01:00">
      <at:comment type="CERRADA"/>
  </at:deleted-entry>
  ```

### 6. ¿Dónde están las URL del PCAP y del PPT? ¿Hay otros documentos?
- **PCAP:** `ContractFolderStatus/cac:LegalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI` (con el nombre del archivo en `cbc:ID`).
- **PPT:** `ContractFolderStatus/cac:TechnicalDocumentReference/cac:Attachment/cac:ExternalReference/cbc:URI`.
- **Otros documentos:** en `plataforma`, son muy frecuentes los nodos `ContractFolderStatus/cac:AdditionalDocumentReference` (264 / 499 entradas en `plataforma_..._205008_13.atom`), que enlazan memorias justificativas, resoluciones o anexos (ej. `.../20787996`: `cbc:ID` = `ANEXOS CP001552026.docx`; `.../21009641`: `Memoria Justificativa de Inicio de Expediente.pdf`). En las dos muestras de `agregadas`, no aparece ningún `AdditionalDocumentReference` (0/343 y 0/361).
- En las 3 muestras, además de `.pdf` (1.879 referencias entre PCAP y PPT), aparecen `.zip` (23), `.docx` (2), `.rar` (1) y 2 sin extensión en `cbc:ID`.

### 7. Diferencias de estructura entre `plataforma` y `agregadas`
1. **`TotalAmount`:** presente siempre en `plataforma`; ausente en el 100 % de `agregadas`.
2. **Enlaces de pliegos (`LegalDocumentReference` / `TechnicalDocumentReference`):** en `agregadas` solo los incluyen Cataluña, Euskadi y Comunidad de Madrid; Andalucía, Galicia, Navarra y La Rioja omiten ambos nodos en el XML (0 % de cobertura en XML).
3. **`AdditionalDocumentReference`:** frecuente en `plataforma` (52,9 % en la muestra); ausente en las muestras de `agregadas`.
4. **Lotes (`ProcurementProjectLot`):** en `plataforma` incluyen `BudgetAmount` y `RequiredCommodityClassification` propios; en `agregadas` solo traen `cbc:ID` y `cac:ProcurementProject/cbc:Name`.
5. **Órgano / agregador:** `agregadas` incluye `LocatedContractingParty/cac:Party/cac:AgentParty` con la comunidad autónoma origen, y usa `schemeName="ID_OC_PLAT"` en lugar de `DIR3`/`NIF`/`ID_PLATAFORMA`.
6. **`atom:link`:** en `plataforma` apunta a la ficha en `contrataciondelestado.es`; en `agregadas` apunta al portal autonómico externo.
7. **`atom:title` vs `ProcurementProject/cbc:Name`:** en `agregadas` pueden ser distintos (el título corto frente a la descripción del objeto); en `plataforma` coinciden.
8. **`at:deleted-entry`:** mucho más frecuente en `agregadas` (1.740 en noviembre, `type="CERRADA"`) que en `plataforma` (129, `type="ANULADA"`).

### 8. Codificación, formato de fechas, horas e importes
- **Codificación:** `UTF-8` (`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>`).
- **Fechas (`IssueDate`, `EndDate`):** ISO `YYYY-MM-DD` (ej. `2026-11-24`, `2026-12-03`).
- **Timestamps (`atom:updated`, `when`):** ISO 8601 con milisegundos y desplazamiento horario (ej. `2026-11-24T11:16:58.170+01:00`).
- **Horas (`EndTime`):** `HH:MM:SS` sin desplazamiento horario (ej. `14:00:00`, `23:59:00`); cuando acompaña `cbc:Description`, indica `Hora peninsular`.
- **Importes (`TaxExclusiveAmount`, `TotalAmount`, `EstimatedOverallContractAmount`):** número decimal con punto `.` y sin separador de miles (ej. `53170`, `64335.7`, `8122.51`). Moneda en atributo `currencyID="EUR"` en el 100 % de las apariciones en las muestras.

---

## Recuento del 24/11

Conteo ejecutado sobre todos los archivos `.atom` descomprimidos de los ZIP de noviembre de 2026 (`122` archivos en `plataforma`, `52` en `agregadas`) buscando entradas con `ValidNoticeInfo[NoticeTypeCode='DOC_CN']` e `IssueDate == '2026-11-24'`, y CPVs (tanto globales como en lotes) que empiecen por `72` o `48`:

| Fuente | Archivos `.atom` | Entradas totales del mes | Entradas con `DOC_CN` `2026-11-24` (bruto) | `id_entry` únicos con `DOC_CN` `2026-11-24` (dedup. por `updated`) | `id_entry` únicos donde `2026-11-24` es la **primera** fecha `DOC_CN` | Con CPV `72*` o `48*` (bruto / únicos / primera fecha) |
|---|---:|---:|---:|---:|---:|---|
| `plataforma` | 122 | 60.554 | 528 | 476 | 414 | 31 / **30** / 21 |
| `agregadas` | 52 | 24.245 | 419 | 339* | 162 | 38 / **29** / 14 |
| **Total** | **174** | **84.799** | **947** | **815** | **576** | **69 / 59 / 35** |

*\*Nota sobre `agregadas`:* sin deduplicar por `updated` salen `340` `id_entry` únicos con algún `DOC_CN` `2026-11-24`; al conservar exclusivamente la última versión (`atom:updated` más reciente) quedan `339` (1 entrada perdió o modificó el aviso). Además, nótese la diferencia entre "algún `DOC_CN` con `2026-11-24`" (`476` + `339` = `815`) y "`2026-11-24` como fecha de primer anuncio `DOC_CN`" (`414` + `162` = `576`), debida a republicaciones/rectificaciones emitidas como nuevos bloques `DOC_CN`.

**Método y comando empleado:**
Scripts en `exploracion/scripts/descargar_zips.py` y `exploracion/scripts/analizar_atoms.py` (usando `xml.etree.ElementTree` de Python 3.14 en `.venv`):
```powershell
C:\Licitaciones\.venv\Scripts\python.exe C:\Licitaciones\exploracion\scripts\analizar_atoms.py
```
