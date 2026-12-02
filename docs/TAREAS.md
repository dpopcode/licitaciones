# Tablero de tareas

Las tareas con dueño **AG** las delega CC mediante un encargo en `docs/encargos/` y `scripts/delegar.py` (D9, D10). Solo CC edita este tablero.

Estados: ⬜ pendiente · 🔄 en curso · 👀 en revisión · ✅ hecha · ⛔ bloqueada

| ID | Tarea | Dueño | Estado | Depende de |
|---|---|---|---|---|
| F0-T1 | Esqueleto del repo, entorno virtual, requirements, `.gitignore`, git init | CC | ✅ | — |
| F0-T2 | `src/pipeline.py` CLI con pasos vacíos que se ejecutan sin error | CC | ✅ | F0-T1 |
| F0-T3 | Tests de `src/modelos.py` (casos válidos e inválidos) | CC | ✅ | F0-T1 |
| F0-T4 | Comprobar `agy` (instalado y autenticado) y probar `scripts/delegar.py` con un encargo de prueba AG-000 | CC | ✅ | F0-T1 |
| F1-T1 | Descargar 1 ZIP de cada fuente, guardar 3 `.atom` de muestra en `exploracion/muestras/` (AG-001) | AG | ✅ | — |
| F1-T2 | `exploracion/mapeo_campos.md`: ruta XML real de cada campo de `Licitacion` + rarezas (AG-001) | AG | ✅ | F1-T1 |
| F1-T3 | Cómo es la ficha web y dónde están los pliegos (plataforma vs agregadas) (AG-001) | AG | ✅ | — |
| F2-T1 | `src/descarga.py` | CC | 👀 | F0 |
| F2-T2 | `src/parser.py` + tests con las muestras de AG (CPV de lotes, D12) | CC | 👀 | F1-T2 |
| F3-T1 | `src/filtro.py` + export xlsx con columnas `excluir`/`motivo_exclusion` + `republicaciones.csv` (D11, D12) | CC | ⬜ | F2 |
| F3-T2 | Revisión humana de candidatas | Humano | ⬜ | F3-T1 |
| F4-T1 | `src/pliegos.py` + `_fallos.csv` | CC | ⬜ | F3 |
| F4-T2 | Descarga manual de pliegos fallidos | AG | ⬜ | F4-T1 |
| F5-T1 | Extracción manual (docs/PROMPT_EXTRACCION.md) | CC | ⬜ | F4 |
| F5-T2 | `src/validar.py` | CC | ⬜ | F0-T3 |
| F6-T1 | Prototipo `plantillas/informe.html.j2` (tabla resumen + fichas + nota de método) | AG | ⬜ | — |
| F6-T2 | `src/web.py` integrando la plantilla | CC | ⬜ | F6-T1, F5 |
| F7-T1 | `verificacion/lista_control.csv` A CIEGAS desde el buscador PLACSP (24/11, criterios D2/D6) — encargo AG-002; CC contrasta D11 con el buscador | AG | ⬜ | — |
| F7-T2 | `verificacion/auditoria.md`: diferencias lista de control vs web + 5 fichas comprobadas | AG | ⬜ | F6-T2, F7-T1 |
| F7-T3 | Correcciones derivadas de la auditoría | CC | ⬜ | F7-T2 |
| F8-T1 | Ensayo general con otra fecha, cronometrado | Humano | ⬜ | F7 |
| F9-T1 | Workflow de GitHub Pages que publica `web/` | CC | ⬜ | F6-T2 |
