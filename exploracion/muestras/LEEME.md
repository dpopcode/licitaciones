# Muestras reales de feeds ATOM de PLACSP (`202611`)

Tres archivos `.atom` copiados sin modificar desde los ZIP mensuales de noviembre de 2026 (`MES = 202611`), descargados en `%TEMP%\licitaciones_ag001\`:
- `plataforma`: `licitacionesPerfilesContratanteCompleto3_20261126.zip` (`191.929.970` bytes, 122 archivos `.atom`)
- `agregadas`: `PlataformasAgregadasSinMenores_202611.zip` (`14.049.396` bytes, 52 archivos `.atom`)

| Archivo en `exploracion/muestras/` | Fuente | Nombre original en el ZIP | Tamaño (bytes / MB) | `<entry>` | `<at:deleted-entry>` | Motivo de selección |
|---|---|---|---|---:|---:|---|
| `plataforma_licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom` | `plataforma` (sindicación 643) | `licitacionesPerfilesContratanteCompleto3_20261126_205008_13.atom` | 13.791.407 (13,15 MB) | 499 | 1 | Archivo más pequeño de `plataforma` que contiene entradas `DOC_CN` con `IssueDate` `2026-11-24` (87 entradas). Incluye también lotes con CPV e importe propios (71 entradas), `AdditionalDocumentReference` (264) y 1 entrada borrada (`ANULADA`). |
| `agregadas_PlataformasAgregadasSinMenores_20261201_030043_1.atom` | `agregadas` (sindicación 1044) | `PlataformasAgregadasSinMenores_20261201_030043_1.atom` | 3.867.726 (3,69 MB) | 343 | 157 | Archivo más pequeño de `agregadas` que contiene entradas `DOC_CN` con `IssueDate` `2026-11-24` (2 entradas: `20701550` y `20761854`). Refleja también 100 % de entradas sin `TotalAmount`, múltiples `DOC_CN` por licitación, lotes sin importe ni CPV propio (96) y 4 `id_entry` repetidos. |
| `agregadas_PlataformasAgregadasSinMenores_20261110_030036_1.atom` | `agregadas` (sindicación 1044) | `PlataformasAgregadasSinMenores_20261110_030036_1.atom` | 3.473.535 (3,31 MB) | 361 | 139 | Archivo más pequeño de entre todos los `.atom` de ambas fuentes con rarezas. Cubre simultáneamente las tres rarezas buscadas: 103 licitaciones con lotes, 139 entradas borradas (`at:deleted-entry`, `type="CERRADA"`) y 4 licitaciones repetidas en dos versiones en el mismo archivo (`20840578`, `20081627`, `19727769`, `19554579`). |
