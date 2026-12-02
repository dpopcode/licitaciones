# AG-001 · Exploración de los XML reales de PLACSP y de las fichas web

- **Estado:** ACEPTADO
- **Tarea del tablero:** F1-T1, F1-T2, F1-T3
- **Creado por:** CC · 2026-12-02
- **Modo:** automático

## Contexto
CC va a escribir `src/parser.py` (F2-T2) y `src/pliegos.py` (F4-T1) y necesita saber cómo son los datos de
verdad, no como dice la documentación. El parser convierte cada `<entry>` de los ATOM de PLACSP en un
`Licitacion` (ver `src/modelos.py`); el módulo de pliegos descarga el PCAP y el PPT de cada candidata.
Fuentes y criterios: `config.py` y `docs/DECISIONES.md` (D2, D5, D6).

## Qué hacer
### F1-T1 · Muestras
1. Descarga el ZIP mensual de noviembre de 2026 (`MES = 202611`) de las dos fuentes de `config.py`
   (`FUENTES["plataforma"]` y `FUENTES["agregadas"]`). Guarda los ZIP y lo descomprimido **fuera del
   repositorio**, en `%TEMP%\licitaciones_ag001\`. Si un ZIP no existe o no se puede bajar, anota la URL,
   el código HTTP y lo que hayas probado.
2. Copia **sin modificar** 3 archivos `.atom` a `exploracion/muestras/`:
   - `plataforma_<nombre-original>.atom`: uno de la fuente plataforma que contenga al menos una entrada
     con anuncio de licitación (`DOC_CN`) con `IssueDate` 2026-11-24.
   - `agregadas_<nombre-original>.atom`: lo mismo para la fuente agregadas.
   - Un tercero (de cualquier fuente) que contenga al menos una de estas rarezas, la que encuentres:
     licitación con lotes, entrada borrada (`at:deleted-entry`), o la misma licitación repetida en varias versiones.
   Si hay varios candidatos, elige el más pequeño. Ningún archivo debe superar 20 MB; si todos lo superan,
   no lo copies y explica el tamaño en la entrega.
3. Escribe `exploracion/muestras/LEEME.md`: para cada muestra, fuente, nombre original, tamaño, número de
   entradas y por qué la has elegido (qué caso cubre).

### F1-T2 · Mapeo de campos
4. Escribe `exploracion/mapeo_campos.md` con una tabla: **campo de `Licitacion`** | **ruta XML real**
   (con prefijos de espacio de nombres, y la declaración de cada prefijo al principio del documento) |
   **ejemplo real** (valor copiado de una muestra, indicando archivo y `id_entry`) | **notas**.
   Cubre todos los campos de `Licitacion`, en ambas fuentes si difieren.
5. En una sección "Rarezas", documenta con un ejemplo real cada una de estas preguntas (o "no encontrado"):
   - ¿Dónde está el `IssueDate` del anuncio `DOC_CN` y qué otros tipos de documento/anuncio aparecen?
   - ¿Qué pasa cuando hay lotes? ¿Dónde están el importe sin IVA y los CPV de cada lote y del total?
   - ¿Puede faltar `TaxExclusiveAmount`, `EndDate` o `EndTime`? ¿Con qué frecuencia en las muestras?
   - ¿Cómo aparecen varias versiones de la misma licitación y cómo se reconoce la última?
   - ¿Cómo son las entradas borradas?
   - ¿Dónde están las URL del PCAP (`LegalDocumentReference`) y del PPT (`TechnicalDocumentReference`)?
     ¿Hay otros documentos (anexos, `AdditionalDocumentReference`)?
   - Diferencias de estructura entre plataforma y agregadas.
   - Codificación, formato de fechas, horas e importes (separador decimal, moneda).
6. Una sección "Recuento del 24/11" con: nº de entradas con `DOC_CN` e `IssueDate` 2026-11-24 en cada
   fuente, y cuántas de ellas tienen algún CPV que empiece por 72 o 48. Indica cómo lo has contado
   (comando o script).

### F1-T3 · Fichas web y pliegos
7. Escribe `exploracion/fichas_web.md` a partir de al menos 3 licitaciones reales del 24/11 de la fuente
   plataforma y 3 de agregadas (con su `id_entry` y enlace):
   - Qué URL de la entrada lleva a la ficha web y qué datos muestra la ficha.
   - Dónde están el PCAP y el PPT en la ficha, y si sus URL del XML se pueden descargar con una petición
     HTTP simple (`requests`/`curl`, sin JavaScript ni sesión): código HTTP, `Content-Type`, si empieza por `%PDF`.
   - Para agregadas: en qué plataformas autonómicas o externas están los pliegos (lista de dominios vistos)
     y si se pueden descargar directamente.
   - Problemas encontrados (redirecciones, cookies, captchas, documentos en HTML en vez de PDF, ZIP…).
8. Si escribes algún script para contar o descargar, guárdalo en `exploracion/scripts/` (debe cumplir D8).

## Alcance
- **Puedes escribir en:** `exploracion/` (incluidas `exploracion/muestras/` y `exploracion/scripts/`),
  `docs/PROPUESTAS.md`, este encargo (estado y sección "Entrega") y `%TEMP%\licitaciones_ag001\` (fuera del repo).
- **Puedes leer:** todo el repositorio salvo lo prohibido abajo; las webs de PLACSP y de las plataformas
  autonómicas. Puedes usar el Python de `.venv` (no instales nada en él).
- **No toques / no mires:** `src/`, `tests/`, `config.py`, `scripts/`, `data/`, `web/`, el resto de `docs/`.
  No hagas commits ni cambies de rama. No borres `exploracion/prueba.md`.

## Entregables
- `exploracion/muestras/*.atom` — 3 archivos reales sin modificar, cada uno ≤ 20 MB.
- `exploracion/muestras/LEEME.md` — Markdown.
- `exploracion/mapeo_campos.md` — Markdown con tabla de campos, rarezas y recuento del 24/11.
- `exploracion/fichas_web.md` — Markdown.
- `exploracion/scripts/*.py` — opcional.

## Criterios de aceptación
- [x] Hay 3 `.atom` en `exploracion/muestras/`, cada uno ≤ 20 MB, XML bien formado, y al menos uno de
      plataforma y uno de agregadas tienen entradas `DOC_CN` con `IssueDate` 2026-11-24 (o un motivo real de por qué no).
- [x] `mapeo_campos.md` cubre los 16 campos de `Licitacion` con ruta XML y un ejemplo real localizable
      en las muestras (archivo + `id_entry`).
- [x] Cada pregunta de "Rarezas" tiene respuesta con ejemplo real o "no encontrado".
- [x] El recuento del 24/11 indica cifras por fuente y el método usado.
- [x] `fichas_web.md` cubre ≥ 3 licitaciones de cada fuente con resultado HTTP real de PCAP y PPT.
- [x] No hay datos inventados: todo valor citado aparece en una muestra o en una respuesta HTTP real.
- [x] Sin cambios fuera de las rutas permitidas.
- [x] Cumple la regla de comentarios D8 (si incluye código).

---

## Entrega (la rellena AG)
- **Estado final:** ENTREGADO
- **Archivos creados o cambiados:**
  - `exploracion/muestras/plataforma_licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom` (13,15 MB)
  - `exploracion/muestras/agregadas_PlataformasAgregadasSinMenores_20261201_030043_1.atom` (3,69 MB)
  - `exploracion/muestras/agregadas_PlataformasAgregadasSinMenores_20261110_030036_1.atom` (3,31 MB)
  - `exploracion/muestras/LEEME.md`
  - `exploracion/mapeo_campos.md`
  - `exploracion/fichas_web.md`
  - `exploracion/scripts/descargar_zips.py`
  - `exploracion/scripts/analizar_atoms.py`
  - `exploracion/scripts/inspeccionar_detalles.py`
  - `exploracion/scripts/probar_fichas_y_pliegos.py`
  - `docs/PROPUESTAS.md` (propuestas P1–P4)
  - `docs/encargos/AG-001-exploracion-xml-y-fichas.md` (estado y entrega)
- **Resumen (3-5 líneas):**
  Descargados los ZIP mensuales `202611` de `plataforma` (122 `.atom`, 60.554 entradas) y `agregadas` (52 `.atom`, 24.245 entradas) en `%TEMP%\licitaciones_ag001\`, seleccionadas 3 muestras reales ≤ 20 MB en `exploracion/muestras/` y documentados todos los campos de `Licitacion`, las 8 rarezas y el recuento del `2026-11-24` en `exploracion/mapeo_campos.md`. Probadas 10 licitaciones reales del 24/11 (3 de `plataforma` y 7 de todos los dominios de `agregadas`) en `exploracion/fichas_web.md`. Todos los scripts cumplen D8 y pasan `ruff check` y `ruff format`.
- **Hallazgos o rarezas:**
  - WAF en `contrataciondelestado.es`: rechaza `HEAD` y devuelve `"Request Rejected"` (HTTP 200, 244–245 B) si `requests.get` usa `User-Agent` por defecto o `"Mozilla/5.0"` en ZIPs y fichas web; con `User-Agent` completo de navegador funciona (`GetDocumentByIdServlet` sí devuelve `%PDF` directo).
  - En `agregadas`, `TotalAmount` falta en el 100 % (24.245/24.245) y 4 de las 7 comunidades (Andalucía, Galicia, Navarra, La Rioja) omiten `LegalDocumentReference` y `TechnicalDocumentReference` en el XML; Euskadi devuelve PDFs con `Content-Type: ""`.
  - Múltiples bloques `DOC_CN` por entrada (sobre todo republicaciones en `agregadas`): 815 licitaciones únicas tienen algún `DOC_CN` el `2026-11-24` (59 con CPV `72`/`48`), pero solo 576 tienen `2026-11-24` como primera fecha `DOC_CN` (35 con CPV `72`/`48`).
  - En `plataforma`, los CPV pueden aparecer solo dentro de `ProcurementProjectLot` sin estar en el proyecto global (5/71 entradas con lotes de la muestra).
- **Propuestas** (si las hay, también en `docs/PROPUESTAS.md`):
  Registradas P1–P4 en `docs/PROPUESTAS.md` (criterio `fecha_anuncio` ante varios `DOC_CN`, `User-Agent` de navegador + solo `GET` contra PLACSP, CPVs en lotes + `atom:title`, y validación por firma `%PDF` + flujo manual para las 4 CCAA sin URLs de pliegos en XML).

## Revisión (la rellena CC)
- **Resultado:** ACEPTADO
- **Motivo / qué falta:** Cumple todos los criterios. CC ha verificado de forma independiente tamaños, XML bien formado, recuentos `DOC_CN` 24/11 de las muestras (87 y 2), entradas borradas y los valores de `20787996`, `20571689` y `20701550`. El criterio pedía 16 campos por error de CC: `Licitacion` tiene 15 y están todos. Errata menor sin impacto: `muestras/LEEME.md` llama al ZIP de plataforma `..._20261126.zip`; es `..._202611.zip`.
