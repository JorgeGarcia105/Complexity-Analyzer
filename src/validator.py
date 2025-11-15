"""Match generated pseudocode against known algorithmic templates."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional


@dataclass
class Template:
    nombre: str
    patrones: Iterable[str]


class AlgorithmValidator:
    """Validators compare pseudocode against simplified heuristics."""

    def __init__(self) -> None:
        self.templates = self._cargar_templates()

    def _cargar_templates(self) -> Dict[str, Template]:
        return {
            "Busqueda Lineal": Template("Busqueda Lineal", ("PARA", "RETORNAR")),
            "Busqueda Binaria": Template("Busqueda Binaria", ("MIENTRAS", "MEDIO", "ARREGLO")),
            "Merge Sort": Template("Merge Sort", ("DIVIDIR", "COMBINAR", "LLAMAR")),
        }

    def match_template(self, pseudocode: str) -> Optional[str]:
        tokens = pseudocode.upper().split()
        for template in self.templates.values():
            if all(patron in tokens for patron in template.patrones):
                return template.nombre
        return None
