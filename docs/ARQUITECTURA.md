# Arquitectura

## Flujo de datos
```
config.py (fecha, mes, importe, CPV, palabras)
      │
      ▼
[1] src/descarga.py   → data/raw/{plataforma,agregadas}/*.atom        (ZIP mensual PLACSP 643 + 1044)
[2] src/parser.py     → data/licitaciones.csv        (1 fila por licitación, última versión; contrato Licitacion)
                        ├─ data/borradas.csv: entradas borradas del feed (at:deleted-entry)
                        └─ data/descartadas.csv: entradas que no cumplen el contrato, con motivo
[3] src/filtro.py     → data/candidatas.csv + data/candidatas.xlsx     (primera fecha DOC_CN, importe sin IVA, CPV/palabras)
                        ├─ data/republicaciones.csv: DOC_CN posterior o de otro medio con la fecha del día (D11), con `motivo`
                        └─ revisión humana: columna `excluir` (true/false) + `motivo_exclusion`
[4] src/pliegos.py    → data/pliegos/<expediente>/{pcap,ppt}.pdf
                        └─ fallos → data/pliegos/_fallos.csv  → AG descarga a mano en data/pliegos_manual/<expediente>/
[5] EXTRACCIÓN MANUAL (CC lee PDFs, ver docs/PROMPT_EXTRACCION.md)
                      → data/pliegos/<expediente>/extraccion.json      (contrato Extraccion)
    src/validar.py    → comprueba todos los JSON contra Extraccion; informe de errores
[6] src/web.py        → web/index.html + web/datos.json                (plantilla plantillas/informe.html.j2)
[7] Publicación       → GitHub Pages (workflow que publica la carpeta web/)
```

## Módulos
| Módulo | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| `config.py` | Parámetros del día | — | constantes |
| `src/modelos.py` | Contratos de datos | — | `Licitacion`, `Extraccion` |
| `src/descarga.py` | Bajar y descomprimir ZIP | `MES` | `data/raw/` |
| `src/parser.py` | ATOM → filas; deduplicar por `id_entry` (última `actualizado`) | `data/raw/` | `data/licitaciones.csv`, `borradas.csv`, `descartadas.csv` |
| `src/filtro.py` | Aplicar criterios D2, D5, D6, D11, D12 | `licitaciones.csv` | `candidatas.csv/.xlsx`, `republicaciones.csv` |
| `src/pliegos.py` | Descargar PCAP/PPT, comprobar `%PDF` | `candidatas` | `data/pliegos/` |
| `src/validar.py` | Validar `extraccion.json` | `data/pliegos/` | errores por consola |
| `src/web.py` | Renderizar web estática | candidatas + extracciones | `web/` |
| `src/pipeline.py` | CLI: `--fecha`, `--paso {descargar,parsear,filtrar,pliegos,validar,web,todo}` | — | — |

## Principios
- Cada paso lee de disco y escribe a disco: se puede re-ejecutar cualquier paso suelto.
- Ningún paso borra la salida de otro paso salvo que se re-ejecute él mismo.
- La extracción (paso 5) nunca sobrescribe un `extraccion.json` con `verificado: true`.
- La lista de control de AG (`verificacion/lista_control.csv`) se construye desde la web de la PLACSP,
  sin mirar `data/` ni `web/`.
