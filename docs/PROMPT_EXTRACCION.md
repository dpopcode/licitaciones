# Prompt de extracción (paso 5, manual con Claude Code)

Úsalo así en Claude Code, una licitación cada vez (o en bucle por carpetas):

> Lee `AGENTS.md` y `src/modelos.py`. Para la carpeta `data/pliegos/<EXPEDIENTE>/` (y
> `data/pliegos_manual/<EXPEDIENTE>/` si existe), lee el PCAP y el PPT y escribe
> `data/pliegos/<EXPEDIENTE>/extraccion.json` cumpliendo EXACTAMENTE el modelo `Extraccion`.
> Reglas:
> - Extrae SOLO lo que aparece en los documentos. Si no aparece: "No consta".
> - `que_piden`: objeto y trabajos en 3-4 líneas, con tus palabras.
> - `cuanto_pagan`: importes tal como aparecen (sin IVA y con IVA), duración, prórrogas y forma de pago.
> - `baremo`: una fila por criterio (criterio | puntos | cómo se calcula). Incluye los criterios de juicio de valor.
> - `formula_precio`: copiada literalmente del pliego, incluyendo la definición de cada variable.
> - `baja_temeraria`: el criterio de oferta anormalmente baja tal como lo define el pliego (o la remisión al art. 85 RGLCAP / art. 149 LCSP si solo remite).
> - `cierre`: fecha y hora exactas de fin de presentación y dónde se presenta.
> - `paginas`: documento y página donde está el importe, el cierre y la fórmula (ej. "PCAP p. 3").
> - Deja `verificado: false`. Solo el humano lo pone a `true` tras comprobar.
> - NO sobrescribas un JSON que ya tenga `verificado: true`.
> Después ejecuta `python -m src.pipeline --paso validar` y corrige si hay errores.
