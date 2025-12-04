"""
Módulo de componentes de la webapp.
Contiene utilidades compartidas, estilos y constantes.
"""

from .styles import COLORS, COMPLEXITY_STYLES, INSTRUCTION_COSTS, get_complexity_style, get_complexity_emoji
from .charts import generate_comparison_chart, generate_single_chart
from .gemini_client import GeminiClient, GEMINI_AVAILABLE
from .algorithms import detectar_algoritmo, obtener_casos_complejidad
from .tracing import (
    quicksort_seguimiento,
    mergesort_seguimiento,
    burbuja_seguimiento,
    insercion_seguimiento,
    seleccion_seguimiento,
    heapsort_seguimiento,
    generar_arreglo_aleatorio,
    parsear_arreglo,
    ALGORITMOS_SEGUIMIENTO
)

# Importar funciones avanzadas de seguimiento para UI
from .advanced_tracing import (
    COMPLEJIDAD_ORDENAMIENTO,
    # Algoritmos de ordenamiento (UI)
    quicksort_seguimiento as quicksort_seguimiento_ui,
    mergesort_seguimiento as mergesort_seguimiento_ui,
    bubblesort_seguimiento,
    insertionsort_seguimiento,
    selectionsort_seguimiento,
    # Búsqueda y DP
    busqueda_binaria_seguimiento,
    fibonacci_dp_seguimiento,
    lcs_seguimiento,
    matriz_encadenada_seguimiento,
    mochila_seguimiento,
    # Grafos
    bfs_seguimiento,
    dfs_seguimiento,
    dijkstra_seguimiento,
    # Otros
    lineas_ensamblaje_seguimiento,
    generar_grafo_bfs_dfs,
)

__all__ = [
    # Estilos
    'COLORS',
    'COMPLEXITY_STYLES',
    'INSTRUCTION_COSTS',
    'get_complexity_style',
    'get_complexity_emoji',
    # Gráficos
    'generate_comparison_chart',
    'generate_single_chart',
    # Gemini
    'GeminiClient',
    'GEMINI_AVAILABLE',
    # Algoritmos
    'detectar_algoritmo',
    'obtener_casos_complejidad',
    # Trazado básico
    'quicksort_seguimiento',
    'mergesort_seguimiento',
    'burbuja_seguimiento',
    'insercion_seguimiento',
    'seleccion_seguimiento',
    'heapsort_seguimiento',
    'generar_arreglo_aleatorio',
    'parsear_arreglo',
    'ALGORITMOS_SEGUIMIENTO',
    # Trazado avanzado UI
    'COMPLEJIDAD_ORDENAMIENTO',
    'quicksort_seguimiento_ui',
    'mergesort_seguimiento_ui',
    'bubblesort_seguimiento',
    'insertionsort_seguimiento',
    'selectionsort_seguimiento',
    'busqueda_binaria_seguimiento',
    'fibonacci_dp_seguimiento',
    'lcs_seguimiento',
    'matriz_encadenada_seguimiento',
    'mochila_seguimiento',
    'bfs_seguimiento',
    'dfs_seguimiento',
    'dijkstra_seguimiento',
    'lineas_ensamblaje_seguimiento',
    'generar_grafo_bfs_dfs',
]
