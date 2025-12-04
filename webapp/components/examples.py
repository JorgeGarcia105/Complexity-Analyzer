"""
Diccionario de ejemplos organizados por categorías del curso.
"""

EJEMPLO_CATEGORIAS = {
    "📐 Notaciones Asintóticas": {
        "Búsqueda Lineal - O(n)": {"archivo": "tests/ejemplos/busqueda_lineal.txt", "desc": "Recorre secuencialmente. Complejidad lineal O(n)."},
        "Búsqueda Binaria - O(log n)": {"archivo": "tests/ejemplos/busqueda_binaria.txt", "desc": "Divide a la mitad. Complejidad logarítmica O(log n)."},
        "Factorial Iterativo - O(n)": {"archivo": "tests/ejemplos/factorial_recursivo.txt", "desc": "Análisis de complejidad lineal en recursión."},
    },
    "⚔️ Divide y Vencerás": {
        "Merge Sort - O(n log n)": {"archivo": "tests/ejemplos/merge_sort.txt", "desc": "Divide, ordena recursivamente y fusiona. Clásico D&V."},
        "QuickSort - O(n log n)": {"archivo": "tests/ejemplos/quicksort.txt", "desc": "Particiona con pivote y ordena subarreglos."},
        "Potencia Rápida - O(log n)": {"archivo": "tests/ejemplos/potencia_rapida.txt", "desc": "Calcula base^exp dividiendo exponente a la mitad."},
    },
    "🔄 Ecuaciones de Recurrencia": {
        "Fibonacci Recursivo - O(2ⁿ)": {"archivo": "tests/ejemplos/fibonacci_recursivo.txt", "desc": "T(n) = T(n-1) + T(n-2). Recurrencia exponencial."},
        "Factorial Recursivo - O(n)": {"archivo": "tests/ejemplos/factorial_recursivo.txt", "desc": "T(n) = T(n-1) + O(1). Recurrencia lineal."},
        "Torres de Hanoi - O(2ⁿ)": {"archivo": "tests/ejemplos/torres_hanoi.txt", "desc": "T(n) = 2T(n-1) + O(1). Requiere 2ⁿ-1 movimientos."},
        "Merge Sort (Recurrencia)": {"archivo": "tests/ejemplos/merge_sort.txt", "desc": "T(n) = 2T(n/2) + O(n). Teorema Maestro: caso 2."},
    },
    "💾 Programación Dinámica": {
        "Fibonacci Memoización - O(n)": {"archivo": "tests/ejemplos/fibonacci_dp.txt", "desc": "Almacena resultados previos. Reduce de O(2ⁿ) a O(n)."},
        "Mochila 0/1 - O(n×W)": {"archivo": "tests/ejemplos/mochila_01.txt", "desc": "Maximiza valor con capacidad limitada."},
        "LCS (Subsecuencia Común)": {"archivo": "tests/ejemplos/lcs.txt", "desc": "Encuentra subsecuencia común más larga. Tabla 2D."},
        "Líneas de Ensamblaje - O(n)": {"archivo": "tests/ejemplos/lineas_ensamblaje.txt", "desc": "Minimiza tiempo de producción entre dos líneas."},
        "Matriz Encadenada - O(n³)": {"archivo": "tests/ejemplos/matriz_encadenada.txt", "desc": "Minimiza multiplicaciones escalares."},
    },
    "🎯 Algoritmos Voraces (Greedy)": {
        "Cambio Monedas Voraz - O(n)": {"archivo": "tests/ejemplos/monedas_voraz.txt", "desc": "Elige moneda mayor posible."},
        "Mochila Fraccionaria": {"archivo": "tests/ejemplos/mochila_fraccionaria.txt", "desc": "Permite fracciones de items. Ordena por valor/peso."},
        "Dijkstra - O((V+E) log V)": {"archivo": "tests/ejemplos/dijkstra.txt", "desc": "Camino más corto con selección greedy."},
    },
    "🔙 Backtracking": {
        "N-Reinas - O(n!)": {"archivo": "tests/ejemplos/n_reinas.txt", "desc": "Coloca n reinas sin que se ataquen."},
        "N-Reinas Optimizado (Bits)": {"archivo": "tests/ejemplos/n_reinas_optimizado.txt", "desc": "Versión 3-5x más rápida usando bits."},
        "Suma de Subconjuntos - O(2ⁿ)": {"archivo": "tests/ejemplos/suma_subconjuntos_bt.txt", "desc": "Encuentra subconjuntos que sumen objetivo."},
        "Coloreado de Grafos - O(mⁿ)": {"archivo": "tests/ejemplos/coloreado_grafos.txt", "desc": "Colorea grafo con k colores."},
    },
    "🌳 Branch & Bound": {
        "TSP (Viajante) - B&B": {"archivo": "tests/ejemplos/tsp_branch_bound.txt", "desc": "Ruta mínima visitando todas las ciudades."},
        "Asignación Trabajos - B&B": {"archivo": "tests/ejemplos/trabajos_branch_bound.txt", "desc": "Maximiza ganancia con plazos."},
        "Minimax Alfa-Beta": {"archivo": "tests/ejemplos/minimax_alfa_beta.txt", "desc": "Búsqueda adversaria con poda alfa-beta."},
    },
    "🌐 Grafos (Complemento)": {
        "BFS - O(V+E)": {"archivo": "tests/ejemplos/bfs.txt", "desc": "Recorrido por niveles."},
        "DFS - O(V+E)": {"archivo": "tests/ejemplos/dfs.txt", "desc": "Recorrido en profundidad."},
    },
    "🧩 Heurísticos y Aproximados": {
        "TSP Vecino Cercano - O(n²)": {"archivo": "tests/ejemplos/tsp_vecino_cercano.txt", "desc": "Heurística: elige ciudad más cercana."},
        "A* (A Estrella) - O(E log V)": {"archivo": "tests/ejemplos/a_estrella.txt", "desc": "Búsqueda informada con heurística."},
        "Algoritmo Genético TSP": {"archivo": "tests/ejemplos/tsp_genetico.txt", "desc": "Evolución con selección, cruce y mutación."},
        "Recocido Simulado TSP": {"archivo": "tests/ejemplos/recocido_simulado.txt", "desc": "Inspirado en metalurgia."},
        "Set Cover Greedy": {"archivo": "tests/ejemplos/set_cover_greedy.txt", "desc": "Cobertura de conjuntos voraz."},
        "PTAS Mochila": {"archivo": "tests/ejemplos/ptas_mochila.txt", "desc": "Esquema de aproximación polinomial."},
    },
}

# Mapeo de algoritmos a IDs para detección
ALGORITMO_IDS = {
    "quicksort": ["quicksort", "quick_sort", "ordenamiento_rapido"],
    "mergesort": ["mergesort", "merge_sort", "ordenamiento_mezcla"],
    "bubblesort": ["burbuja", "bubble_sort", "bubble"],
    "insertionsort": ["insercion", "insertion_sort", "insercion_directa"],
    "selectionsort": ["seleccion", "selection_sort"],
    "heapsort": ["heapsort", "heap_sort", "monticulo"],
    "busquedabinaria": ["busqueda_binaria", "binary_search", "binaria"],
    "fibonacci": ["fibonacci", "fib"],
    "factorial": ["factorial"],
    "hanoi": ["hanoi", "torres_hanoi", "torres de hanoi"],
    "nqueens": ["n_reinas", "nqueens", "reinas"],
    "bfs": ["bfs", "busqueda_anchura", "anchura"],
    "dfs": ["dfs", "busqueda_profundidad", "profundidad"],
    "dijkstra": ["dijkstra", "camino_corto"],
    "lcs": ["lcs", "subsecuencia_comun", "longest_common"],
    "mochila": ["mochila", "knapsack", "mochila_01"],
    "lineas": ["lineas_ensamblaje", "assembly_line", "ensamblaje"],
    "matriz": ["matriz_encadenada", "matrix_chain", "multiplicacion_matrices"],
    "tspbb": ["tsp_branch", "viajante_bb", "tsp"],
    "minimax": ["minimax", "alfa_beta", "alpha_beta"],
}


def detectar_tipo_algoritmo(texto: str) -> str:
    """Detecta el tipo de algoritmo basándose en el texto."""
    texto_lower = texto.lower()
    for alg_id, keywords in ALGORITMO_IDS.items():
        for kw in keywords:
            if kw in texto_lower:
                return alg_id
    return "generico"


# Información de casos (mejor, promedio, peor)
CASOS_COMPLEJIDAD = {
    "quicksort": {
        "mejor": ("O(n log n)", "Pivote divide el arreglo uniformemente", "🟢"),
        "promedio": ("O(n log n)", "División razonablemente balanceada", "🟢"),
        "peor": ("O(n²)", "Arreglo ya ordenado o pivote extremo", "🔴"),
        "descripcion": "El rendimiento depende de la selección de pivote. Mediana-de-3 mejora el caso promedio."
    },
    "mergesort": {
        "mejor": ("O(n log n)", "Siempre divide y fusiona de igual forma", "🟢"),
        "promedio": ("O(n log n)", "Complejidad garantizada", "🟢"),
        "peor": ("O(n log n)", "Consistente en todos los casos", "🟢"),
        "descripcion": "Merge Sort es estable y garantiza O(n log n), pero requiere O(n) espacio adicional."
    },
    "bubblesort": {
        "mejor": ("O(n)", "Arreglo ya ordenado (con bandera)", "🟢"),
        "promedio": ("O(n²)", "Arreglo en orden aleatorio", "🟡"),
        "peor": ("O(n²)", "Arreglo en orden inverso", "🔴"),
        "descripcion": "Poco eficiente para grandes conjuntos. Útil solo para fines didácticos."
    },
    "insertionsort": {
        "mejor": ("O(n)", "Arreglo ya ordenado", "🟢"),
        "promedio": ("O(n²)", "Elementos desordenados", "🟡"),
        "peor": ("O(n²)", "Arreglo en orden inverso", "🔴"),
        "descripcion": "Eficiente para arreglos pequeños o casi ordenados. Usado como base en algoritmos híbridos."
    },
    "selectionsort": {
        "mejor": ("O(n²)", "Siempre busca el mínimo en subarreglo", "🔴"),
        "promedio": ("O(n²)", "Cuadrático independiente del orden", "🔴"),
        "peor": ("O(n²)", "No hay optimización posible", "🔴"),
        "descripcion": "Siempre realiza O(n²) comparaciones. No es adaptativo."
    },
    "heapsort": {
        "mejor": ("O(n log n)", "Construcción y extracción constantes", "🟢"),
        "promedio": ("O(n log n)", "Siempre O(n log n)", "🟢"),
        "peor": ("O(n log n)", "Garantizado por estructura de heap", "🟢"),
        "descripcion": "In-place y consistente, pero no estable ni cache-friendly."
    },
    "busquedabinaria": {
        "mejor": ("O(1)", "Elemento está en el centro", "🟢"),
        "promedio": ("O(log n)", "División logarítmica", "🟢"),
        "peor": ("O(log n)", "Elemento no existe o está en extremo", "🟢"),
        "descripcion": "Requiere arreglo ordenado. Muy eficiente para grandes conjuntos."
    },
    "fibonacci": {
        "mejor": ("O(n)", "Con memoización o iterativo", "🟢"),
        "promedio": ("O(2ⁿ)", "Sin optimización, árbol exponencial", "🔴"),
        "peor": ("O(2ⁿ)", "Máxima redundancia en recursión", "🔴"),
        "descripcion": "La recursión ingenua genera árbol de O(2ⁿ). Memoización reduce a O(n)."
    },
    "hanoi": {
        "mejor": ("O(2ⁿ)", "Se requieren 2ⁿ-1 movimientos mínimos", "🔴"),
        "promedio": ("O(2ⁿ)", "Número de movimientos es fijo para n discos", "🔴"),
        "peor": ("O(2ⁿ)", "No hay forma de mejorar el algoritmo óptimo", "🔴"),
        "descripcion": "El problema tiene una solución única óptima. Ejemplo clásico de exponencialidad."
    },
    "nqueens": {
        "mejor": ("O(n!)", "Backtracking con poda encuentra solución rápido", "🟡"),
        "promedio": ("O(n!)", "Depende de la estrategia de poda", "🔴"),
        "peor": ("O(n!)", "En el peor caso explora todas las permutaciones", "🔴"),
        "descripcion": "NP-completo. La poda reduce significativamente el espacio en la práctica."
    },
    "tspbb": {
        "mejor": ("O(n!)", "Branch & Bound con buena cota inicial", "🟡"),
        "promedio": ("O(n!)", "La poda reduce pero sigue siendo exponencial", "🔴"),
        "peor": ("O(n!)", "Debe explorar todas las permutaciones", "🔴"),
        "descripcion": "NP-difícil. Branch & Bound ofrece soluciones exactas pero no polinomiales."
    },
}


def obtener_casos_complejidad(algoritmo_id: str):
    """Obtiene los casos de complejidad para un algoritmo."""
    return CASOS_COMPLEJIDAD.get(algoritmo_id, None)
