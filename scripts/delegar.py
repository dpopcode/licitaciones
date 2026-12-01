import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LOGS = RAIZ / "docs" / "encargos" / "logs"
RUTAS_PERMITIDAS_AG = (
    "exploracion/",
    "verificacion/",
    "plantillas/",
    "data/pliegos_manual/",
    "docs/PROPUESTAS.md",
    "docs/encargos/logs/",
)
ESTADOS_FINALES_ENCARGO = {"ENTREGADO", "BLOQUEADO"}

PROMPT = """Eres Antigravity (AG), agente ejecutor. Lee AGENTS.md y .agent/rules/coordinacion.md y cúmplelos.
Ejecuta el encargo {encargo}:
1. Cambia su estado a EN CURSO.
2. Haz SOLO lo que pide, dentro de su alcance. No hagas commits.
3. Rellena su sección "Entrega" y cambia el estado a ENTREGADO (o BLOQUEADO explicando qué has probado).
Responde con una sola línea: "{id} entregado" o "{id} bloqueado: <motivo>"."""


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=RAIZ, check=True, capture_output=True, text=True).stdout


def archivos_cambiados() -> list[str]:
    salida = git("status", "--porcelain", "-z", "--untracked-files=all")
    entradas = [e for e in salida.split("\0") if e]
    rutas, saltar = [], False
    for entrada in entradas:
        if saltar:
            saltar = False
            continue
        estado, ruta = entrada[:2], entrada[3:]
        rutas.append(ruta)
        # en renombrados, git -z añade la ruta de origen como entrada siguiente
        saltar = "R" in estado or "C" in estado
    return rutas


def estado_encargo(ruta: Path) -> str:
    coincidencia = re.search(r"\*\*Estado:\*\*\s*([A-ZÁÉÍÓÚ ]+)", ruta.read_text(encoding="utf-8"))
    return coincidencia.group(1).strip() if coincidencia else "DESCONOCIDO"


def conversacion_previa(log: Path) -> str | None:
    if not log.exists():
        return None
    try:
        return json.loads(log.read_text(encoding="utf-8")).get("conversation_id")
    except json.JSONDecodeError:
        return None


def main() -> int:
    parser = argparse.ArgumentParser(description="Lanza un encargo en Antigravity CLI y espera el resultado.")
    parser.add_argument("encargo", type=Path)
    parser.add_argument("--auto", action="store_true", help="AG ejecuta herramientas sin pedir permiso")
    parser.add_argument("--timeout", default="30m")
    parser.add_argument("--modelo")
    args = parser.parse_args()

    encargo = args.encargo.resolve()
    encargo_rel = encargo.relative_to(RAIZ).as_posix()
    id_encargo = re.match(r"AG-\d+", encargo.name).group(0)
    log = LOGS / f"{id_encargo}.json"

    agy = shutil.which("agy")
    if not agy:
        print("ERROR: no se encuentra 'agy' (Antigravity CLI) en el PATH.", file=sys.stderr)
        return 1

    def fuera_de_alcance(rutas: list[str]) -> list[str]:
        return [r for r in rutas if r != encargo_rel and not r.startswith(RUTAS_PERMITIDAS_AG)]

    if pendientes := fuera_de_alcance(archivos_cambiados()):
        print(
            "ERROR: hay cambios sin commit fuera del alcance de AG. Haz commit antes de delegar:",
            file=sys.stderr,
        )
        print("\n".join(pendientes), file=sys.stderr)
        return 1

    comando = [
        agy,
        "-p",
        PROMPT.format(encargo=encargo_rel, id=id_encargo),
        "--output-format",
        "json",
        "--print-timeout",
        args.timeout,
    ]
    if args.auto:
        comando.append("--dangerously-skip-permissions")
    if args.modelo:
        comando += ["--model", args.modelo]
    # en una devolución se reutiliza la conversación para que AG conserve el contexto
    if conversacion := conversacion_previa(log):
        comando += ["--conversation", conversacion]

    print(f"Delegando {id_encargo} en Antigravity... (espera hasta {args.timeout})", flush=True)
    resultado = subprocess.run(
        comando, check=False, cwd=RAIZ, capture_output=True, text=True, encoding="utf-8"
    )

    try:
        salida_agy = json.loads(resultado.stdout)
    except json.JSONDecodeError:
        salida_agy = {"status": "ERROR", "error": resultado.stderr or resultado.stdout}

    LOGS.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps(salida_agy, ensure_ascii=False, indent=2), encoding="utf-8")

    cambiados = [r for r in archivos_cambiados() if r != log.relative_to(RAIZ).as_posix()]
    invadidos = fuera_de_alcance(cambiados)
    estado = estado_encargo(encargo)

    resumen = {
        "encargo": id_encargo,
        "estado_agy": salida_agy.get("status", "DESCONOCIDO"),
        "estado_encargo": estado,
        "archivos_cambiados": cambiados,
        "fuera_de_alcance": invadidos,
        "respuesta": salida_agy.get("response"),
        "error": salida_agy.get("error"),
        "log": log.relative_to(RAIZ).as_posix(),
    }
    print(json.dumps(resumen, ensure_ascii=False, indent=2))

    correcto = resumen["estado_agy"] == "SUCCESS" and estado in ESTADOS_FINALES_ENCARGO and not invadidos
    return 0 if correcto else 2


if __name__ == "__main__":
    sys.exit(main())
