"""Compute asymptotic bounds for pseudocode snippets with detailed analysis."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any
import re


@dataclass
class InstructionCost:
    """Coste de una instrucción individual."""
    linea: int
    instruccion: str
    tipo: str
    costo_operaciones: int
    costo_microsegundos: float
    explicacion: str


@dataclass
class ComplexityResult:
    """Container for asymptotic bound estimates with detailed reasoning."""

    big_o: str
    theta: str
    omega: str
    tight_bound: str
    razonamiento: List[str] = field(default_factory=list)
    relacion_recurrencia: str = ""
    tecnica_aplicada: str = ""
    tabla_costos: List[InstructionCost] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "O": self.big_o,
            "Theta": self.theta,
            "Omega": self.omega,
            "Cota_Fuerte": self.tight_bound,
            "Razonamiento": self.razonamiento,
            "Relacion_Recurrencia": self.relacion_recurrencia,
            "Tecnica_Aplicada": self.tecnica_aplicada,
            "Tabla_Costos": [
                {
                    "linea": c.linea,
                    "instruccion": c.instruccion,
                    "tipo": c.tipo,
                    "operaciones": c.costo_operaciones,
                    "microsegundos": f"{c.costo_microsegundos:.2f}",
                    "explicacion": c.explicacion
                } for c in self.tabla_costos
            ]
        }


class ComplexityAnalyzer:
    """Advanced analyzer with step-by-step reasoning and cost tables."""

    def analyze(self, pseudocode: str) -> Dict[str, Any]:
        lineas = pseudocode.splitlines()
        tabla_costos = self._generar_tabla_costos(lineas)
        estructura = self._analizar_estructura(lineas)
        estimacion = self._estimar_complejidad_avanzada(estructura, tabla_costos)
        return estimacion.to_dict()
    
    def _generar_tabla_costos(self, lineas: List[str]) -> List[InstructionCost]:
        """Genera tabla de costos por cada instrucción."""
        tabla = []
        for idx, linea in enumerate(lineas, 1):
            linea_limpia = linea.strip()
            if not linea_limpia or linea_limpia.startswith('//'):
                continue
            
            firma = linea_limpia.upper()
            if any(kw in firma for kw in ["PARA", "MIENTRAS"]):
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CICLO",
                    costo_operaciones=1,
                    costo_microsegundos=0.5,
                    explicacion="Control de iteración (comparación + incremento)"
                ))
            elif "LLAMAR" in firma:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="RECURSION",
                    costo_operaciones=1,
                    costo_microsegundos=2.0,
                    explicacion="Llamada recursiva (push/pop stack + parámetros)"
                ))
            elif "SI" in firma and "ENTONCES" in firma:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CONDICIONAL",
                    costo_operaciones=1,
                    costo_microsegundos=0.3,
                    explicacion="Evaluación de condición"
                ))
            elif "<-" in linea_limpia or "=" in linea_limpia:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="ASIGNACION",
                    costo_operaciones=1,
                    costo_microsegundos=0.2,
                    explicacion="Asignación de variable"
                ))
            elif "RETORNAR" in firma:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="RETORNO",
                    costo_operaciones=1,
                    costo_microsegundos=0.1,
                    explicacion="Retorno de función"
                ))
            else:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="OPERACION",
                    costo_operaciones=1,
                    costo_microsegundos=0.5,
                    explicacion="Operación aritmética/lógica"
                ))
        return tabla
    
    def _analizar_estructura(self, lineas: List[str]) -> Dict[str, Any]:
        """Analiza la estructura algorítmica del pseudocódigo."""
        estructura = {
            "ciclos_anidados": 0,
            "profundidad_maxima": 0,
            "tiene_recursion": False,
            "llamadas_recursivas": 0,
            "tipo_recursion": None,
            "divide_conquista": False,
            "bucles_simples": 0,
            "condicionales": 0
        }
        
        profundidad_actual = 0
        nivel_maximo = 0
        
        for linea in lineas:
            firma = linea.upper()
            
            # Detectar ciclos
            if any(kw in firma for kw in ["PARA", "MIENTRAS"]):
                profundidad_actual += 1
                estructura["bucles_simples"] += 1
                nivel_maximo = max(nivel_maximo, profundidad_actual)
            elif "FIN" in firma:
                profundidad_actual = max(0, profundidad_actual - 1)
            
            # Detectar recursión
            if "LLAMAR" in firma:
                estructura["tiene_recursion"] = True
                estructura["llamadas_recursivas"] += 1
            
            # Detectar divide y conquista
            if any(kw in firma for kw in ["DIVIDIR", "MITAD", "MEDIO"]):
                estructura["divide_conquista"] = True
            
            # Contar condicionales
            if "SI" in firma and "ENTONCES" in firma:
                estructura["condicionales"] += 1
        
        estructura["profundidad_maxima"] = nivel_maximo
        estructura["ciclos_anidados"] = nivel_maximo
        
        # Determinar tipo de recursión
        if estructura["tiene_recursion"]:
            if estructura["divide_conquista"]:
                estructura["tipo_recursion"] = "Divide y Conquista"
            elif estructura["llamadas_recursivas"] > 1:
                estructura["tipo_recursion"] = "Múltiple"
            else:
                estructura["tipo_recursion"] = "Lineal"
        
        return estructura
    
    def _estimar_complejidad_avanzada(self, estructura: Dict[str, Any], tabla_costos: List[InstructionCost]) -> ComplexityResult:
        """Estimación avanzada con razonamiento detallado."""
        razonamiento = []
        
        # Caso 1: Algoritmos recursivos
        if estructura["tiene_recursion"]:
            if estructura["divide_conquista"]:
                razonamiento.append("1. Se detectó un patrón de Divide y Conquista.")
                razonamiento.append("2. El problema se divide en subproblemas más pequeños.")
                razonamiento.append("3. Relación de recurrencia: T(n) = 2T(n/2) + O(n)")
                razonamiento.append("4. Por el Teorema Maestro: T(n) = O(n log n)")
                return ComplexityResult(
                    big_o="O(n log n)",
                    theta="Θ(n log n)",
                    omega="Ω(n log n)",
                    tight_bound="Θ(n log n) - Cota ajustada",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T(n) = 2T(n/2) + O(n)",
                    tecnica_aplicada="Divide y Conquista - Teorema Maestro",
                    tabla_costos=tabla_costos
                )
            elif estructura["tipo_recursion"] == "Lineal":
                razonamiento.append("1. Se detectó recursión lineal simple.")
                razonamiento.append("2. Cada llamada procesa un elemento y hace una llamada recursiva.")
                razonamiento.append("3. Relación de recurrencia: T(n) = T(n-1) + O(1)")
                razonamiento.append("4. Resolviendo: T(n) = O(n)")
                return ComplexityResult(
                    big_o="O(n)",
                    theta="Θ(n)",
                    omega="Ω(1)",
                    tight_bound="Θ(n) en caso promedio",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T(n) = T(n-1) + O(1)",
                    tecnica_aplicada="Recursión Lineal - Sustitución",
                    tabla_costos=tabla_costos
                )
            else:
                razonamiento.append("1. Se detectó recursión múltiple.")
                razonamiento.append("2. Cada llamada genera múltiples llamadas recursivas.")
                razonamiento.append("3. Relación de recurrencia: T(n) = kT(n-1) + O(1)")
                razonamiento.append("4. Complejidad exponencial: T(n) = O(k^n)")
                return ComplexityResult(
                    big_o="O(2^n)",
                    theta="Θ(2^n)",
                    omega="Ω(2^n)",
                    tight_bound="Θ(2^n) - Exponencial",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T(n) = 2T(n-1) + O(1)",
                    tecnica_aplicada="Árbol de Recursión - Análisis Exponencial",
                    tabla_costos=tabla_costos
                )
        
        # Caso 2: Ciclos anidados
        if estructura["ciclos_anidados"] >= 2:
            razonamiento.append(f"1. Se detectaron {estructura['ciclos_anidados']} niveles de ciclos anidados.")
            razonamiento.append("2. Cada ciclo itera sobre n elementos.")
            razonamiento.append(f"3. Complejidad total: O(n^{estructura['ciclos_anidados']})")
            razonamiento.append("4. Caso peor: todos los ciclos se ejecutan completamente.")
            return ComplexityResult(
                big_o=f"O(n^{estructura['ciclos_anidados']})",
                theta=f"Θ(n^{estructura['ciclos_anidados']})",
                omega="Ω(1)",
                tight_bound=f"Θ(n^{estructura['ciclos_anidados']}) en caso promedio",
                razonamiento=razonamiento,
                relacion_recurrencia="",
                tecnica_aplicada="Análisis de Ciclos Anidados",
                tabla_costos=tabla_costos
            )
        
        # Caso 3: Un solo ciclo
        if estructura["bucles_simples"] >= 1:
            razonamiento.append("1. Se detectó un ciclo simple que itera sobre n elementos.")
            razonamiento.append("2. Cada iteración realiza operaciones de tiempo constante.")
            razonamiento.append("3. Complejidad total: O(n)")
            razonamiento.append("4. Mejor caso: Ω(1) si termina anticipadamente.")
            return ComplexityResult(
                big_o="O(n)",
                theta="Θ(n)",
                omega="Ω(1)",
                tight_bound="Θ(n) en caso promedio",
                razonamiento=razonamiento,
                relacion_recurrencia="",
                tecnica_aplicada="Análisis Iterativo Simple",
                tabla_costos=tabla_costos
            )
        
        # Caso 4: Solo condicionales y operaciones constantes
        razonamiento.append("1. No se detectaron ciclos ni recursión.")
        razonamiento.append("2. Solo operaciones y condicionales de tiempo constante.")
        razonamiento.append("3. Complejidad total: O(1)")
        return ComplexityResult(
            big_o="O(1)",
            theta="Θ(1)",
            omega="Ω(1)",
            tight_bound="Θ(1) - Tiempo Constante",
            razonamiento=razonamiento,
            relacion_recurrencia="",
            tecnica_aplicada="Análisis de Tiempo Constante",
            tabla_costos=tabla_costos
        )
