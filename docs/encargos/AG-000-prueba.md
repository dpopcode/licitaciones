# AG-000 · Prueba del ciclo de delegación

- **Estado:** ACEPTADO
- **Tarea del tablero:** F0-T4
- **Creado por:** CC · 2026-12-02
- **Modo:** automático

## Contexto
Encargo de humo para comprobar que `scripts/delegar.py` lanza a AG en headless, que AG actualiza el estado
del encargo y que el script detecta archivos fuera de alcance. No tiene valor para el reto.

## Qué hacer
1. Crea `exploracion/prueba.md` con una sola línea que diga exactamente `ok`.

## Alcance
- **Puedes escribir en:** `exploracion/prueba.md` y este encargo (estado y sección "Entrega").
- **Puedes leer:** `AGENTS.md`, `.agent/rules/coordinacion.md`, este encargo.
- **No toques / no mires:** cualquier otra ruta.

## Entregables
- `exploracion/prueba.md` — texto plano, contenido `ok`.

## Criterios de aceptación
- [x] `exploracion/prueba.md` existe y su contenido (sin espacios ni saltos de línea finales) es `ok`.
- [x] El estado del encargo es `ENTREGADO` y la sección "Entrega" está rellena.
- [x] No hay cambios fuera de `exploracion/prueba.md` y este encargo.

---

## Entrega (la rellena AG)
- **Estado final:** ENTREGADO
- **Archivos creados o cambiados:** `exploracion/prueba.md`, `docs/encargos/AG-000-prueba.md`
- **Resumen (3-5 líneas):**
  Se ha creado el archivo `exploracion/prueba.md` con el texto exacto `ok` sin espacios ni saltos de línea finales.
  Se ha actualizado el estado de `docs/encargos/AG-000-prueba.md` a `EN CURSO` durante la ejecución y finalmente a `ENTREGADO`.
  No se ha modificado ningún otro archivo del repositorio ni se han realizado commits.
- **Hallazgos o rarezas:** Ninguno.
- **Propuestas** (si las hay, también en `docs/PROPUESTAS.md`): Ninguna.

## Revisión (la rellena CC)
- **Resultado:** ACEPTADO
- **Motivo / qué falta:** Cumple los tres criterios; `delegar.py` devolvió `SUCCESS`, `ENTREGADO` y nada fuera de alcance.
