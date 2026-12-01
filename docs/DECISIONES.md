# Registro de decisiones

| ID | Fecha | Decisión | Motivo | Validada por |
|---|---|---|---|---|
| D1 | 2026-12-02 | Reparto: CC líder (arquitectura, código, tests); AG complementario (exploración, lista de control, plantilla, auditoría). | Verificación independiente: quien construye no se audita a sí mismo. | Humano |
| D2 | 2026-12-02 | "Importe inferior a 70.000 €" = **presupuesto base de licitación sin IVA** (`TaxExclusiveAmount`) < 70.000. | Es el importe que fija el pliego y el habitual en el sector. Se indica en la nota de método. | Humano |
| D3 | 2026-12-02 | Extracción de pliegos **manual con Claude Code** leyendo los PDF (sin API). El pipeline solo **valida** los JSON contra `Extraccion`. | Sin coste de API ni clave; revisión humana más cercana. | Humano |
| D4 | 2026-12-02 | Entrega = **web estática de muestra** en `web/` (HTML + `datos.json`), generada por `src/web.py` con plantilla Jinja2 de `plantillas/`. Publicación con **GitHub Pages**. | Enlace compartible; el repo también muestra el código en la entrevista. | Humano |
| D5 | 2026-12-02 | Fuentes: PLACSP sindicación 643 (perfiles en plataforma) + 1044 (agregadas sin menores, incluye autonómicas), ZIP mensual `AAAAMM`. Fecha = `IssueDate` del anuncio `DOC_CN`, no `updated`. | Cobertura de autonómicas y evitar falsos positivos por modificaciones. | Humano |
| D6 | 2026-12-02 | Temática = CPV que empiece por 72 o 48 **O** palabras clave en el título; revisión manual de la lista resultante. | Los CPV solos se dejan cosas y meten ruido. | Humano |
| D7 | 2026-12-02 | Dependencias aprobadas: requests, pandas, openpyxl, pydantic, jinja2, pytest, ruff. | Mínimo necesario. | Humano |
| D8 | 2026-12-02 | Comentarios en el código solo cuando sean imprescindibles para entenderlo (reglas en `AGENTS.md` → Convenciones). | Código limpio y legible; evitar el ruido típico del código generado por IA. | Humano |
| D9 | 2026-12-02 | CC es el **orquestador**: único que planifica y asigna. Delega en AG mediante encargos en `docs/encargos/` y acepta o devuelve sus entregas. AG solo ejecuta encargos. El humano hace de puente entre ambos. Sustituye el "arranque en paralelo" de D1. | Un único punto de decisión evita conflictos y trabajo duplicado. | Humano |
| D10 | 2026-12-02 | Delegación **automática**: CC lanza a AG con Antigravity CLI en modo headless (`agy -p`) mediante `scripts/delegar.py`, espera a que termine y revisa. AG trabaja en la rama activa sin hacer commits; solo CC hace commits. El script rechaza entregas que tocan archivos fuera del alcance de AG. Sustituye el puente humano de D9; el modo `manual` queda solo para lo que `agy` no pueda hacer en headless. | El humano no tiene que hacer de mensajero; CC controla el ciclo de principio a fin. | Humano |
