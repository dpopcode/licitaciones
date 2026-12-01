# AG-001 · Exploración de los XML reales de PLACSP y de las fichas web

- **Estado:** PENDIENTE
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
- [ ] Hay 3 `.atom` en `exploracion/muestras/`, cada uno ≤ 20 MB, XML bien formado, y al menos uno de
      plataforma y uno de agregadas tienen entradas `DOC_CN` con `IssueDate` 2026-11-24 (o un motivo real de por qué no).
- [ ] `mapeo_campos.md` cubre los 16 campos de `Licitacion` con ruta XML y un ejemplo real localizable
      en las muestras (archivo + `id_entry`).
- [ ] Cada pregunta de "Rarezas" tiene respuesta con ejemplo real o "no encontrado".
- [ ] El recuento del 24/11 indica cifras por fuente y el método usado.
- [ ] `fichas_web.md` cubre ≥ 3 licitaciones de cada fuente con resultado HTTP real de PCAP y PPT.
- [ ] No hay datos inventados: todo valor citado aparece en una muestra o en una respuesta HTTP real.
- [ ] Sin cambios fuera de las rutas permitidas.
- [ ] Cumple la regla de comentarios D8 (si incluye código).

---

## Entrega (la rellena AG)
- **Estado final:** ENTREGADO / BLOQUEADO
- **Archivos creados o cambiados:**
- **Resumen (3-5 líneas):**
- **Hallazgos o rarezas:**
- **Propuestas** (si las hay, también en `docs/PROPUESTAS.md`):

## Revisión (la rellena CC)
- **Resultado:** ACEPTADO / DEVUELTO
- **Motivo / qué falta:**
