"""Basic smoke tests for the complexity analyzer pipeline."""

from __future__ import annotations

import unittest

from src.complexity import ComplexityAnalyzer
from src.parser import NaturalLanguageParser
from src.validator import AlgorithmValidator


class AnalyzerPipelineTests(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.parser = NaturalLanguageParser()
        self.analyzer = ComplexityAnalyzer()
        self.validator = AlgorithmValidator()

    def _run_pipeline(self, descripcion: str) -> dict[str, object]:
        pseudo = self.parser.to_pseudocode(descripcion, mode="auto")
        return {
            "pseudocodigo": pseudo,
            "complejidad": self.analyzer.analyze(pseudo),
            "patron": self.validator.match_template(pseudo),
        }

    def test_iterative_search(self) -> None:
        descripcion = "Recorrer la lista elemento por elemento hasta encontrar el objetivo."
        resultado = self._run_pipeline(descripcion)
        self.assertIn("O", resultado["complejidad"])

    def test_binary_search_pattern(self) -> None:
        pseudo = (
            "ALGORITMO buscar\nINICIO\nMIENTRAS inicio <= fin HACER\n"
            "medio <- (inicio + fin) / 2\nSI arreglo[medio] = objetivo ENTONCES RETORNAR medio\nFIN"
        )
        resultado = self._run_pipeline(pseudo)
        self.assertEqual(resultado["patron"], "Búsqueda Binaria")

    def test_merge_sort_recognition(self) -> None:
        pseudo = (
            "ALGORITMO merge_sort\nINICIO\nSI n <= 1 ENTONCES RETORNAR arreglo\n"
            "DIVIDIR arreglo\nLLAMAR merge_sort\nCOMBINAR sublistas\nFIN"
        )
        resultado = self._run_pipeline(pseudo)
        self.assertEqual(resultado["patron"], "Merge Sort")

    def test_plain_text_conversion(self) -> None:
        descripcion = "Divide la lista en mitades, ordena recursivamente y combina."
        resultado = self._run_pipeline(descripcion)
        self.assertIn("pseudocodigo", resultado)

    def test_recursion_detects_quasilinear(self) -> None:
        descripcion = "Llamar recursivamente con la mitad de los datos y combinar resultados."
        resultado = self._run_pipeline(descripcion)
        self.assertEqual(resultado["complejidad"]["O"], "O(n log n)")

    def test_loop_detects_linear(self) -> None:
        pseudo = "ALGORITMO contar\nINICIO\nPARA i DESDE 1 HASTA n HACER\nRETORNAR suma\nFIN"
        resultado = self._run_pipeline(pseudo)
        self.assertEqual(resultado["complejidad"]["O"], "O(n)")

    def test_conditional_detection(self) -> None:
        pseudo = "ALGORITMO condicional\nINICIO\nSI x > 0 ENTONCES RETORNAR x\nFIN"
        resultado = self._run_pipeline(pseudo)
        # Un algoritmo con solo un condicional simple tiene complejidad O(1)
        self.assertEqual(resultado["complejidad"]["O"], "O(1)")

    def test_empty_description(self) -> None:
        resultado = self._run_pipeline("")
        self.assertTrue(resultado["pseudocodigo"].startswith("ALGORITMO"))

    def test_unknown_template_returns_none(self) -> None:
        pseudo = "ALGORITMO misterioso\nINICIO\nRETORNAR 42\nFIN"
        resultado = self._run_pipeline(pseudo)
        self.assertIsNone(resultado["patron"])

    def test_pseudocode_passthrough(self) -> None:
        pseudo = "ALGORITMO eco\nINICIO\nRETORNAR entrada\nFIN"
        resultado = self._run_pipeline(pseudo)
        self.assertIn("RETORNAR entrada", resultado["pseudocodigo"])


if __name__ == "__main__":
    unittest.main()
