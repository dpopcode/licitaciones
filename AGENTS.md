# AGENTS.md — Reglas comunes (Claude Code + Antigravity)

> Lee este archivo ENTERO antes de cualquier tarea. Si algo choca con una petición puntual, gana este archivo
> salvo que el humano diga explícitamente lo contrario.

## Objetivo del proyecto
Obtener TODAS las licitaciones publicadas el **24/11/2026** en España relacionadas con **desarrollo web, software
e inteligencia artificial**, con **presupuesto base sin IVA < 70.000 €**, y para cada una: datos básicos
(expediente, órgano, título, enlace) + 4 bloques sacados de los pliegos (PCAP/PPT):
1. Qué piden · 2. Cuánto pagan · 3. Baremo (incl. fórmula del precio y baja temeraria) · 4. Cierre.
La entrega final es una **web estática de muestra** publicada (carpeta `web/`).

## Fuentes de verdad (en este orden)
1. `AGENTS.md` (este archivo) — reglas.
2. `src/modelos.py` — contratos de datos ejecutables (pydantic). Manda sobre cualquier doc.
3. `docs/DECISIONES.md` — decisiones tomadas. Nada se aplica sin estar aquí.
4. `docs/ARQUITECTURA.md` — módulos y flujo.
5. `docs/TAREAS.md` — qué hay que hacer, quién y en qué estado.
Lo acordado en un chat NO existe hasta que está en uno de estos archivos.

## Roles (D9, D10)
- **Claude Code (CC) = líder y orquestador.** Es el ÚNICO que planifica, descompone y asigna tareas.
  Hace él mismo: arquitectura, contratos, pipeline (`src/`), tests, refactorizaciones, cambios multiarchivo,
  extracción de pliegos y generación de la web.
  **Delega** en AG, mediante encargos, lo que no le corresponde: exploración (portal PLACSP, XML reales),
  lista de control a ciegas, descarga manual de pliegos, prototipo de plantilla web y auditoría final.
  Lanza a AG él mismo, **espera** a que termine, revisa la entrega y la **acepta o la devuelve**.
- **Antigravity (AG) = ejecutor.** Se ejecuta en modo headless (`agy -p`) lanzado por CC.
  Solo trabaja sobre el encargo que se le pasa. No inicia tareas, no replanifica y no decide: si ve algo, lo propone.
- **Humano = árbitro.** Valida contratos, criterios y dependencias, y hace todos los merges a `main`.
  Solo interviene en la delegación si un encargo es de modo `manual` o queda `BLOQUEADO`.

## Ciclo de delegación automático (D10)
1. **CC crea el encargo** `docs/encargos/AG-NNN-<slug>.md` desde `_PLANTILLA.md` (estado `PENDIENTE`)
   y lo registra en `docs/TAREAS.md` con dueño AG.
2. **CC deja el árbol limpio**: hace commit de su trabajo antes de delegar.
3. **CC lanza a AG** en segundo plano y espera a que termine:
   `python scripts/delegar.py docs/encargos/AG-NNN-<slug>.md`
   (con `--auto` si el humano ha autorizado que AG ejecute comandos sin pedir permiso).
4. **El script** ejecuta `agy -p` con el encargo, guarda la salida en `docs/encargos/logs/AG-NNN.json` y comprueba:
   - el estado final de `agy` (`SUCCESS`, `ERROR`, `WAITING`…);
   - que el encargo ha pasado a `ENTREGADO` o `BLOQUEADO`;
   - que AG **no ha tocado archivos fuera de sus rutas permitidas**.
5. **CC revisa** la entrega (`git diff`) contra los criterios de aceptación:
   - cumple → estado `ACEPTADO`, commit `[AG] AG-NNN: <título>` y sigue el plan;
   - no cumple → estado `DEVUELTO` con la lista concreta de lo que falta y vuelve al paso 3
     (máximo 2 devoluciones; a la tercera, `BLOQUEADO` y se avisa al humano).
   - archivos fuera de alcance → se descartan esos cambios (`git restore`) y se devuelve el encargo.
6. AG **nunca** hace commits, crea encargos ni marca uno como `ACEPTADO`.

**Encargos en modo `manual`:** si una tarea necesita algo que `agy` no puede hacer en headless (por ejemplo,
el navegador visual de Antigravity), CC lo marca como `Modo: manual` y pide al humano que lo lance desde
Antigravity escritorio con: "Ejecuta el encargo docs/encargos/AG-NNN-<slug>.md". El resto del ciclo es igual.

Estados de un encargo: `PENDIENTE` → `EN CURSO` → `ENTREGADO` → `ACEPTADO` | `DEVUELTO` (→ `EN CURSO`) | `BLOQUEADO`.

## Propiedad de archivos (un solo dueño por archivo)
| Ruta | CC | AG |
|---|---|---|
| `src/`, `tests/`, `config.py`, `requirements.txt` | escribe | solo lee |
| `docs/ARQUITECTURA.md`, `docs/DECISIONES.md`, `docs/TAREAS.md` | escribe | solo lee |
| `docs/encargos/AG-*.md` | crea, revisa, cambia a ACEPTADO/DEVUELTO | solo estado `EN CURSO`/`ENTREGADO`/`BLOQUEADO` y sección "Entrega" |
| `docs/HANDOFF.md`, `scripts/`, `docs/encargos/logs/` | escribe | no toca |
| `docs/PROPUESTAS.md` | lee y responde | escribe |
| `exploracion/`, `verificacion/`, `plantillas/`, `data/pliegos_manual/` | solo lee | escribe |
| `data/` (resto), `web/` | lo genera el pipeline | NO toca |

## Requieren validación humana ANTES de aplicarse
1. Cambios en `src/modelos.py`. 2. Criterios de filtro (fecha, importe, CPV, palabras clave).
3. Dependencias nuevas. 4. Estructura de carpetas o formato de entrega. 5. Cualquier borrado.

## Prohibido
- AG: trabajar sin encargo, ejecutar más de un encargo a la vez o salirse del alcance del encargo.
- Editar archivos de los que no eres dueño. Si ves un fallo ajeno → `docs/PROPUESTAS.md` con ejemplo reproducible.
- AG: mirar `data/` o `web/` mientras construye la lista de control (debe ser a ciegas).
- CC: trabajar en el repositorio mientras AG está ejecutando un encargo (CC espera).
- Hacer merge a `main` (solo el humano).
- Inventar datos. Si un dato no está en el pliego → `"No consta"`.
- Valores fijos en el código: fecha, importe, CPV y palabras clave viven en `config.py`.

## Git
- Una rama por fase, creada por CC: `cc/<fase>-<slug>`. Ej.: `cc/F2-parser`. AG trabaja en la rama activa.
- Solo CC hace commits: `[CC] F2-T1: parser ATOM` para su trabajo y `[AG] AG-001: mapeo de campos` al aceptar un encargo.

## Convenciones
- Python 3.11+, código y nombres en español, `snake_case`. Formato `ruff format`, tests `pytest`.
- Fechas ISO (`2026-11-24`), importes `float` en EUR, texto UTF-8.
- Punto de entrada único: `python -m src.pipeline --fecha 2026-11-24 [--paso <nombre>]`.

### Comentarios en el código (D8)
- **Por defecto, no se comenta.** El código debe entenderse por sí solo: nombres claros de variables,
  funciones pequeñas y tipos.
- **Solo se comenta cuando es imprescindible para entender el código**, es decir, cuando explica un
  *porqué* que el código no puede expresar. Por ejemplo:
  - una regla de negocio o del formato que no es evidente (ej. `# DOC_CN = anuncio de licitación; las demás fechas son modificaciones`);
  - un parche para una rareza real de los datos (ej. `# en agregadas, EndTime a veces falta`);
  - una decisión registrada (`# D2`) solo si sin ella el código parecería un error.
- **Prohibido:** comentarios que repiten lo que hace la línea (`# descargar el archivo`), separadores
  decorativos, docstrings genéricos ("Esta función hace X"), comentarios de historial ("cambiado por…"),
  código comentado y TODOs sin ID de tarea.
- Si un comentario parece necesario, primero intenta renombrar o dividir el código para no necesitarlo.
- En revisión, un comentario innecesario cuenta como defecto y se elimina.

## Ciclo de las tareas propias de CC
1. Marca la tarea 🔄 en `docs/TAREAS.md`.
2. Trabaja en tu rama.
3. Al terminar: tests en verde + entrada en `docs/HANDOFF.md` (formato de abajo) dirigida al humano.
4. Marca la tarea 👀. El humano hace merge; CC la marca ✅.
5. Si una tarea necesita algo de AG, CC crea el encargo y sigue con otra tarea mientras tanto.
6. Bloqueado > 15 min (CC) o encargo imposible (AG) → estado ⛔ / `BLOQUEADO` con lo probado.

### Formato de handoff (CC → humano)
```markdown
## [F2-T1] Título
- **De → A:** CC → Humano
- **Estado:** ✅ Terminado / ⚠️ Parcial / ⛔ Bloqueado
- **Rama / commit:**
- **Archivos cambiados:**
- **Cómo probarlo:** (comando exacto)
- **Resultado esperado:**
- **Contrato afectado:** Ninguno / <modelo> (requiere validación)
- **Riesgos / pendiente:**
- **Encargos a AG abiertos:** AG-NNN (estado)
- **Necesito del humano:** (validación / merge / reenviar encargo)
```

## Definición de terminado
**Tarea:** cumple el contrato · tests en verde (si es código) · reproducible con un comando ·
TAREAS y HANDOFF actualizados · revisada por el humano.
**Encargo de AG:** cumple todos sus criterios de aceptación · CC lo ha marcado `ACEPTADO`.

**Reto completo:**
- [ ] Todas las licitaciones del 24/11 que cumplen criterios (fuentes: plataforma + agregadas).
- [ ] Diferencias con la lista de control de AG explicadas una a una en `verificacion/auditoria.md`.
- [ ] Cada licitación con datos básicos + 4 bloques (o "No consta" con motivo).
- [ ] Importe, cierre y fórmula del precio verificados contra el pliego, con nº de página (`verificado: true`).
- [ ] Nota de método publicada en la web (fuentes, criterios, interpretación del importe).
- [ ] Web publicada y accesible por URL.
- [ ] Ensayo general completo con otra fecha < 30 min.
