FECHA = "2026-11-24"
MES = FECHA[:7].replace("-", "")

IMPORTE_MAX_SIN_IVA = 70_000

CPV_PREFIJOS = ("72", "48")
PALABRAS_CLAVE = (
    r"\bweb\b|software|aplicaci[oó]n|plataforma|inteligencia artificial|\bIA\b|"
    r"portal|\bapp\b|chatbot|desarrollo|sede electr[oó]nica"
)

FUENTES = {
    "plataforma": "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_643/"
    "licitacionesPerfilesContratanteCompleto3_{mes}.zip",
    "agregadas": "https://contrataciondelsectorpublico.gob.es/sindicacion/sindicacion_1044/"
    "PlataformasAgregadasSinMenores_{mes}.zip",
}
