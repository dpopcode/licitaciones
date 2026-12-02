import argparse
import sys
from collections.abc import Callable
from datetime import date

import config

Paso = Callable[[date], None]


def pendiente(tarea: str) -> Paso:
    def ejecutar(fecha: date) -> None:
        print(f"  sin implementar ({tarea})")

    return ejecutar


PASOS: dict[str, Paso] = {
    "descargar": pendiente("F2-T1"),
    "parsear": pendiente("F2-T2"),
    "filtrar": pendiente("F3-T1"),
    "pliegos": pendiente("F4-T1"),
    "validar": pendiente("F5-T2"),
    "web": pendiente("F6-T2"),
}


def fecha_iso(texto: str) -> date:
    try:
        return date.fromisoformat(texto)
    except ValueError:
        raise argparse.ArgumentTypeError(f"fecha no válida: {texto!r} (formato AAAA-MM-DD)") from None


def leer_argumentos(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="python -m src.pipeline", description="Pipeline de licitaciones PLACSP."
    )
    parser.add_argument("--fecha", type=fecha_iso, default=fecha_iso(config.FECHA))
    parser.add_argument("--paso", choices=[*PASOS, "todo"], default="todo")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = leer_argumentos(argv)
    nombres = list(PASOS) if args.paso == "todo" else [args.paso]
    for nombre in nombres:
        print(f"[{nombre}] {args.fecha.isoformat()}")
        PASOS[nombre](args.fecha)
    return 0


if __name__ == "__main__":
    sys.exit(main())
