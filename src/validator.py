"""Match generated pseudocode against known algorithmic templates."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional, List, Tuple


@dataclass
class Template:
    """Plantilla de patrón algorítmico conocido."""
    nombre: str
    patrones: Iterable[str]
    complejidad_esperada: str = ""
    descripcion: str = ""
    tecnica: str = ""


@dataclass
class PatternMatch:
    """Resultado de coincidencia de patrón."""
    nombre: str
    confianza: float  # 0.0 a 1.0
    complejidad_esperada: str
    tecnica: str
    patrones_encontrados: List[str]
    descripcion: str = ""


class AlgorithmValidator:
    """Validators compare pseudocode against simplified heuristics."""

    def __init__(self) -> None:
        self.templates = self._cargar_templates()

    def _cargar_templates(self) -> Dict[str, Template]:
        """Carga todos los templates de patrones algorítmicos conocidos."""
        return {
            # Búsquedas
            "Busqueda Lineal": Template(
                nombre="Búsqueda Lineal",
                patrones=("PARA", "SI", "RETORNAR"),
                complejidad_esperada="O(n)",
                descripcion="Recorre secuencialmente todos los elementos",
                tecnica="Fuerza Bruta"
            ),
            "Busqueda Binaria": Template(
                nombre="Búsqueda Binaria",
                patrones=("MIENTRAS", "MEDIO"),
                complejidad_esperada="O(log n)",
                descripcion="Divide el espacio de búsqueda a la mitad",
                tecnica="Divide y Conquista"
            ),
            
            # Ordenamiento - Divide y Conquista
            "Merge Sort": Template(
                nombre="Merge Sort",
                patrones=("DIVIDIR", "COMBINAR", "LLAMAR"),
                complejidad_esperada="O(n log n)",
                descripcion="Divide, ordena recursivamente y combina",
                tecnica="Divide y Conquista"
            ),
            "QuickSort": Template(
                nombre="QuickSort",
                patrones=("PIVOTE", "LLAMAR", "PARA"),
                complejidad_esperada="O(n log n)",
                descripcion="Particiona alrededor del pivote y ordena recursivamente",
                tecnica="Divide y Conquista"
            ),
            "QuickSort Alt": Template(
                nombre="QuickSort",
                patrones=("PIVOTE", "QUICKSORT"),
                complejidad_esperada="O(n log n)",
                descripcion="Particiona alrededor del pivote y ordena recursivamente",
                tecnica="Divide y Conquista"
            ),
            
            # Ordenamiento - Otros
            "Bubble Sort": Template(
                nombre="Bubble Sort",
                patrones=("PARA", "PARA", "INTERCAMBIAR"),
                complejidad_esperada="O(n²)",
                descripcion="Compara e intercambia elementos adyacentes",
                tecnica="Fuerza Bruta"
            ),
            "Selection Sort": Template(
                nombre="Selection Sort",
                patrones=("PARA", "MINIMO", "INTERCAMBIAR"),
                complejidad_esperada="O(n²)",
                descripcion="Selecciona el mínimo y lo coloca en su posición",
                tecnica="Fuerza Bruta"
            ),
            "Insertion Sort": Template(
                nombre="Insertion Sort",
                patrones=("PARA", "MIENTRAS", "INSERTAR"),
                complejidad_esperada="O(n²)",
                descripcion="Inserta cada elemento en su posición correcta",
                tecnica="Incremental"
            ),
            
            # Recursión clásica
            "Factorial": Template(
                nombre="Factorial Recursivo",
                patrones=("LLAMAR", "RETORNAR", "*"),
                complejidad_esperada="O(n)",
                descripcion="Calcula n! recursivamente",
                tecnica="Recursión Lineal"
            ),
            "Fibonacci Recursivo": Template(
                nombre="Fibonacci Recursivo",
                patrones=("LLAMAR", "RETORNAR", "+", "FIBONACCI"),
                complejidad_esperada="O(2^n)",
                descripcion="Calcula Fib(n) con doble recursión",
                tecnica="Recursión Múltiple"
            ),
            "Torres de Hanoi": Template(
                nombre="Torres de Hanoi",
                patrones=("LLAMAR", "MOVER", "HANOI"),
                complejidad_esperada="O(2^n)",
                descripcion="Mueve n discos entre torres",
                tecnica="Recursión Múltiple"
            ),
            
            # Programación Dinámica
            "Fibonacci DP": Template(
                nombre="Fibonacci con DP",
                patrones=("ARREGLO", "PARA", "DP"),
                complejidad_esperada="O(n)",
                descripcion="Calcula Fibonacci con memoización",
                tecnica="Programación Dinámica"
            ),
            "Mochila 0/1": Template(
                nombre="Mochila 0/1 (Knapsack)",
                patrones=("MATRIZ", "PARA", "MAX", "CAPACIDAD"),
                complejidad_esperada="O(nW)",
                descripcion="Maximiza valor con restricción de peso",
                tecnica="Programación Dinámica"
            ),
            "Mochila Alt": Template(
                nombre="Mochila 0/1 (Knapsack)",
                patrones=("DP", "PARA", "MAX"),
                complejidad_esperada="O(nW)",
                descripcion="Maximiza valor con restricción de peso",
                tecnica="Programación Dinámica"
            ),
            "LCS": Template(
                nombre="Longest Common Subsequence",
                patrones=("MATRIZ", "PARA", "MAX", "SI"),
                complejidad_esperada="O(nm)",
                descripcion="Encuentra subsecuencia común más larga",
                tecnica="Programación Dinámica"
            ),
            "Edit Distance": Template(
                nombre="Distancia de Edición",
                patrones=("MATRIZ", "PARA", "MIN", "INSERTAR", "ELIMINAR"),
                complejidad_esperada="O(nm)",
                descripcion="Calcula distancia de edición entre cadenas",
                tecnica="Programación Dinámica"
            ),
            
            # Algoritmos de Grafos
            "BFS": Template(
                nombre="BFS (Búsqueda en Anchura)",
                patrones=("COLA", "MIENTRAS", "ENCOLAR", "DESENCOLAR"),
                complejidad_esperada="O(V + E)",
                descripcion="Recorre grafo por niveles",
                tecnica="Algoritmos de Grafos"
            ),
            "BFS Alt": Template(
                nombre="BFS (Búsqueda en Anchura)",
                patrones=("COLA", "MIENTRAS", "VECINO", "VISITADO"),
                complejidad_esperada="O(V + E)",
                descripcion="Recorre grafo por niveles",
                tecnica="Algoritmos de Grafos"
            ),
            "DFS": Template(
                nombre="DFS (Búsqueda en Profundidad)",
                patrones=("PILA", "MIENTRAS", "APILAR", "DESAPILAR"),
                complejidad_esperada="O(V + E)",
                descripcion="Recorre grafo en profundidad",
                tecnica="Algoritmos de Grafos"
            ),
            "DFS Recursivo": Template(
                nombre="DFS (Búsqueda en Profundidad)",
                patrones=("LLAMAR", "VISITADO", "VECINO", "DFS"),
                complejidad_esperada="O(V + E)",
                descripcion="Recorre grafo en profundidad recursivamente",
                tecnica="Algoritmos de Grafos"
            ),
            "Dijkstra": Template(
                nombre="Dijkstra (Camino más corto)",
                patrones=("COLA", "MIENTRAS", "DISTANCIA", "MINIMO"),
                complejidad_esperada="O((V + E) log V)",
                descripcion="Encuentra camino más corto desde origen",
                tecnica="Algoritmos de Grafos (Greedy)"
            ),
            
            # Algoritmos Greedy
            "Greedy Generico": Template(
                nombre="Algoritmo Greedy",
                patrones=("ORDENAR", "PARA", "SELECCIONAR", "FACTIBLE"),
                complejidad_esperada="O(n log n)",
                descripcion="Selección voraz de candidatos",
                tecnica="Algoritmos Greedy"
            ),
            "Huffman": Template(
                nombre="Codificación Huffman",
                patrones=("COLA", "MIENTRAS", "MINIMO", "COMBINAR"),
                complejidad_esperada="O(n log n)",
                descripcion="Genera código de prefijo óptimo",
                tecnica="Algoritmos Greedy"
            ),
            
            # Backtracking
            "Backtracking Generico": Template(
                nombre="Backtracking",
                patrones=("LLAMAR", "SI", "DESHACER", "CANDIDATO"),
                complejidad_esperada="O(k^n)",
                descripcion="Exploración exhaustiva con poda",
                tecnica="Backtracking"
            ),
            "N-Reinas": Template(
                nombre="Problema de las N Reinas",
                patrones=("LLAMAR", "TABLERO", "REINA", "VALIDO"),
                complejidad_esperada="O(n!)",
                descripcion="Coloca n reinas sin ataques",
                tecnica="Backtracking"
            ),
            
            # Branch and Bound
            "Branch and Bound": Template(
                nombre="Branch and Bound",
                patrones=("COLA", "COTA", "PODA", "MEJOR"),
                complejidad_esperada="O(2^n)",
                descripcion="Exploración con cotas para poda",
                tecnica="Branch and Bound"
            ),
            # Minimax con poda alfa-beta
            "Minimax Alfa-Beta": Template(
                nombre="Minimax Alfa-Beta",
                patrones=("MINIMAX", "ALFA", "BETA", "RETORNAR"),
                complejidad_esperada="O(b^d) (mejor caso con poda ~ O(b^(d/2)))",
                descripcion="Búsqueda adversaria con poda alfa-beta para reducir ramas",
                tecnica="Juego / Búsqueda Adversaria"
            ),
        }

    def match_template(self, pseudocode: str) -> Optional[str]:
        """Retorna el nombre del patrón que coincide o None."""
        match = self.match_template_detailed(pseudocode)
        return match.nombre if match and match.confianza >= 0.5 else None

    def match_template_detailed(self, pseudocode: str) -> Optional[PatternMatch]:
        """Retorna información detallada del patrón que mejor coincide."""
        codigo_upper = pseudocode.upper()
        tokens = set(codigo_upper.split())
        
        mejor_match: Optional[PatternMatch] = None
        mejor_score = 0.0
        
        for template in self.templates.values():
            patrones_encontrados = []
            for patron in template.patrones:
                if patron in codigo_upper:
                    patrones_encontrados.append(patron)
            
            if patrones_encontrados:
                # Calcular confianza basada en proporción de patrones encontrados
                confianza = len(patrones_encontrados) / len(template.patrones)
                
                # Bonus si encuentra todos los patrones
                if confianza == 1.0:
                    confianza = 1.0
                
                if confianza > mejor_score:
                    mejor_score = confianza
                    mejor_match = PatternMatch(
                        nombre=template.nombre,
                        confianza=confianza,
                        complejidad_esperada=template.complejidad_esperada,
                        tecnica=template.tecnica,
                        patrones_encontrados=patrones_encontrados,
                        descripcion=template.descripcion
                    )
        
        return mejor_match

    def get_all_matches(self, pseudocode: str, min_confianza: float = 0.3) -> List[PatternMatch]:
        """Retorna todos los patrones que coinciden con confianza mínima."""
        codigo_upper = pseudocode.upper()
        matches = []
        
        for template in self.templates.values():
            patrones_encontrados = []
            for patron in template.patrones:
                if patron in codigo_upper:
                    patrones_encontrados.append(patron)
            
            if patrones_encontrados:
                confianza = len(patrones_encontrados) / len(template.patrones)
                
                if confianza >= min_confianza:
                    matches.append(PatternMatch(
                        nombre=template.nombre,
                        confianza=confianza,
                        complejidad_esperada=template.complejidad_esperada,
                        tecnica=template.tecnica,
                        patrones_encontrados=patrones_encontrados,
                        descripcion=template.descripcion
                    ))
        
        # Ordenar por confianza descendente
        matches.sort(key=lambda m: m.confianza, reverse=True)
        return matches

    def validate_complexity(self, pseudocode: str, claimed_complexity: str) -> Tuple[bool, str]:
        """Valida si la complejidad reclamada coincide con el patrón detectado."""
        match = self.match_template_detailed(pseudocode)
        
        if not match:
            return True, "No se detectó patrón conocido para validar"
        
        expected = match.complejidad_esperada.upper()
        claimed = claimed_complexity.upper()
        
        # Normalizar notaciones
        expected_normalized = expected.replace(" ", "").replace("(", "").replace(")", "")
        claimed_normalized = claimed.replace(" ", "").replace("(", "").replace(")", "")
        
        if expected_normalized in claimed_normalized or claimed_normalized in expected_normalized:
            return True, f"La complejidad {claimed_complexity} coincide con el patrón {match.nombre}"
        
        return False, f"Posible discrepancia: {match.nombre} típicamente tiene {match.complejidad_esperada}, no {claimed_complexity}"

