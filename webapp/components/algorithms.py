"""
Funciones de detección de algoritmos y casos de complejidad.
Copiado exactamente desde app.py para mantener consistencia.
"""

from typing import Dict, Optional, Tuple


def detectar_algoritmo(pseudo: str) -> Tuple[Optional[str], str]:
    """Detecta el tipo de algoritmo a partir del pseudocódigo."""
    txt = (pseudo or "").upper()
    if any(k in txt for k in ["QUICKSORT", "QUICK_SORT"]):
        return "quicksort", "QuickSort (Divide y Vencerás)"
    if any(k in txt for k in ["MERGE", "MERGESORT", "MERGE_SORT"]):
        return "mergesort", "Merge Sort (Divide y Vencerás)"
    if any(k in txt for k in ["BURBUJA", "BUBBLE"]):
        return "burbuja", "Bubble Sort"
    if any(k in txt for k in ["INSERCION", "INSERTION"]):
        return "insercion", "Insertion Sort"
    if any(k in txt for k in ["SELECCION", "SELECTION"]) and "SORT" in txt:
        return "seleccion", "Selection Sort"
    if any(k in txt for k in ["HEAPSORT", "HEAP_SORT", "HEAP SORT"]):
        return "heapsort", "Heap Sort"
    if any(k in txt for k in ["BUSQUEDA_BINARIA", "BUSQUEDA BINARIA", "BINARY_SEARCH", "BINARIA"]):
        return "busqueda_binaria", "Búsqueda Binaria"
    if "FIBONACCI" in txt and ("DP" in txt or "DINAMICA" in txt or "MEMO" in txt or "TABLA" in txt):
        return "fibonacci_dp", "Fibonacci (Programación Dinámica)"
    if "FIBONACCI" in txt:
        return "fibonacci", "Fibonacci"
    if "FACTORIAL" in txt:
        return "factorial", "Factorial"
    if any(k in txt for k in ["HANOI", "TORRES_HANOI"]):
        return "hanoi", "Torres de Hanoi"
    if any(k in txt for k in ["REINAS", "N-REINAS", "NQUEENS"]):
        return "nqueens", "N-Reinas (Backtracking)"
    if any(k in txt for k in ["LINEAS_ENSAMBLAJE", "LINEAS ENSAMBLAJE", "ASSEMBLY", "ENSAMBLAJE"]):
        return "ensamblaje", "Líneas de Ensamblaje (DP)"
    if any(k in txt for k in ["LCS", "LONGEST COMMON", "SUBSECUENCIA COMÚN", "SUBSECUENCIA COMUN"]):
        return "lcs", "LCS (Subsecuencia Común más Larga)"
    if any(k in txt for k in ["MATRIZ_ENCADENADA", "MATRIZ ENCADENADA", "MCM", "CHAIN MATRIX"]):
        return "matriz_chain", "Multiplicación de Matrices Encadenadas"
    if "MOCHILA" in txt:
        return "knapsack", "Mochila 0/1"
    if any(k in txt for k in ["DIJKSTRA", "CAMINO MINIMO", "CAMINO MÁS CORTO"]):
        return "dijkstra", "Dijkstra (Camino Mínimo)"
    if any(k in txt for k in ["TSP", "VIAJANTE", "TRAVELING"]):
        return "tspbb", "TSP Branch & Bound"
    if any(k in txt for k in ["BFS", "AMPLITUD"]):
        return "bfs", "BFS (Búsqueda en Amplitud)"
    if any(k in txt for k in ["DFS", "PROFUNDIDAD"]):
        return "dfs", "DFS (Búsqueda en Profundidad)"
    return None, "No detectado"


def obtener_casos_complejidad(algoritmo_id: str) -> Optional[Dict]:
    """
    Devuelve información de complejidad para mejor, peor y caso promedio.
    """
    casos = {
        "quicksort": {
            "mejor": ("O(n log n)", "Pivote divide el arreglo en mitades iguales", "🟢"),
            "promedio": ("O(n log n)", "Pivotes aleatorios producen divisiones balanceadas", "🟡"),
            "peor": ("O(n²)", "Arreglo ya ordenado o pivote siempre es el mínimo/máximo", "🔴"),
            "descripcion": "El rendimiento depende de la elección del pivote. Se puede mejorar con pivote aleatorio o mediana de tres."
        },
        "mergesort": {
            "mejor": ("O(n log n)", "Siempre divide y mezcla independientemente del orden", "🟢"),
            "promedio": ("O(n log n)", "El número de operaciones es consistente", "🟡"),
            "peor": ("O(n log n)", "El algoritmo es estable y predecible", "🟢"),
            "descripcion": "Complejidad garantizada en todos los casos. Requiere O(n) espacio adicional."
        },
        "burbuja": {
            "mejor": ("O(n)", "Arreglo ya ordenado (con optimización de bandera)", "🟢"),
            "promedio": ("O(n²)", "Elementos dispersos aleatoriamente", "🟡"),
            "peor": ("O(n²)", "Arreglo ordenado en orden inverso", "🔴"),
            "descripcion": "Simple pero ineficiente. Útil solo para arreglos pequeños o casi ordenados."
        },
        "insercion": {
            "mejor": ("O(n)", "Arreglo ya ordenado (solo comparaciones, sin movimientos)", "🟢"),
            "promedio": ("O(n²)", "Elementos en orden aleatorio", "🟡"),
            "peor": ("O(n²)", "Arreglo en orden inverso (máximo de movimientos)", "🔴"),
            "descripcion": "Eficiente para arreglos pequeños y casi ordenados. Es adaptativo y estable."
        },
        "seleccion": {
            "mejor": ("O(n²)", "Siempre busca el mínimo en todo el subarreglo restante", "🟡"),
            "promedio": ("O(n²)", "El número de comparaciones es fijo: n(n-1)/2", "🟡"),
            "peor": ("O(n²)", "No hay mejoras posibles en el algoritmo básico", "🔴"),
            "descripcion": "Realiza el mínimo número de intercambios O(n), pero siempre O(n²) comparaciones."
        },
        "heapsort": {
            "mejor": ("O(n log n)", "Construcción del heap y extracción consistentes", "🟢"),
            "promedio": ("O(n log n)", "Operaciones de heap mantienen complejidad logarítmica", "🟡"),
            "peor": ("O(n log n)", "Garantizado en todos los casos", "🟢"),
            "descripcion": "In-place y con complejidad garantizada. No es estable."
        },
        "busqueda_binaria": {
            "mejor": ("O(1)", "Elemento buscado está en el medio del arreglo", "🟢"),
            "promedio": ("O(log n)", "El elemento está en alguna posición del arreglo", "🟡"),
            "peor": ("O(log n)", "Elemento no existe o está en un extremo", "🟢"),
            "descripcion": "Requiere que el arreglo esté ordenado. Muy eficiente para búsquedas."
        },
        "bfs": {
            "mejor": ("O(V + E)", "Grafo disperso, nodo encontrado rápidamente", "🟢"),
            "promedio": ("O(V + E)", "Recorre todos los vértices y aristas accesibles", "🟡"),
            "peor": ("O(V + E)", "Debe explorar todo el grafo", "🟡"),
            "descripcion": "V = vértices, E = aristas. Garantiza el camino más corto en grafos no ponderados."
        },
        "dfs": {
            "mejor": ("O(V + E)", "Nodo encontrado en la primera rama", "🟢"),
            "promedio": ("O(V + E)", "Recorre vértices y aristas del grafo", "🟡"),
            "peor": ("O(V + E)", "Debe explorar todo el grafo", "🟡"),
            "descripcion": "V = vértices, E = aristas. Útil para detectar ciclos y ordenamiento topológico."
        },
        "dijkstra": {
            "mejor": ("O((V + E) log V)", "Con cola de prioridad (heap binario)", "🟢"),
            "promedio": ("O((V + E) log V)", "Implementación estándar con heap", "🟡"),
            "peor": ("O(V²)", "Implementación con matriz de adyacencia sin heap", "🟡"),
            "descripcion": "Con heap de Fibonacci puede alcanzar O(E + V log V). No funciona con pesos negativos."
        },
        "knapsack": {
            "mejor": ("O(nW)", "Programación dinámica: n objetos, W capacidad", "🟡"),
            "promedio": ("O(nW)", "La tabla siempre tiene nW entradas", "🟡"),
            "peor": ("O(nW)", "Pseudo-polinomial (depende del valor de W)", "🟡"),
            "descripcion": "El problema es NP-completo. La solución DP es pseudo-polinomial."
        },
        "fibonacci": {
            "mejor": ("O(2ⁿ)", "Recursión simple sin optimización", "🔴"),
            "promedio": ("O(2ⁿ)", "Árbol de recursión exponencial", "🔴"),
            "peor": ("O(2ⁿ)", "Muchos subproblemas repetidos", "🔴"),
            "descripcion": "La versión recursiva es muy ineficiente. Usar DP o memoización para O(n)."
        },
        "fibonacci_dp": {
            "mejor": ("O(n)", "Con memoización o tabulación", "🟢"),
            "promedio": ("O(n)", "Calcula cada valor una sola vez", "🟢"),
            "peor": ("O(n)", "Garantizado con espacio O(n) o O(1)", "🟢"),
            "descripcion": "Optimización con programación dinámica. Puede reducirse a O(1) espacio."
        },
        "factorial": {
            "mejor": ("O(n)", "Calculado iterativamente", "🟢"),
            "promedio": ("O(n)", "n multiplicaciones siempre necesarias", "🟢"),
            "peor": ("O(n)", "Lineal en todos los casos", "🟢"),
            "descripcion": "Puede calcularse recursiva o iterativamente con la misma complejidad."
        },
        "hanoi": {
            "mejor": ("O(2ⁿ)", "Se requieren 2ⁿ-1 movimientos mínimos", "🔴"),
            "promedio": ("O(2ⁿ)", "Número de movimientos es fijo para n discos", "🔴"),
            "peor": ("O(2ⁿ)", "No hay forma de mejorar el algoritmo óptimo", "🔴"),
            "descripcion": "El problema tiene una solución única óptima. Es un ejemplo clásico de exponencialidad."
        },
        "nqueens": {
            "mejor": ("O(n!)", "Backtracking con poda encuentra solución rápido", "🟡"),
            "promedio": ("O(n!)", "Depende de la estrategia de poda", "🔴"),
            "peor": ("O(n!)", "En el peor caso explora todas las permutaciones", "🔴"),
            "descripcion": "NP-completo. La poda reduce significativamente el espacio de búsqueda en la práctica."
        },
        "tspbb": {
            "mejor": ("O(n!)", "Branch & Bound con buena cota inicial", "🟡"),
            "promedio": ("O(n!)", "La poda reduce pero sigue siendo exponencial", "🔴"),
            "peor": ("O(n!)", "Debe explorar todas las permutaciones", "🔴"),
            "descripcion": "NP-difícil. Branch & Bound ofrece soluciones exactas pero no polinomiales."
        }
    }
    return casos.get(algoritmo_id, None)
