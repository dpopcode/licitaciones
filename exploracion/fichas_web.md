# Exploración de fichas web y descarga de pliegos (`24/11/2026`)

Pruebas ejecutadas sin JavaScript ni sesión previa mediante `exploracion/scripts/probar_fichas_y_pliegos.py` (`requests.get` con `User-Agent` por defecto de `python-requests` y con `User-Agent` de navegador Chrome) sobre 10 licitaciones reales con `DOC_CN` del `2026-11-24`: 3 de `plataforma` y 7 de `agregadas` (1 de cada uno de los 7 dominios autonómicos observados en todo noviembre de 2026).

---

## 1. Fuente `plataforma` (PLACSP estatal)

### Qué URL lleva a la ficha y qué muestra
- **URL:** `atom:entry/atom:link/@href` (`https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=...`).
- **Comportamiento HTTP de la ficha:**
  - Con `User-Agent` por defecto de `requests`: devuelve **HTTP 200** con un bloqueo WAF de **244 bytes** (`<title>Request Rejected</title>`).
  - Con `User-Agent` de navegador: devuelve **HTTP 200** (~121–132 KB de HTML renderizado en servidor tras redirigir al portlet `/wps/portal/plataforma/buscadores/detalle/...`).
- **Datos visibles en la ficha:** órgano de contratación, número de expediente, objeto del contrato, estado de la licitación, financiación UE, presupuesto base sin impuestos, valor estimado, tipo de contrato, código CPV, lugar de ejecución, procedimiento, tramitación, forma de presentación y fecha/hora límite de ofertas.
- **Dónde están el PCAP y el PPT en la ficha:** en la tabla final **"Anuncios y documentos"** (*Advertisements and documents*), fila **`Pliego`** (junto a `Anuncio de Licitación` y `Otros Documentos`), con enlaces directos a `GetDocumentByIdServlet?...` que coinciden con las URL del XML (`LegalDocumentReference` y `TechnicalDocumentReference`).

### Licitaciones probadas (`plataforma`)

| `id_entry` | Expediente | Ficha (`enlace`) | PCAP (`requests` sin / con UA) | PPT (`requests` sin / con UA) |
|---|---|---|---|---|
| `.../licitacionesPerfilContratante/21009773` | `1126.1026R` | [Ficha PLACSP](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=1v7l5lkVrYeGCFcHcNGIlQ%3D%3D) — Sin UA: `200` *Request Rejected* (244 B). Con UA: `200` HTML (121.165 B). | `200`, `application/pdf`, `%PDF-1.7` (ambos) | `200`, `application/pdf`, `%PDF-1.7` (ambos) |
| `.../licitacionesPerfilContratante/20787996` | `CP00155/2026` | [Ficha PLACSP](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=OoYQZ5dHzvx9Zh%2FyRJgM8w%3D%3D) — Sin UA: `200` *Request Rejected* (244 B). Con UA: `200` HTML (131.692 B). | `200`, `application/pdf`, `%PDF-1.4` (ambos) | `200`, `application/pdf`, `%PDF-1.7` (ambos) |
| `.../licitacionesPerfilContratante/21009671` | `PSS/2026/0000104435` | [Ficha PLACSP](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=F0h0vGDr7A0tm4eBPtV6eQ%3D%3D) — Sin UA: `200` *Request Rejected* (244 B). Con UA: `200` HTML (121.223 B). | `200`, `application/pdf`, `%PDF-1.4` (ambos) | `200`, `application/pdf`, `%PDF-1.4` (ambos) |

- **Observación técnica en `GetDocumentByIdServlet`:** en las 3 pruebas, la descarga directa del PCAP y del PPT funcionó en HTTP simple (`200`, `application/pdf`, `%PDF-`), fijando cookies de balanceo (`TS0177f194`), sin enviar `Content-Length` (transferencia *chunked*) y sin necesitar JavaScript ni sesión previa. Sin embargo, para las descargas de ZIP/fichas en `contrataciondelestado.es` sí es imprescindible usar `GET` y `User-Agent` de navegador.

---

## 2. Fuente `agregadas` (plataformas autonómicas)

### Lista completa de dominios vistos en noviembre de 2026 (52 archivos `.atom`, 24.245 entradas)

| Dominio (`atom:link/@href`) | Comunidad / Plataforma | Entradas en el mes | ¿Trae URLs de PCAP/PPT en el XML? | Documentos XML en el mes | ¿Descarga directa HTTP de los pliegos del XML? |
|---|---|---:|---|---:|---|
| `contractaciopublica.cat` | Generalitat de Catalunya | 10.476 | Sí | 19.835 | **Sí** (`200`, `application/pdf`, `%PDF-`) |
| `www.contratacion.euskadi.eus` | Gobierno Vasco (Kontratazioa) | 5.537 | Sí | 10.194 | **Sí** (`200`, `Content-Type` vacío `""`, `%PDF-`) |
| `www.juntadeandalucia.es` | Junta de Andalucía (SIREC) | 3.823 | **No** | 0 | No aplica (no hay URL en XML; ficha es SPA Angular) |
| `contratos-publicos.comunidad.madrid` | Comunidad de Madrid | 2.939 | Sí | 5.635 | **Sí** (`200`, `application/pdf`, `%PDF-`) |
| `www.contratosdegalicia.gal` | Xunta de Galicia | 712 | **No** | 0 | No aplica (no hay URL en XML; hay que raspar o abrir ficha HTML) |
| `hacienda.navarra.es` | Gobierno de Navarra (SICP) | 551 | **No** | 0 | No aplica (no hay URL en XML; ficha HTML enlaza `mtoGeneraDocumento.aspx`) |
| `www.larioja.org` | Gobierno de La Rioja | 207 | **No** | 0 | No aplica (no hay URL en XML; URL de búsqueda con doble `?`) |

### Licitaciones probadas (`agregadas`, todas del `24/11/2026`)

| `id_entry` (y dominio) | Expediente | Ficha web (`enlace`) | PCAP XML (`requests` sin / con UA) | PPT XML (`requests` sin / con UA) | Notas de la ficha web |
|---|---|---|---|---|---|
| `.../20825532` (`www.contratacion.euskadi.eus`) | `1952` | [Ficha Euskadi](https://www.contratacion.euskadi.eus/webkpe00-kpeperfi/es/contenidos/anuncio_contratacion/expjaso748809/es_doc/index.html) — `200`, HTML `ISO-8859-1` (191.860 B). Muestra expediente, CPV, presupuesto, valor estimado, solvencia, `Pliego de cláusulas administrativas particulares` y `Pliego de bases técnicas`. | `200`, `Content-Type: ""`, `%PDF-1.7` (ambos) | `200`, `Content-Type: ""`, `%PDF-1.7` (ambos) | `downloadDokusiREST` devuelve el PDF limpio, pero **sin cabecera `Content-Type`** ni `Content-Length`. |
| `.../20997641` (`contractaciopublica.cat`) | `8004330008-2026-0011604` | [Ficha Cataluña](https://contractaciopublica.cat/ca/detall-publicacio/eed8f7af-3fd6-4bdd-b7a7-de98a64f5c05/300948818) — `200`, HTML `UTF-8` (8.715 B). Es una **SPA Angular** sin datos ni enlaces en el HTML estático. | `200`, `application/pdf` (`765.579` B), `%PDF-1.7` (ambos) | `200`, `application/pdf` (`132.846` B), `%PDF-1.5` (ambos) | Aunque la ficha requiere JS para verse en navegador, las URLs de `/portal-api/descarrega-document/...` del XML descargan directamente los PDF. |
| `.../20997507` (`contratos-publicos.comunidad.madrid`) | `A/SUM-034878/2026` | [Ficha Madrid](https://contratos-publicos.comunidad.madrid/contrato-publico/suministro-material-fungible-vitrectomia-sencilla-combinada-hospital-universitario) — `200`, HTML `UTF-8` (48.365 B). Muestra datos del expediente, fechas de anuncios y sección `#pcon-pliego-de-condiciones` con PCAP y PPT. | `200`, `application/pdf` (`5.028.807` B), `%PDF-1.6` (ambos) | `200`, `application/pdf` (`573.330` B), `%PDF-1.6` (ambos) | Ficheros estáticos en `/sites/default/files/PCON/...pdf`, descarga directa inmediata. |
| `.../20858411` (`www.juntadeandalucia.es`) | `EXPT26-00040` | [Ficha Andalucía](https://www.juntadeandalucia.es/haciendayadministracionpublica/apl/pdc_sirec/perfiles-licitaciones/detalle-licitacion.jsf?idExpediente=1036313) — Redirección 302 a `/pdc-front-publico/...`, `200` (79.314 B). | Sin URL en XML | Sin URL en XML | **SPA Angular** sin título ni datos en el HTML estático (además responde erróneamente con `Content-Type: application/json` siendo HTML). |
| `.../20997471` (`www.contratosdegalicia.gal`) | `PcPG/2026/829649` | [Ficha Galicia](https://www.contratosdegalicia.gal/licitacion?N=829649) — `200`, HTML `ISO-8859-1` (139.546 B), cookies `JSESSIONID`/`cookiesession1`. Sección `#collapsePliegos` / `#consulta-documentos`. | Sin URL en XML | Sin URL en XML | Los pliegos solo están accesibles entrando en la ficha web. |
| `.../20733973` (`hacienda.navarra.es`) | `3094_SEGEX 267758M` | [Ficha Navarra](https://hacienda.navarra.es/sicpportal/mtoAnunciosModalidad.aspx?cod=26102008460183EC3257) — `200`, HTML `iso-8859-15` (34.865 B), cookies `ASP.NET_SessionId`/`GN`. Sección "Pliegos y documentación complementaria" con enlaces `mtoGeneraDocumento.aspx?DOA=...&DOL=...`. | Sin URL en XML | Sin URL en XML | En la ficha también aparecen documentos `.doc` (ej. anuncio DOUE). |
| `.../20997720` (`www.larioja.org`) | `19-7-2.01-0008/2026` | [Ficha La Rioja](https://www.larioja.org/contratacion-publica/es/licitaciones/consulta-expedientes?homepage=?p_colateral%3D19-7-2.01-0008%2F2026%26p_dia_ini%3D24%26p_mes_ini%3D11%26p_ano_ini%3D2026%26p_dia_fin%3D24%26p_mes_fin%3D11%26p_ano_fin%3D2026%26p_todas%3DN) — `200`, HTML `UTF-8` (29.520 B), cookie `PROXIASESSIONID`. | Sin URL en XML | Sin URL en XML | El enlace XML apunta a un buscador (`consulta-expedientes?homepage=?p_colateral=...` con doble `?`), no a una ficha estática directa con pliegos. |

---

## 3. Resumen de problemas encontrados

1. **Bloqueo WAF en `contrataciondelestado.es`:**
   - Las peticiones `HEAD` con `requests` sufren cierre de conexión (`ConnectionResetError: WinError 10054`).
   - Las peticiones `GET` a los ZIP o a la ficha web con el `User-Agent` por defecto (`python-requests/...`) o con un `User-Agent` corto (`"Mozilla/5.0"`) reciben **HTTP 200** con la página HTML `"Request Rejected"` (244–245 bytes). Es obligatorio enviar un `User-Agent` completo de navegador en las cabeceras de `requests.get`.
2. **4 plataformas autonómicas sin URLs de PCAP/PPT en el XML de `agregadas`:** Andalucía, Galicia, Navarra y La Rioja (5.293 entradas en noviembre) no incluyen `LegalDocumentReference` ni `TechnicalDocumentReference`. Para obtener sus pliegos habrá que acudir a la ficha web (o en el caso de Andalucía, que es SPA Angular, usar navegador o su API interna).
3. **`Content-Type` vacío en Euskadi:** `downloadDokusiREST` devuelve `Content-Type: ""` aunque el cuerpo sea un PDF válido (`%PDF-1.7`); la comprobación debe hacerse por firma mágica (`b"%PDF"`), no solo por cabecera HTTP.
4. **Formatos no PDF en el XML:** aunque la gran mayoría son `.pdf` (1.879 referencias en las 3 muestras), existen enlaces a `.zip` (23), `.docx` (2) y `.rar` (1), además de `AdditionalDocumentReference` con `.docx` en `plataforma`.
5. **No se encontraron CAPTCHAs** en ninguna de las 10 licitaciones ni en las descargas directas de ZIP o pliegos probadas.
