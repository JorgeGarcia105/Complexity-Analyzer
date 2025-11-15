"""Module responsible for converting natural language descriptions into pseudocode."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

InputMode = Literal["auto", "natural", "pseudocodigo"]


@dataclass
class ParserConfig:
    """Configuration flags for the natural language parser."""

    temperature: float = 0.2
    max_tokens: int = 512


class NaturalLanguageParser:
    """Simple placeholder parser that emits structured pseudocode templates."""

    def __init__(self, config: ParserConfig | None = None) -> None:
        self.config = config or ParserConfig()

    def to_pseudocode(self, texto: str, *, mode: InputMode = "auto") -> str:
        """Convert natural language or pseudocode into normalized pseudocode text."""
        if mode == "pseudocodigo":
            return self._normalizar_pseudocodigo(texto)
        if mode == "natural":
            return self._simular_conversion(texto)
        if self._parece_pseudocodigo(texto):
            return self._normalizar_pseudocodigo(texto)
        return self._simular_conversion(texto)

    def _parece_pseudocodigo(self, texto: str) -> bool:
        tokens = {"ALGORITMO", "INICIO", "FIN", "MIENTRAS", "PARA", "SI"}
        mayusculas = sum(1 for palabra in texto.split() if palabra.upper() in tokens)
        return mayusculas >= 3

    def _normalizar_pseudocodigo(self, texto: str) -> str:
        lineas_limpias = [line.strip() for line in texto.strip().splitlines() if line.strip()]
        return "\n".join(lineas_limpias)

    def _simular_conversion(self, texto: str) -> str:
        pasos = [fr"// Paso: {parte.strip()}" for parte in texto.split('.') if parte.strip()]
        cuerpo = "\n".join(pasos or ["// Descripcion vacia"])
        return (
            "ALGORITMO descripcion_generica\n"
            "INICIO\n"
            f"{cuerpo}\n"
            "RETORNAR resultado\n"
            "FIN"
        )
