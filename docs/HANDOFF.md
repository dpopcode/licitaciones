# Handoffs entre agentes

(Formato en `AGENTS.md`. La entrada más reciente va arriba.)

## [F3-T1] Filtro del día, Excel de revisión y republicaciones
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado
- **Rama / commit:** `cc/F3-filtro`
- **Archivos cambiados:** `src/filtro.py` (nuevo); `config.py` (`PALABRAS_CLAVE_CON_CONTEXTO`); `docs/DECISIONES.md` (D2, D6); `src/rutas.py`, `src/pipeline.py` (paso `filtrar` conectado); `tests/test_filtro.py` (nuevo); `tests/test_filtro_cpv_lotes.py` (el test de D12 ya no es `xfail`); `docs/TAREAS.md`.
- **Cómo probarlo:**
  ```
  .venv\Scripts\python -m pytest -q
  .venv\Scripts\python -m src.pipeline --fecha 2026-11-24 --paso filtrar
  ```
- **Resultado esperado:** 85 tests en verde. Con los datos reales: **25 candidatas** (16 por CPV y 9 solo por palabra clave; 16 de plataforma y 9 de agregadas) en `data/candidatas.csv` y `data/candidatas.xlsx`, y **13** en `data/republicaciones.csv`, cada una con su `motivo`.
- **Cómo funciona:**
  - Candidata = primera fecha `DOC_CN` del perfil igual al día (D11) + importe sin IVA < 70.000 (D2) + CPV 72/48, también de lotes, o palabra clave en el título (D6, D12).
  - `republicaciones.csv` recoge las licitaciones temáticas y por debajo del importe que tienen la fecha del día en un anuncio posterior o en otro medio. La columna `motivo` dice por qué.
  - El Excel lleva las columnas `excluir` (por defecto `False`), `motivo_exclusion`, `motivo_tematica` (qué CPV o qué palabra la ha hecho temática), `probable_falso_positivo` y `avisos` (sin importe, estado ANUL, borrada del feed o también presente en republicaciones). Tiene la cabecera fija y los filtros activados.
  - **Volver a ejecutar `filtrar` conserva lo que el humano haya marcado en `excluir` y `motivo_exclusion`** (se recupera por `id_entry`). Hay que cerrar el Excel antes de ejecutarlo.
- **Contrato afectado:** Ninguno.
- **Riesgos / pendiente:**
  - **Interpretación de D2 (validada):** una licitación temática del día sin `TaxExclusiveAmount` en el XML entra en candidatas con el aviso «sin importe sin IVA en el XML» en lugar de descartarse. El 24/11 no hay ninguna.
  - **Los 4 casos de agregadas con la fecha según el medio (D11):** ninguno llega a revisión. `20997798` y `20997799` (Galicia, CPV 72) superan los 70.000 € (319.730 € y 644.151 €); `20997507` y `20997511` (Madrid) no son temáticos.
  - **Ruido de las palabras clave (D6):** de las 9 que entran solo por palabra clave, al menos 7 no son del sector. «desarrollo» casa con «Fondo Europeo de Desarrollo Regional», «Cooperación para el Desarrollo» y dos cabalgatas; «plataforma», con plataformas elevadoras. También hay un CPV dudoso: `1126.1026R` (megafonía, CPV 48952000).
- **Encargos a AG abiertos:** ninguno.
- **Decisiones del humano (registradas):** D2: las licitaciones sin importe entran con aviso. D6: el filtro de palabras sigue **amplio**; la regla de contexto (`config.PALABRAS_CLAVE_CON_CONTEXTO`) solo rellena la columna `probable_falso_positivo`, y el Excel ordena esas filas al final.
  - 24/11: 7 marcadas (las 7 claramente ajenas); las 2 buenas que entran por palabra clave quedan sin marcar.
  - **Prueba con otra fecha (20/11):** 38 candidatas, 10 por palabra clave, 8 marcadas. 7 son claramente ajenas (prevención en una obra, gestión documental de una agencia de desarrollo, una festividad, un muro de contención, marketing de una orquesta, atención temprana, servicios técnicos de un proyecto). 1 es dudosa: «consultoría y asistencia técnica para el desarrollo del Programa de incubación de la IAT, startTIC». La marca no la excluye.
- **Necesito del humano:** F3-T2: revisar `data/candidatas.xlsx` (empezando por arriba; las marcadas van al final) y `data/republicaciones.csv`.

## [F2-T1, F2-T2] Descarga de los ZIP mensuales y parser ATOM → `licitaciones.csv`
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado
- **Rama / commit:** `cc/F2-descarga-parser`
- **Archivos cambiados:** `src/descarga.py`, `src/parser.py`, `src/rutas.py` (nuevos); `src/modelos.py` (D11 validado: `estado`, `fechas_republicacion`, `fechas_otros_medios`); `src/pipeline.py` (pasos `descargar` y `parsear` conectados); `tests/test_descarga.py`, `tests/test_parser.py`, `tests/fixtures/sin_expediente.atom` (nuevos); `tests/test_modelos.py`, `tests/test_pipeline.py`; `pyproject.toml` (isort: `src` y `config` son del proyecto); `docs/DECISIONES.md` (D11), `docs/ARQUITECTURA.md`, `docs/TAREAS.md`.
- **Cómo probarlo:**
  ```
  .venv\Scripts\python -m pytest -q
  .venv\Scripts\python -m src.pipeline --fecha 2026-11-24 --paso descargar   # ~3,5 min, 206 MB
  .venv\Scripts\python -m src.pipeline --paso parsear                        # ~1,5 min
  ```
- **Resultado esperado:** 57 tests en verde y 1 `xfail` (D12, a falta del filtro). Con el ZIP 202611 real: 84.783 entradas, 54.760 licitaciones (última versión), 1.869 borradas y 16 descartadas. Anuncios del 24/11: plataforma 476 con cualquier anuncio (30 con CPV 72/48) y 414 con primera fecha (21); agregadas 339 (29) y 162 (16). Coincide con el recuento independiente de AG-001.
- **Contrato afectado:** `Licitacion` (validado por el humano en D11).
- **Riesgos / pendiente:**
  - **16 entradas descartadas** (todas de agregadas, estado `PRE` = anuncio previo, sobre todo de Navarra): no traen `ContractFolderID` y el contrato exige `expediente`. Están en `data/descartadas.csv` con el motivo. Decisión del humano: se dejan apartadas sin cambiar el contrato. **Comprobado: no afectan a ninguna licitación del 24/11.** Ninguna de las 16 tiene un anuncio `DOC_CN` (en ningún medio) ni `TaxExclusiveAmount`. Solo `20909851` sería temática (CPV 72224000), pero no tiene ni fecha ni importe. Por eso no hace falta `data/revision_manual.csv`.
  - La descarga no vuelve a bajar un ZIP que ya existe y es válido. Para un mes en curso (ensayo con una fecha reciente) hay que borrar `data/raw/<fuente>_<mes>.zip` a mano, o añadir una opción `--forzar`.
  - El ZIP del mes solo trae las versiones publicadas ese mes. Las modificaciones de diciembre de una licitación del 24/11 (p. ej. una anulación) no aparecen. Para D11 no importa, porque cada entrada trae todos sus `DOC_CN`.
  - Ejemplo de por qué conviene revisar `republicaciones.csv`: `20787996` (portal de empleo, CPV 72400000, 53.170 €) se publicó en el perfil el 27/10 y se republicó el 24/11, a la vez que salía en el DOUE.
  - Las propuestas P2 (`User-Agent` de navegador y solo `GET`) y P3 (CPV de lotes, `atom:title`, deduplicación) ya están aplicadas.
- **Encargos a AG abiertos:** ninguno.
- **Necesito del humano:** revisar la rama, dar el «sí» al commit y el permiso para hacer push y abrir el PR de la fase F2.

## [D11, D12] Criterio de fecha y CPV de lotes (respuestas a P1 y P3)
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado
- **Rama / commit:** `cc/F0-arranque` (PR de la fase F0 abierto por el humano)
- **Archivos cambiados:** `docs/DECISIONES.md` (D11, D12), `docs/ARQUITECTURA.md` (salida `data/republicaciones.csv`), `docs/TAREAS.md` (F2-T2, F3-T1, F7-T1), `tests/test_filtro_cpv_lotes.py`, `tests/fixtures/cpv_72_solo_en_lote.atom`
- **Cómo probarlo:** `.venv\Scripts\python -m pytest -q -rx`
- **Resultado esperado:** 38 en verde y 1 `xfail`. El test de D12 usa una entrada real copiada sin cambios del ZIP 202611 (`8453222`: CPV global `64200000` y `72315200` solo en un lote; su título no casa con ninguna palabra clave, así que solo el lote la hace temática). Queda como `xfail(strict, ImportError)` hasta que existan `src.parser.leer_atom` y `src.filtro.es_tematica`. En cuanto existan, el test fallará si no cumple D12 o si nadie le quita la marca `xfail`.
- **Contrato afectado:** Ninguno. El test fija la interfaz que tendrán `leer_atom(ruta, fuente) -> list[Licitacion]` y `es_tematica(licitacion) -> bool`.
- **Riesgos / pendiente:** al recibir la lista de control de AG-002 (F7-T1), CC comprobará si el buscador oficial usa la primera fecha `DOC_CN` (D11) o cualquiera, y si es la otra propondrá el cambio.
- **Encargos a AG abiertos:** ninguno.
- **Necesito del humano:** nada por ahora.

## [F1-T1, F1-T2, F1-T3] Exploración de XML reales y fichas web (AG-001)
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado (encargo AG-001 `ACEPTADO`)
- **Rama / commit:** `cc/F0-arranque` · `ddd2062`
- **Archivos cambiados:** `exploracion/mapeo_campos.md`, `exploracion/fichas_web.md`, `exploracion/muestras/` (3 `.atom` + `LEEME.md`), `exploracion/scripts/*.py`, `docs/PROPUESTAS.md` (P1–P4 con respuesta de CC), `docs/encargos/AG-001-*.md`
- **Cómo probarlo:** leer `exploracion/mapeo_campos.md` (tabla de campos, "Rarezas" y "Recuento del 24/11")
- **Resultado esperado:** ruta XML real de los 15 campos de `Licitacion`, con ejemplos que CC ha comprobado en las muestras.
- **Contrato afectado:** Ninguno.
- **Riesgos / pendiente:**
  - Recuento del 24/11 (ZIP 202611): plataforma 476 licitaciones únicas con algún `DOC_CN` del 24/11 (30 con CPV 72/48); agregadas 339 (29). Si se cuenta solo cuando el 24/11 es la **primera** fecha `DOC_CN`: 414 (21) y 162 (14).
  - El WAF de PLACSP devuelve HTTP 200 con "Request Rejected" si no se envía un `User-Agent` de navegador. `HEAD` no funciona.
  - Andalucía, Galicia, Navarra y La Rioja no publican las URL del PCAP y el PPT en el XML: sus pliegos se descargarán a mano (F4-T2).
  - En agregadas, `TotalAmount` (importe con IVA) no viene nunca.
  - Errata menor en `exploracion/muestras/LEEME.md`: el nombre del ZIP de plataforma es `…_202611.zip`.
- **Encargos a AG abiertos:** ninguno.
- **Necesito del humano:** nada (P1 y P3 resueltos en D11 y D12).

## [F0-T1, F0-T2, F0-T3, F0-T4] Arranque del repositorio, CLI, tests de contratos y delegación
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado
- **Rama / commit:** `cc/F0-arranque` (sin push; `origin` = `https://github.com/dpopcode/licitaciones.git`)
- **Archivos cambiados:**
  - F0-T1: `git init`, `.venv` (Python 3.14.4, dependencias de `requirements.txt`), `pyproject.toml` nuevo (ruff `line-length = 110`, `testpaths`), `scripts/delegar.py` (`check=False` y formato de ruff).
  - F0-T2: `src/pipeline.py`, `tests/test_pipeline.py`.
  - F0-T3: `tests/test_modelos.py`.
  - F0-T4: `docs/encargos/AG-000-prueba.md` (`ACEPTADO`), `exploracion/prueba.md`.
- **Cómo probarlo:**
  ```
  .venv\Scripts\python -m pytest -q
  .venv\Scripts\ruff check . ; .venv\Scripts\ruff format --check .
  .venv\Scripts\python -m src.pipeline --fecha 2026-11-24
  .venv\Scripts\python -m src.pipeline --paso filtrar
  ```
- **Resultado esperado:** 38 tests en verde, ruff limpio y el pipeline mostrando los 6 pasos con "sin implementar (F*-T*)". Una fecha o un paso no válidos terminan con código 2.
- **Contrato afectado:** Ninguno (`src/modelos.py` no se ha tocado; solo se ha probado).
- **Riesgos / pendiente:**
  - `agy` 1.5.20 está autenticado y el ciclo `delegar.py --auto` funciona de principio a fin (AG-000 y AG-001 aceptados a la primera).
  - Con `core.autocrlf=true`, los `.atom` de muestra se guardarán con CRLF al hacer checkout. No afecta al parseo, pero ya no serán idénticos byte a byte. Se puede evitar con un `.gitattributes` (`*.atom -text`).
- **Encargos a AG abiertos:** ninguno.
- **Necesito del humano:** P1 y P3 resueltos (D11 y D12). `main` se crea con el primer commit (`da39cd6`) y la fase F0 llega como PR de `cc/F0-arranque`; el merge lo hace el humano. Pendiente: visto bueno al `pyproject.toml` y, si quieres, un `.gitattributes` para los `.atom`.
