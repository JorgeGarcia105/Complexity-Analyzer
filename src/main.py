"""Entry point for the complexity analyzer CLI."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .parser import NaturalLanguageParser
from .complexity import ComplexityAnalyzer
from .validator import AlgorithmValidator


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Analiza la complejidad de algoritmos descritos en lenguaje natural o pseudocodigo.",
    )
    parser.add_argument(
        "descripcion",
        help="Descripcion en lenguaje natural o ruta a archivo de pseudocodigo.",
    )
    parser.add_argument(
        "--formato",
        choices=["auto", "natural", "pseudocodigo"],
        default="auto",
        help="Tipo de entrada a analizar.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        help="Ruta opcional para guardar el reporte en formato JSON.",
    )
    return parser


def cargar_descripcion(path_or_text: str) -> str:
    maybe_file = Path(path_or_text)
    if maybe_file.is_file():
        return maybe_file.read_text(encoding="utf-8")
    return path_or_text


def main() -> int:
    args = build_parser().parse_args()

    descripcion = cargar_descripcion(args.descripcion)

    parser = NaturalLanguageParser()
    pseudo = parser.to_pseudocode(descripcion, mode=args.formato)

    analyzer = ComplexityAnalyzer()
    complexity_report = analyzer.analyze(pseudo)

    validator = AlgorithmValidator()
    template = validator.match_template(pseudo)

    resultado = {
        "pseudocodigo": pseudo,
        "complejidad": complexity_report,
        "patron_detectado": template,
    }

    if args.salida:
        args.salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False), encoding="utf-8")
    else:
        print(json.dumps(resultado, indent=2, ensure_ascii=False))

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
