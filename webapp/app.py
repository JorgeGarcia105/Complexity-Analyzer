"""
Webapp del Analizador de Complejidades Algorítmicas
Universidad de Caldas - Análisis y Diseño de Algoritmos
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from typing import Dict
import math
import pandas as pd
import plotly.graph_objects as go
from dataclasses import dataclass
from dotenv import load_dotenv

try:
    from src.parser import NaturalLanguageParser
    from src.complexity import ComplexityAnalyzer
    from src.validator import AlgorithmValidator
    from src.utils import diagram as diagram_mod
    from src.utils.diagram import (
        pseudocode_to_flowchart_dot, 
        pseudocode_to_recursion_tree_dot,
        generate_recursion_tree_visualization,
        generate_recursion_tree_with_pruning,
        generate_nqueens_tree,
        tree_to_dot
    )
    import importlib
    # Intentar obtener generate_minimax_tree de forma segura (maneja caché de Streamlit)
    generate_minimax_tree_fn = getattr(diagram_mod, 'generate_minimax_tree', None)
    if generate_minimax_tree_fn is None:
        try:
            diagram_mod = importlib.reload(diagram_mod)
            generate_minimax_tree_fn = getattr(diagram_mod, 'generate_minimax_tree', None)
        except Exception:
            generate_minimax_tree_fn = None
    from src.utils.tracer import ExecutionTracer
except ImportError as e:
    st.error(f"Error al importar módulos: {e}")
    st.stop()

# Cargar variables de entorno desde .env (opcional, no subir .env a git)
load_dotenv()

GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    pass


COLORS = {
    "background": "#0E1117",      # fondo oscuro principal
    "surface": "#1E1E2E",         # tarjetas y contenedores
    "primary": "#00D4AA",         # verde esmeralda brillante (acentos y éxito)
    "secondary": "#7C3AED",       # morado elegante
    "success": "#10B981",         # verde éxito
    "warning": "#F59E0B",         # ámbar
    "danger": "#EF4444",          # rojo error
    "text_primary": "#FAFAFA",    # texto principal
    "text_secondary": "#94A3B8",  # texto secundario
    "border": "#334155",
}

# Estilos accesibles para tarjetas de complejidad (alto contraste)
COMPLEXITY_STYLES = {
    "O(1)":      {"border": COLORS["success"],   "bg": "#08342B", "desc": "Constante • Excelente",   "color": COLORS["success"]},
    "O(LOG N)":  {"border": COLORS["primary"],   "bg": "#052F29", "desc": "Logarítmica • Muy buena", "color": COLORS["primary"]},
    "O(N)":      {"border": COLORS["secondary"], "bg": "#1E1E2E", "desc": "Lineal • Estándar",      "color": COLORS["secondary"]},
    "O(N LOG N)": {"border": COLORS["secondary"], "bg": "#231F3A", "desc": "Cuasilineal • Eficiente", "color": COLORS["secondary"]},
    "O(N²)":     {"border": COLORS["warning"],   "bg": "#33280A", "desc": "Cuadrática • Moderada",  "color": COLORS["warning"]},
    "O(N³)":     {"border": COLORS["warning"],   "bg": "#3A2408", "desc": "Cúbica • Costosa",       "color": COLORS["warning"]},
    "O(2^N)":    {"border": COLORS["danger"],    "bg": "#3A1012", "desc": "Exponencial • Muy costosa", "color": COLORS["danger"]},
    "O(N!)":     {"border": COLORS["danger"],    "bg": "#3C0E12", "desc": "Factorial • Impráctica", "color": COLORS["danger"]},
}

def get_complexity_style(complexity: str) -> dict:
    c = (complexity or '').upper().replace(' ', '')
    for key, style in COMPLEXITY_STYLES.items():
        if key.replace(' ', '') in c:
            # Añadir label para compatibilidad retro
            return {**style, "label": style["desc"]}
    return {"border": COLORS["border"], "bg": COLORS["surface"], "desc": "Desconocida", "color": COLORS["primary"], "label": "Desconocida"}


class GeminiClient:
    """Cliente para la API de Google Gemini.
    
    Documentación oficial: https://ai.google.dev/gemini-api/docs/quickstart
    """
    def __init__(self, api_key: str = None):
        if not GEMINI_AVAILABLE:
            raise RuntimeError("google-generativeai no está instalado. Ejecuta: pip install google-generativeai")
        
        # Si no se pasa api_key, intentar leer de variable de entorno GEMINI_API_KEY
        # Según docs oficiales: https://ai.google.dev/gemini-api/docs/quickstart
        if api_key:
            genai.configure(api_key=api_key)
        else:
            # El SDK detecta automáticamente GEMINI_API_KEY del entorno
            env_key = os.getenv("GEMINI_API_KEY")
            if env_key:
                genai.configure(api_key=env_key)
            else:
                raise RuntimeError("No se encontró API key. Configura GEMINI_API_KEY en .env o pásala como parámetro.")
        
        # Modelo recomendado según docs oficiales (nov 2025)
        # Opciones: gemini-2.0-flash, gemini-1.5-pro, gemini-1.5-flash
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    def chat(self, message: str, history: list = None) -> str:
        """Envía un mensaje al modelo con historial de conversación opcional.
        
        Args:
            message: Mensaje del usuario
            history: Lista de tuplas (role, text) con el historial
        Returns:
            Respuesta del modelo
        """
        # Construir prompt con historial (máximo últimos 10 mensajes para no exceder tokens)
        prompt = ""
        if history:
            # Truncar a últimos 10 mensajes
            recent = history[-10:] if len(history) > 10 else history
            for role, text in recent:
                prefix = "Usuario" if role == "user" else "Asistente"
                prompt += f"{prefix}: {text}\n"
        prompt += f"Usuario: {message}\nAsistente:"
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            return f"Error: {str(e)}"
    
    def translate_to_pseudocode(self, text: str) -> str:
        prompt = f"""Convierte a pseudocódigo usando: ALGORITMO, INICIO, FIN, SI...ENTONCES...FIN_SI, PARA...HASTA...HACER...FIN_PARA, MIENTRAS...HACER...FIN_MIENTRAS, LLAMAR, RETORNAR, <-
Texto: {text}
Responde SOLO el pseudocódigo:"""
        try:
            return self.model.generate_content(prompt).text.strip()
        except Exception as e:
            raise RuntimeError(f"Error: {str(e)}")
    
    def validate_analysis(self, pseudocode: str, analysis: Dict) -> str:
        prompt = f"""Valida este análisis de complejidad:
Pseudocódigo: {pseudocode}
Análisis: O={analysis.get('O')}, Θ={analysis.get('Theta')}, Ω={analysis.get('Omega')}
¿Es correcto? Explica brevemente."""
        try:
            return self.model.generate_content(prompt).text.strip()
        except Exception as e:
            return f"Error: {str(e)}"


def load_example(filename: str) -> str:
    try:
        path = os.path.join(os.path.dirname(__file__), '..', filename)
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return ""


def generate_comparison_chart():
    """Genera un gráfico Plotly comparando todas las complejidades."""
    n_values = list(range(1, 20))
    
    # Paleta de colores armónica
    funcs = {
        "O(1) Constante": (lambda n: 1, "#059669"),        # Esmeralda
        "O(log n) Logarítmica": (lambda n: max(1, math.log2(n)), "#0891b2"),  # Cyan
        "O(n) Lineal": (lambda n: n, "#2563eb"),           # Azul
        "O(n log n) Cuasilineal": (lambda n: n * max(1, math.log2(n)), "#7c3aed"),  # Violeta
        "O(n²) Cuadrática": (lambda n: n * n, "#ea580c"),  # Naranja
        "O(2ⁿ) Exponencial": (lambda n: min(2 ** n, 300), "#dc2626"),  # Rojo
    }
    
    fig = go.Figure()
    
    for name, (func, color) in funcs.items():
        y_values = [func(n) for n in n_values]
        fig.add_trace(go.Scatter(
            x=n_values,
            y=y_values,
            mode='lines+markers',
            name=name,
            line=dict(color=color, width=3),
            marker=dict(size=7, color=color),
            hovertemplate=f'{name}<br>n=%{{x}}<br>ops=%{{y:.0f}}<extra></extra>'
        ))
    
    fig.update_layout(
        title=dict(
            text='📈 Comparación de Complejidades Algorítmicas',
            font=dict(size=18, color=COLORS['text_primary'], family='Arial'),
            x=0.5
        ),
        xaxis=dict(
            title=dict(text='n (tamaño de entrada)', font=dict(color=COLORS['text_secondary'], size=12)),
            gridcolor='rgba(148,163,184,0.25)',
            linecolor=COLORS['border'],
            tickfont=dict(color=COLORS['text_secondary'], size=11)
        ),
        yaxis=dict(
            title=dict(text='Operaciones', font=dict(color=COLORS['text_secondary'], size=12)),
            gridcolor='rgba(148,163,184,0.25)',
            linecolor=COLORS['border'],
            tickfont=dict(color=COLORS['text_secondary'], size=11)
        ),
        plot_bgcolor=COLORS['surface'],
        paper_bgcolor=COLORS['background'],
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='center',
            x=0.5,
            font=dict(size=11, color=COLORS['text_secondary']),
            bgcolor='rgba(30,30,46,0.85)'
        ),
        margin=dict(l=60, r=30, t=80, b=50),
        height=400
    )
    
    return fig


def generate_single_chart(complexity: str):
    """Genera un gráfico Plotly para una complejidad específica."""
    n_values = list(range(1, 25))
    style = get_complexity_style(complexity)
    color = style["color"]
    
    # Determinar función
    c = complexity.upper()
    if "O(1)" in c:
        func = lambda n: 1
        name = "O(1) Constante"
        color = "#059669"
    elif "LOG N)" in c and "N LOG" not in c:
        func = lambda n: max(1, math.log2(n))
        name = "O(log n) Logarítmica"
        color = "#0891b2"
    elif "N LOG" in c:
        func = lambda n: n * max(1, math.log2(n))
        name = "O(n log n) Cuasilineal"
        color = "#7c3aed"
    elif "N²" in c or "N^2" in c or "N2" in c:
        func = lambda n: n * n
        name = "O(n²) Cuadrática"
        color = "#ea580c"
    elif "N³" in c or "N^3" in c:
        func = lambda n: n ** 3
        name = "O(n³) Cúbica"
        color = "#be123c"
    elif "2^N" in c or "2N" in c or "2^" in c:
        func = lambda n: min(2 ** n, 5000)
        name = "O(2ⁿ) Exponencial"
        color = "#dc2626"
    elif "V + E" in c or "V+E" in c:
        func = lambda n: n + n * 2
        name = "O(V+E) Grafos"
        color = "#0d9488"
    elif "NW" in c or "N*W" in c:
        func = lambda n: n * 10
        name = "O(n·W) Prog. Dinámica"
        color = "#7c3aed"
    else:
        func = lambda n: n
        name = "O(n) Lineal"
        color = "#2563eb"
    
    y_values = [func(n) for n in n_values]
    
    # Convertir color hex a RGB para el área con transparencia
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    
    fig = go.Figure()
    
    # Área bajo la curva con gradiente
    fig.add_trace(go.Scatter(
        x=n_values,
        y=y_values,
        fill='tozeroy',
        fillcolor=f'rgba({r}, {g}, {b}, 0.25)',
        line=dict(color='rgba(0,0,0,0)', width=0),
        showlegend=False,
        hoverinfo='skip'
    ))
    
    # Línea principal con marcadores
    fig.add_trace(go.Scatter(
        x=n_values,
        y=y_values,
        mode='lines+markers',
        name=name,
        line=dict(color=color, width=3, shape='spline'),
        marker=dict(
            size=7,
            color=color,
            line=dict(width=2, color=COLORS['background'])
        ),
        hovertemplate='<b>n = %{x}</b><br>Operaciones: %{y:.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text=f'📊 Crecimiento: {name}',
            font=dict(size=18, color=COLORS['primary'], family='Arial'),
            x=0.5
        ),
        xaxis=dict(
            title=dict(text='n (tamaño de entrada)', font=dict(color=COLORS['text_secondary'], size=12)),
            gridcolor='rgba(148,163,184,0.25)',
            linecolor=COLORS['border'],
            linewidth=1,
            tickfont=dict(color=COLORS['text_secondary'], size=11),
            zeroline=False
        ),
        yaxis=dict(
            title=dict(text='Número de operaciones', font=dict(color=COLORS['text_secondary'], size=12)),
            gridcolor='rgba(148,163,184,0.25)',
            linecolor=COLORS['border'],
            linewidth=1,
            tickfont=dict(color=COLORS['text_secondary'], size=11),
            zeroline=False
        ),
        plot_bgcolor=COLORS['surface'],
        paper_bgcolor=COLORS['background'],
        showlegend=False,
        margin=dict(l=65, r=30, t=60, b=50),
        height=350
    )
    
    return fig


def _detectar_algoritmo(pseudo: str):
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


def _obtener_casos_complejidad(algoritmo_id: str):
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


def _quicksort_seguimiento(arr):
    pasos = []

    def rec(subarr, nivel=0):
        if len(subarr) <= 1:
            pasos.append({
                "nivel": nivel,
                "subarreglo": subarr[:],
                "pivote": None,
                "menores": [],
                "iguales": subarr[:],
                "mayores": [],
                "nota": "Caso base"
            })
            return subarr
        pivote = subarr[-1]
        menores = [x for x in subarr[:-1] if x < pivote]
        iguales = [x for x in subarr if x == pivote]
        mayores = [x for x in subarr[:-1] if x > pivote]
        pasos.append({
            "nivel": nivel,
            "subarreglo": subarr[:],
            "pivote": pivote,
            "menores": menores,
            "iguales": iguales,
            "mayores": mayores,
            "nota": "Partición según CLRS: menores | pivote | mayores"
        })
        izquierda = rec(menores, nivel + 1)
        derecha = rec(mayores, nivel + 1)
        return izquierda + iguales + derecha

    res = rec(arr)
    return pasos, res


def _mergesort_seguimiento(arr):
    """Seguimiento paso a paso de Merge Sort."""
    pasos = []
    
    def merge(left, right, nivel):
        result = []
        i = j = 0
        comparaciones = []
        while i < len(left) and j < len(right):
            comparaciones.append(f"{left[i]} vs {right[j]}")
            if left[i] <= right[j]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        pasos.append({
            "fase": "Fusión",
            "nivel": nivel,
            "izquierda": left[:],
            "derecha": right[:],
            "resultado": result[:],
            "comparaciones": len(comparaciones),
            "nota": f"Merge: {comparaciones[:3]}{'...' if len(comparaciones) > 3 else ''}"
        })
        return result
    
    def rec(subarr, nivel=0):
        if len(subarr) <= 1:
            pasos.append({
                "fase": "Base",
                "nivel": nivel,
                "izquierda": subarr[:],
                "derecha": [],
                "resultado": subarr[:],
                "comparaciones": 0,
                "nota": "Caso base (1 elemento)"
            })
            return subarr
        
        mid = len(subarr) // 2
        pasos.append({
            "fase": "División",
            "nivel": nivel,
            "izquierda": subarr[:mid],
            "derecha": subarr[mid:],
            "resultado": [],
            "comparaciones": 0,
            "nota": f"Dividir en posición {mid}"
        })
        
        left = rec(subarr[:mid], nivel + 1)
        right = rec(subarr[mid:], nivel + 1)
        return merge(left, right, nivel)
    
    res = rec(arr)
    return pasos, res


def _bubblesort_seguimiento(arr):
    """Seguimiento paso a paso de Bubble Sort."""
    pasos = []
    arr = arr[:]
    n = len(arr)
    
    for i in range(n):
        intercambios_pasada = 0
        for j in range(0, n - i - 1):
            comparacion = f"{arr[j]} > {arr[j+1]}"
            intercambio = arr[j] > arr[j + 1]
            if intercambio:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                intercambios_pasada += 1
            pasos.append({
                "pasada": i + 1,
                "comparacion": f"pos[{j}] vs pos[{j+1}]",
                "valores": comparacion,
                "intercambio": "Sí" if intercambio else "No",
                "arreglo": arr[:],
                "elemento_fijo": n - i - 1 if j == n - i - 2 else None
            })
        if intercambios_pasada == 0:
            break
    
    return pasos, arr


def _insertionsort_seguimiento(arr):
    """Seguimiento paso a paso de Insertion Sort."""
    pasos = []
    arr = arr[:]
    
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        comparaciones = 0
        desplazamientos = 0
        pos_original = i
        
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            comparaciones += 1
            desplazamientos += 1
            j -= 1
        
        if j >= 0:
            comparaciones += 1  # última comparación que falló
        
        arr[j + 1] = key
        pos_final = j + 1
        
        pasos.append({
            "iteracion": i,
            "elemento": key,
            "pos_original": pos_original,
            "pos_final": pos_final,
            "comparaciones": comparaciones,
            "desplazamientos": desplazamientos,
            "arreglo": arr[:],
            "parte_ordenada": i + 1
        })
    
    return pasos, arr


def _selectionsort_seguimiento(arr):
    """Seguimiento paso a paso de Selection Sort."""
    pasos = []
    arr = arr[:]
    n = len(arr)
    
    for i in range(n - 1):
        min_idx = i
        comparaciones = 0
        
        for j in range(i + 1, n):
            comparaciones += 1
            if arr[j] < arr[min_idx]:
                min_idx = j
        
        intercambio = min_idx != i
        if intercambio:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
        
        pasos.append({
            "iteracion": i + 1,
            "buscando_en": f"[{i}..{n-1}]",
            "minimo_encontrado": arr[i],  # ya intercambiado
            "pos_minimo": min_idx,
            "intercambio": f"pos[{i}] ↔ pos[{min_idx}]" if intercambio else "No necesario",
            "comparaciones": comparaciones,
            "arreglo": arr[:],
            "parte_ordenada": i + 1
        })
    
    return pasos, arr


def _busqueda_binaria_seguimiento(arr, objetivo):
    """Seguimiento paso a paso de Búsqueda Binaria."""
    pasos = []
    arr_ordenado = sorted(arr)
    bajo, alto = 0, len(arr_ordenado) - 1
    encontrado = False
    
    while bajo <= alto:
        medio = (bajo + alto) // 2
        valor_medio = arr_ordenado[medio]
        
        if valor_medio == objetivo:
            decision = "¡Encontrado!"
            encontrado = True
            nuevo_bajo, nuevo_alto = bajo, alto
        elif valor_medio < objetivo:
            decision = f"{valor_medio} < {objetivo} → buscar derecha"
            nuevo_bajo, nuevo_alto = medio + 1, alto
        else:
            decision = f"{valor_medio} > {objetivo} → buscar izquierda"
            nuevo_bajo, nuevo_alto = bajo, medio - 1
        
        pasos.append({
            "iteracion": len(pasos) + 1,
            "bajo": bajo,
            "alto": alto,
            "medio": medio,
            "valor_medio": valor_medio,
            "objetivo": objetivo,
            "decision": decision,
            "rango_busqueda": f"[{bajo}..{alto}]",
            "elementos_restantes": alto - bajo + 1
        })
        
        if encontrado:
            break
        bajo, alto = nuevo_bajo, nuevo_alto
    
    return pasos, encontrado, arr_ordenado


def _fibonacci_dp_seguimiento(n):
    """Seguimiento paso a paso de Fibonacci con Programación Dinámica."""
    pasos = []
    if n <= 0:
        return pasos, 0
    
    dp = [0] * (n + 1)
    dp[0] = 0
    if n >= 1:
        dp[1] = 1
    
    pasos.append({
        "paso": 0,
        "i": 0,
        "calculo": "F(0) = 0",
        "dp_actual": dp[:2] if n >= 1 else dp[:1],
        "tipo": "Caso base"
    })
    
    if n >= 1:
        pasos.append({
            "paso": 1,
            "i": 1,
            "calculo": "F(1) = 1",
            "dp_actual": dp[:2],
            "tipo": "Caso base"
        })
    
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
        pasos.append({
            "paso": i,
            "i": i,
            "calculo": f"F({i}) = F({i-1}) + F({i-2}) = {dp[i-1]} + {dp[i-2]} = {dp[i]}",
            "dp_actual": dp[:i+1],
            "tipo": "Cálculo"
        })
    
    return pasos, dp[n]


def _bfs_seguimiento(grafo_txt, inicio):
    """Seguimiento paso a paso de BFS."""
    # Parsear grafo: "A-B, A-C, B-D" -> adjacency list
    adj = {}
    for edge in grafo_txt.split(','):
        edge = edge.strip()
        if '-' in edge:
            parts = edge.split('-')
            if len(parts) == 2:
                a, b = parts[0].strip(), parts[1].strip()
                adj.setdefault(a, []).append(b)
                adj.setdefault(b, []).append(a)
    
    if not adj or inicio not in adj:
        return [], []
    
    pasos = []
    visitados = set()
    cola = [inicio]
    orden_visita = []
    
    while cola:
        nodo = cola.pop(0)
        if nodo in visitados:
            continue
        
        visitados.add(nodo)
        orden_visita.append(nodo)
        vecinos = [v for v in adj.get(nodo, []) if v not in visitados]
        cola.extend([v for v in vecinos if v not in cola])
        
        pasos.append({
            "paso": len(pasos) + 1,
            "nodo_actual": nodo,
            "vecinos": adj.get(nodo, []),
            "agregados_cola": vecinos,
            "cola": cola[:],
            "visitados": list(visitados),
            "orden": orden_visita[:]
        })
    
    return pasos, orden_visita


def _dfs_seguimiento(grafo_txt, inicio):
    """Seguimiento paso a paso de DFS."""
    adj = {}
    for edge in grafo_txt.split(','):
        edge = edge.strip()
        if '-' in edge:
            parts = edge.split('-')
            if len(parts) == 2:
                a, b = parts[0].strip(), parts[1].strip()
                adj.setdefault(a, []).append(b)
                adj.setdefault(b, []).append(a)
    
    if not adj or inicio not in adj:
        return [], []
    
    pasos = []
    visitados = set()
    pila = [inicio]
    orden_visita = []
    
    while pila:
        nodo = pila.pop()
        if nodo in visitados:
            continue
        
        visitados.add(nodo)
        orden_visita.append(nodo)
        vecinos = [v for v in reversed(adj.get(nodo, [])) if v not in visitados]
        pila.extend(vecinos)
        
        pasos.append({
            "paso": len(pasos) + 1,
            "nodo_actual": nodo,
            "vecinos": adj.get(nodo, []),
            "agregados_pila": vecinos,
            "pila": pila[:],
            "visitados": list(visitados),
            "orden": orden_visita[:]
        })
    
    return pasos, orden_visita


def _lineas_ensamblaje_seguimiento(n_estaciones=4):
    """
    Genera seguimiento visual del problema de líneas de ensamblaje.
    Retorna: pasos, tabla_dp, ruta_optima, grafo_dot
    """
    import random
    random.seed(42)  # Para reproducibilidad
    
    # Datos de ejemplo (tiempos)
    a = [[random.randint(3, 10) for _ in range(n_estaciones)] for _ in range(2)]  # Tiempos estación
    t = [[random.randint(1, 4) for _ in range(n_estaciones - 1)] for _ in range(2)]  # Tiempos transferencia
    e = [random.randint(2, 5), random.randint(2, 5)]  # Entrada
    x = [random.randint(2, 5), random.randint(2, 5)]  # Salida
    
    # DP
    f = [[0] * n_estaciones for _ in range(2)]
    l = [[0] * n_estaciones for _ in range(2)]
    
    # Casos base
    f[0][0] = e[0] + a[0][0]
    f[1][0] = e[1] + a[1][0]
    
    pasos = [{
        "paso": 1,
        "descripcion": "Inicialización: entrar a primera estación",
        "f1": f[0][0],
        "f2": f[1][0],
        "decision_1": f"e₁ + a₁₁ = {e[0]} + {a[0][0]} = {f[0][0]}",
        "decision_2": f"e₂ + a₂₁ = {e[1]} + {a[1][0]} = {f[1][0]}"
    }]
    
    # Llenar tabla
    for j in range(1, n_estaciones):
        # Línea 1
        stay1 = f[0][j-1] + a[0][j]
        cross1 = f[1][j-1] + t[1][j-1] + a[0][j]
        if stay1 <= cross1:
            f[0][j] = stay1
            l[0][j] = 0
            dec1 = f"Quedarse: f₁[{j}] + a₁[{j+1}] = {f[0][j-1]} + {a[0][j]} = {stay1} ✓"
        else:
            f[0][j] = cross1
            l[0][j] = 1
            dec1 = f"Cruzar: f₂[{j}] + t₂[{j}] + a₁[{j+1}] = {f[1][j-1]} + {t[1][j-1]} + {a[0][j]} = {cross1} ✓"
        
        # Línea 2
        stay2 = f[1][j-1] + a[1][j]
        cross2 = f[0][j-1] + t[0][j-1] + a[1][j]
        if stay2 <= cross2:
            f[1][j] = stay2
            l[1][j] = 1
            dec2 = f"Quedarse: f₂[{j}] + a₂[{j+1}] = {f[1][j-1]} + {a[1][j]} = {stay2} ✓"
        else:
            f[1][j] = cross2
            l[1][j] = 0
            dec2 = f"Cruzar: f₁[{j}] + t₁[{j}] + a₂[{j+1}] = {f[0][j-1]} + {t[0][j-1]} + {a[1][j]} = {cross2} ✓"
        
        pasos.append({
            "paso": j + 1,
            "descripcion": f"Estación {j + 1}",
            "f1": f[0][j],
            "f2": f[1][j],
            "decision_1": dec1,
            "decision_2": dec2
        })
    
    # Resultado final
    if f[0][n_estaciones-1] + x[0] <= f[1][n_estaciones-1] + x[1]:
        f_star = f[0][n_estaciones-1] + x[0]
        l_star = 0
    else:
        f_star = f[1][n_estaciones-1] + x[1]
        l_star = 1
    
    # Reconstruir ruta óptima
    ruta = [l_star]
    for j in range(n_estaciones - 1, 0, -1):
        ruta.insert(0, l[ruta[0]][j])
    
    # Generar grafo DOT
    dot = ['digraph G {', '  rankdir=LR;', '  node [shape=box, style=filled];']
    dot.append('  subgraph cluster_entrada { label="Entrada"; style=dashed;')
    dot.append(f'    entrada [label="Inicio" fillcolor="#e0e0e0"];')
    dot.append('  }')
    
    # Nodos de estaciones
    for i in range(2):
        line_color = "#90cdf4" if i == 0 else "#fbd38d"
        dot.append(f'  subgraph cluster_linea{i+1} {{ label="Línea {i+1}"; style=rounded;')
        for j in range(n_estaciones):
            is_optimal = (ruta[j] == i)
            fillcolor = "#48bb78" if is_optimal else line_color
            penwidth = "3" if is_optimal else "1"
            dot.append(f'    L{i+1}S{j+1} [label="S{j+1}\\na={a[i][j]}\\nf={f[i][j]}" fillcolor="{fillcolor}" penwidth="{penwidth}"];')
        dot.append('  }')
    
    dot.append('  subgraph cluster_salida { label="Salida"; style=dashed;')
    dot.append(f'    salida [label="Fin\\nTotal={f_star}" fillcolor="#48bb78"];')
    dot.append('  }')
    
    # Aristas de entrada
    dot.append(f'  entrada -> L1S1 [label="e₁={e[0]}"];')
    dot.append(f'  entrada -> L2S1 [label="e₂={e[1]}"];')
    
    # Aristas entre estaciones y transferencias
    for j in range(n_estaciones - 1):
        # Quedarse en línea 1
        is_opt = (ruta[j] == 0 and ruta[j+1] == 0)
        color = "#48bb78" if is_opt else "#a0aec0"
        penwidth = "3" if is_opt else "1"
        dot.append(f'  L1S{j+1} -> L1S{j+2} [color="{color}" penwidth="{penwidth}"];')
        
        # Quedarse en línea 2
        is_opt = (ruta[j] == 1 and ruta[j+1] == 1)
        color = "#48bb78" if is_opt else "#a0aec0"
        penwidth = "3" if is_opt else "1"
        dot.append(f'  L2S{j+1} -> L2S{j+2} [color="{color}" penwidth="{penwidth}"];')
        
        # Cruzar de 1 a 2
        is_opt = (ruta[j] == 0 and ruta[j+1] == 1)
        color = "#48bb78" if is_opt else "#cbd5e0"
        penwidth = "3" if is_opt else "1"
        style = "solid" if is_opt else "dashed"
        dot.append(f'  L1S{j+1} -> L2S{j+2} [label="t={t[0][j]}" style="{style}" color="{color}" penwidth="{penwidth}"];')
        
        # Cruzar de 2 a 1
        is_opt = (ruta[j] == 1 and ruta[j+1] == 0)
        color = "#48bb78" if is_opt else "#cbd5e0"
        penwidth = "3" if is_opt else "1"
        style = "solid" if is_opt else "dashed"
        dot.append(f'  L2S{j+1} -> L1S{j+2} [label="t={t[1][j]}" style="{style}" color="{color}" penwidth="{penwidth}"];')
    
    # Aristas de salida
    is_opt1 = (l_star == 0)
    is_opt2 = (l_star == 1)
    dot.append(f'  L1S{n_estaciones} -> salida [label="x₁={x[0]}" color="{"#48bb78" if is_opt1 else "#a0aec0"}" penwidth="{"3" if is_opt1 else "1"}"];')
    dot.append(f'  L2S{n_estaciones} -> salida [label="x₂={x[1]}" color="{"#48bb78" if is_opt2 else "#a0aec0"}" penwidth="{"3" if is_opt2 else "1"}"];')
    
    dot.append('}')
    
    # Tabla DP
    tabla_dp = {
        "a": a,
        "t": t,
        "e": e,
        "x": x,
        "f": f,
        "l": l,
        "f_star": f_star,
        "l_star": l_star
    }
    
    ruta_texto = [f"L{r+1}S{j+1}" for j, r in enumerate(ruta)]
    
    return pasos, tabla_dp, ruta_texto, '\n'.join(dot)


def _lcs_seguimiento(s1, s2):
    """
    Seguimiento del algoritmo LCS (Longest Common Subsequence).
    Retorna: tabla_dp, pasos, subsecuencia, grafo_dot
    """
    m, n = len(s1), len(s2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    pasos = []
    
    # Llenar tabla DP
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if s1[i-1] == s2[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
                pasos.append({
                    "i": i, "j": j,
                    "char1": s1[i-1], "char2": s2[j-1],
                    "match": True,
                    "valor": dp[i][j],
                    "descripcion": f"'{s1[i-1]}' = '{s2[j-1]}' → diagonal + 1 = {dp[i][j]}"
                })
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
                pasos.append({
                    "i": i, "j": j,
                    "char1": s1[i-1], "char2": s2[j-1],
                    "match": False,
                    "valor": dp[i][j],
                    "descripcion": f"'{s1[i-1]}' ≠ '{s2[j-1]}' → max(↑{dp[i-1][j]}, ←{dp[i][j-1]}) = {dp[i][j]}"
                })
    
    # Reconstruir LCS
    lcs = []
    i, j = m, n
    camino = [(i, j)]
    while i > 0 and j > 0:
        if s1[i-1] == s2[j-1]:
            lcs.append(s1[i-1])
            i -= 1
            j -= 1
        elif dp[i-1][j] > dp[i][j-1]:
            i -= 1
        else:
            j -= 1
        camino.append((i, j))
    lcs.reverse()
    
    return dp, pasos, ''.join(lcs), camino


def _dijkstra_seguimiento(grafo_txt, inicio):
    """
    Seguimiento paso a paso de Dijkstra con visualización.
    grafo_txt formato: "A-B:4, A-C:2, B-C:1, ..."
    """
    import heapq
    
    # Parsear grafo con pesos
    adj = {}
    edges = []
    for edge in grafo_txt.split(','):
        edge = edge.strip()
        if ':' in edge and '-' in edge:
            parts = edge.split(':')
            weight = int(parts[1].strip())
            nodes = parts[0].split('-')
            if len(nodes) == 2:
                a, b = nodes[0].strip(), nodes[1].strip()
                adj.setdefault(a, []).append((b, weight))
                adj.setdefault(b, []).append((a, weight))
                edges.append((a, b, weight))
    
    if not adj or inicio not in adj:
        return [], {}, [], ""
    
    # Dijkstra
    dist = {v: float('inf') for v in adj}
    dist[inicio] = 0
    prev = {v: None for v in adj}
    visitados = set()
    pq = [(0, inicio)]
    
    pasos = []
    
    while pq:
        d, u = heapq.heappop(pq)
        if u in visitados:
            continue
        visitados.add(u)
        
        paso = {
            "paso": len(pasos) + 1,
            "nodo": u,
            "distancia": d,
            "visitados": list(visitados),
            "distancias": dict(dist),
            "actualizaciones": []
        }
        
        for v, w in adj[u]:
            if v not in visitados:
                nueva_dist = d + w
                if nueva_dist < dist[v]:
                    old_dist = dist[v]
                    dist[v] = nueva_dist
                    prev[v] = u
                    heapq.heappush(pq, (nueva_dist, v))
                    paso["actualizaciones"].append({
                        "nodo": v,
                        "dist_anterior": old_dist if old_dist != float('inf') else "∞",
                        "dist_nueva": nueva_dist,
                        "via": u
                    })
        
        pasos.append(paso)
    
    # Generar DOT con caminos mínimos
    dot = ['digraph G {', '  rankdir=LR;', '  node [shape=circle, style=filled];']
    
    # Nodos con distancias
    for v in adj:
        d_str = str(dist[v]) if dist[v] != float('inf') else "∞"
        fillcolor = "#48bb78" if v == inicio else "#90cdf4"
        dot.append(f'  {v} [label="{v}\\nd={d_str}" fillcolor="{fillcolor}"];')
    
    # Aristas - resaltar caminos mínimos
    added_edges = set()
    for a, b, w in edges:
        if (a, b) in added_edges or (b, a) in added_edges:
            continue
        added_edges.add((a, b))
        
        is_shortest = (prev.get(b) == a) or (prev.get(a) == b)
        color = "#48bb78" if is_shortest else "#a0aec0"
        penwidth = "3" if is_shortest else "1"
        dot.append(f'  {a} -> {b} [label="{w}" dir="none" color="{color}" penwidth="{penwidth}"];')
    
    dot.append('}')
    
    return pasos, dist, prev, '\n'.join(dot)


def _matriz_encadenada_seguimiento(dims):
    """
    Seguimiento de multiplicación de matrices encadenadas.
    dims: lista de dimensiones [p0, p1, p2, ..., pn] para matrices A1(p0xp1), A2(p1xp2), ...
    """
    n = len(dims) - 1  # número de matrices
    m = [[0] * n for _ in range(n)]  # costos mínimos
    s = [[0] * n for _ in range(n)]  # puntos de división óptimos
    
    pasos = []
    
    # Longitud de cadena de 2 a n
    for length in range(2, n + 1):
        for i in range(n - length + 1):
            j = i + length - 1
            m[i][j] = float('inf')
            
            mejor_k = i
            for k in range(i, j):
                costo = m[i][k] + m[k+1][j] + dims[i] * dims[k+1] * dims[j+1]
                if costo < m[i][j]:
                    m[i][j] = costo
                    s[i][j] = k
                    mejor_k = k
            
            pasos.append({
                "longitud": length,
                "i": i + 1, "j": j + 1,
                "costo": m[i][j],
                "k_optimo": mejor_k + 1,
                "descripcion": f"M[{i+1},{j+1}] = {m[i][j]} (dividir en k={mejor_k+1})"
            })
    
    # Reconstruir paréntesis óptimos
    def parentizar(i, j):
        if i == j:
            return f"A{i+1}"
        else:
            k = s[i][j]
            return f"({parentizar(i, k)} × {parentizar(k+1, j)})"
    
    orden_optimo = parentizar(0, n - 1)
    
    return m, s, pasos, orden_optimo


def _mochila_seguimiento(pesos, valores, capacidad):
    """
    Seguimiento del problema de la mochila 0/1.
    """
    n = len(pesos)
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]
    
    pasos = []
    
    for i in range(1, n + 1):
        for w in range(capacidad + 1):
            if pesos[i-1] <= w:
                sin_item = dp[i-1][w]
                con_item = dp[i-1][w - pesos[i-1]] + valores[i-1]
                if con_item > sin_item:
                    dp[i][w] = con_item
                    decision = f"Incluir item {i} (peso={pesos[i-1]}, valor={valores[i-1]})"
                else:
                    dp[i][w] = sin_item
                    decision = f"No incluir item {i}"
            else:
                dp[i][w] = dp[i-1][w]
                decision = f"Item {i} no cabe (peso={pesos[i-1]} > {w})"
            
            if w == capacidad:  # Solo guardar pasos relevantes
                pasos.append({
                    "item": i,
                    "peso": pesos[i-1],
                    "valor": valores[i-1],
                    "capacidad": w,
                    "dp_valor": dp[i][w],
                    "decision": decision
                })
    
    # Reconstruir solución
    items_seleccionados = []
    w = capacidad
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            items_seleccionados.append(i)
            w -= pesos[i-1]
    items_seleccionados.reverse()
    
    return dp, pasos, items_seleccionados, dp[n][capacidad]


def _generar_grafo_bfs_dfs(grafo_txt, orden_visita, tipo="bfs"):
    """Genera DOT para visualizar BFS o DFS con orden de visita."""
    adj = {}
    edges = []
    for edge in grafo_txt.split(','):
        edge = edge.strip()
        if '-' in edge:
            parts = edge.split('-')
            if len(parts) == 2:
                a, b = parts[0].strip(), parts[1].strip()
                adj.setdefault(a, []).append(b)
                adj.setdefault(b, []).append(a)
                if (a, b) not in edges and (b, a) not in edges:
                    edges.append((a, b))
    
    if not orden_visita:
        return ""
    
    dot = ['digraph G {', '  rankdir=TB;', '  node [shape=circle, style=filled];']
    
    # Colores por orden de visita
    colores = ["#48bb78", "#38a169", "#2f855a", "#276749", "#22543d"]
    
    for i, nodo in enumerate(orden_visita):
        color = colores[min(i, len(colores) - 1)]
        dot.append(f'  {nodo} [label="{nodo}\\n#{i+1}" fillcolor="{color}" fontcolor="white"];')
    
    # Nodos no visitados
    for nodo in adj:
        if nodo not in orden_visita:
            dot.append(f'  {nodo} [label="{nodo}" fillcolor="#e2e8f0"];')
    
    # Aristas del árbol de recorrido
    aristas_arbol = set()
    for i, nodo in enumerate(orden_visita[1:], 1):
        # Encontrar padre en el recorrido
        for j in range(i - 1, -1, -1):
            padre = orden_visita[j]
            if nodo in adj.get(padre, []):
                aristas_arbol.add((padre, nodo))
                break
    
    for a, b in edges:
        if (a, b) in aristas_arbol or (b, a) in aristas_arbol:
            dot.append(f'  {a} -> {b} [dir="none" color="#48bb78" penwidth="3"];')
        else:
            dot.append(f'  {a} -> {b} [dir="none" color="#cbd5e0" style="dashed"];')
    
    dot.append('}')
    return '\n'.join(dot)


# Información de casos de complejidad para algoritmos de ordenamiento
COMPLEJIDAD_ORDENAMIENTO = {
    "quicksort": {
        "nombre": "QuickSort",
        "mejor": "O(n log n)",
        "mejor_desc": "Pivote siempre divide el arreglo a la mitad",
        "promedio": "O(n log n)",
        "promedio_desc": "Caso típico con datos aleatorios",
        "peor": "O(n²)",
        "peor_desc": "Arreglo ya ordenado o inversamente ordenado (pivote extremo)",
        "espacio": "O(log n)",
        "estable": "No"
    },
    "mergesort": {
        "nombre": "Merge Sort",
        "mejor": "O(n log n)",
        "mejor_desc": "Siempre divide y fusiona",
        "promedio": "O(n log n)",
        "promedio_desc": "División perfecta siempre",
        "peor": "O(n log n)",
        "peor_desc": "Mismo comportamiento en todos los casos",
        "espacio": "O(n)",
        "estable": "Sí"
    },
    "burbuja": {
        "nombre": "Bubble Sort",
        "mejor": "O(n)",
        "mejor_desc": "Arreglo ya ordenado (con optimización)",
        "promedio": "O(n²)",
        "promedio_desc": "Caso típico",
        "peor": "O(n²)",
        "peor_desc": "Arreglo inversamente ordenado",
        "espacio": "O(1)",
        "estable": "Sí"
    },
    "insercion": {
        "nombre": "Insertion Sort",
        "mejor": "O(n)",
        "mejor_desc": "Arreglo ya ordenado",
        "promedio": "O(n²)",
        "promedio_desc": "Caso típico",
        "peor": "O(n²)",
        "peor_desc": "Arreglo inversamente ordenado",
        "espacio": "O(1)",
        "estable": "Sí"
    },
    "seleccion": {
        "nombre": "Selection Sort",
        "mejor": "O(n²)",
        "mejor_desc": "Siempre busca el mínimo en todo el subarreglo",
        "promedio": "O(n²)",
        "promedio_desc": "Mismo comportamiento siempre",
        "peor": "O(n²)",
        "peor_desc": "Mismo comportamiento siempre",
        "espacio": "O(1)",
        "estable": "No"
    },
    "heapsort": {
        "nombre": "Heap Sort",
        "mejor": "O(n log n)",
        "mejor_desc": "Construcción y extracción del heap",
        "promedio": "O(n log n)",
        "promedio_desc": "Comportamiento consistente",
        "peor": "O(n log n)",
        "peor_desc": "Mismo en todos los casos",
        "espacio": "O(1)",
        "estable": "No"
    }
}


def main():
    st.set_page_config(
        page_title="Analizador de Complejidades",
        page_icon="🔬",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    # Estado persistente (no se reinicia al mover sliders/inputs)
    if 'analyzed' not in st.session_state:
        st.session_state.analyzed = False
    if 'input_text' not in st.session_state:
        st.session_state.input_text = ""
    if 'arr_val' not in st.session_state:
        st.session_state.arr_val = "5,3,8,1,9"
    if 'n_val' not in st.session_state:
        st.session_state.n_val = 5
    if 'last_example' not in st.session_state:
        st.session_state.last_example = None
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'chat_input_key' not in st.session_state:
        st.session_state.chat_input_key = 0
    
    # CSS accesible con paleta profesional (alto contraste WCAG AA)
    st.markdown(f"""
    <style>
        html, body, .main {{ background: {COLORS['background']}; color: {COLORS['text_primary']}; }}
        .header {{
            background: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            padding: 1.4rem 1.8rem;
            border-radius: 14px;
            margin-bottom: 1.2rem;
        }}
        .header h1 {{ margin:0; font-size:1.8rem; color:{COLORS['primary']}; font-weight:700; }}
        .header p {{ margin:0.4rem 0 0; color:{COLORS['text_secondary']}; font-size:0.9rem; }}

        /* Tarjeta de complejidad */
        .complexity-card {{
            background:{COLORS['surface']};
            border:1px solid {COLORS['border']};
            border-top:4px solid var(--border-accent);
            padding:1.1rem 1.1rem 0.9rem;
            border-radius:12px;
            position:relative;
            transition:background .25s, transform .25s;
        }}
        .complexity-card:hover {{ transform:translateY(-4px); }}
        .complexity-label {{ font-size:0.7rem; letter-spacing:1px; text-transform:uppercase; color:{COLORS['text_secondary']}; font-weight:600; }}
        .complexity-value {{ font-size:1.55rem; font-weight:700; margin:.35rem 0 .25rem; color:{COLORS['text_primary']}; }}
        .complexity-desc {{ font-size:0.72rem; color:{COLORS['text_secondary']}; }}
        .complexity-chip {{
            position:absolute; top:-10px; right:12px; background:{COLORS['primary']};
            color:#0E1117; font-size:0.65rem; font-weight:700; padding:4px 10px; border-radius:20px;
            border:1px solid {COLORS['border']};
        }}

        /* Banners */
        .info-banner {{
            background:{COLORS['surface']};
            border-left:4px solid {COLORS['primary']};
            padding:0.9rem 1.1rem; border-radius:0 10px 10px 0; font-size:0.85rem;
            color:{COLORS['text_primary']};
        }}

        /* Botones Streamlit */
        .stButton > button {{
            background:{COLORS['primary']}; color:#0E1117; font-weight:700; border:1px solid {COLORS['border']};
            padding:0.65rem 1.3rem; border-radius:8px; font-size:0.95rem;
            transition:background .25s, box-shadow .25s;
        }}
        .stButton > button:hover {{ background:{COLORS['success']}; box-shadow:0 0 0 3px rgba(0,212,170,0.25); }}
        .stButton > button:focus-visible {{ outline:3px solid {COLORS['secondary']}; outline-offset:2px; }}

        /* Inputs */
        textarea, input, select {{ background:{COLORS['surface']} !important; color:{COLORS['text_primary']} !important; border:1px solid {COLORS['border']} !important; }}
        textarea:focus, input:focus, select:focus {{ outline:2px solid {COLORS['primary']}; }}

        /* (Tabla genérica desactivada removida para evitar conflictos con f-string) */

        /* Badges reutilizables */
        .badge {{ display:inline-block; padding:4px 10px; border-radius:999px; font-size:0.65rem; font-weight:600; border:1px solid {COLORS['border']}; margin:2px; background:{COLORS['surface']}; color:{COLORS['text_secondary']}; }}

        /* Guía inicial */
        .guide-box {{
            text-align:center; padding:2.5rem 2rem; background:{COLORS['surface']}; border:2px dashed {COLORS['border']};
            border-radius:14px; color:{COLORS['text_secondary']};
        }}
        .guide-box h3 {{ color:{COLORS['text_primary']}; margin-top:0; }}

        /* Marco directo aplicado al contenedor de Plotly (Streamlit genera .stPlotlyChart) */
        .stPlotlyChart {{
            background:{COLORS['surface']};
            border:1px solid {COLORS['border']};
            border-radius:14px;
            padding:0.6rem 0.75rem 0.2rem;
            box-sizing:border-box;
        }}
        /* Asegurar altura cuadrada para figuras específicas mediante data-title atributo inyectado */
        .stPlotlyChart [data-testid="stPlotlyChart"], .stPlotlyChart iframe {{
            height:400px !important;
        }}
        .chart-frame h4 {{
            margin:0 0 0.4rem; font-size:0.85rem; font-weight:600; letter-spacing:.5px; color:{COLORS['text_secondary']};
        }}
        /* Tablas simples con anchos fijos */
        .trace-table {{
            width:100%;
            border-collapse:collapse;
            background:{COLORS['surface']};
            border:1px solid {COLORS['border']};
            border-radius:10px;
            overflow:hidden;
            font-size:.78rem;
            margin-bottom:.8rem;
        }}
        .trace-table th {{
            background:{COLORS['secondary']};
            color:#FAFAFA;
            font-weight:600;
            text-transform:uppercase;
            font-size:.68rem;
            letter-spacing:.4px;
            padding:.65rem .8rem;
            text-align:left;
            border-bottom:2px solid {COLORS['border']};
        }}
        .trace-table td {{
            padding:.6rem .8rem;
            border-bottom:1px solid {COLORS['border']};
            vertical-align:middle;
        }}
        .trace-table tr:nth-child(even) {{ background:#121721; }}
        .trace-table tr:nth-child(odd) {{ background:#161B23; }}
        .trace-table tr:hover {{ background:#1E2530; }}
        .trace-table .c-paso {{ width:50px; text-align:center; color:{COLORS['primary']}; font-weight:700; }}
        .trace-table .c-linea {{ width:55px; text-align:center; color:{COLORS['text_secondary']}; }}
        .trace-table .c-op {{ color:{COLORS['text_primary']}; font-family:'Consolas',monospace; font-size:.72rem; }}
        .trace-table .c-vars {{ color:{COLORS['success']}; font-family:'Consolas',monospace; font-size:.72rem; }}
        .trace-table .c-costo {{ width:75px; text-align:right; color:#f59e0b; font-weight:600; }}
        /* QuickSort */
        .trace-table .c-nivel {{ width:50px; text-align:center; }}
        .trace-table .c-subarr {{ color:{COLORS['text_primary']}; font-family:'Consolas',monospace; font-size:.70rem; }}
        .trace-table .c-pivot {{ width:55px; text-align:center; color:#f59e0b; font-weight:600; }}
        .trace-table .c-men {{ color:{COLORS['success']}; font-family:'Consolas',monospace; font-size:.70rem; }}
        .trace-table .c-eq {{ width:50px; text-align:center; color:{COLORS['text_secondary']}; font-family:'Consolas',monospace; }}
        .trace-table .c-may {{ color:{COLORS['danger']}; font-family:'Consolas',monospace; font-size:.70rem; }}
        .trace-table .c-nota {{ color:{COLORS['text_primary']}; font-size:.72rem; }}
        .table-wrapper {{ overflow-x:auto; margin-bottom:.8rem; }}
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="header" role="banner">
        <h1>🔬 Analizador de Complejidades Algorítmicas</h1>
        <p>Universidad de Caldas • Ingeniería de Sistemas • Análisis y Diseño de Algoritmos</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("## ⚙️ Configuración")
        
        st.markdown("#### 🔬 Técnica de Análisis")
        tecnica_analisis = st.selectbox(
            "Técnica",
            [
                "🤖 Automático",
                "📐 Teorema Maestro",
                "🔄 Método de Sustitución", 
                "🌳 Árbol de Recursión",
                "📊 Conteo de Operaciones",
                "🔗 Análisis de Grafos",
                "💾 Programación Dinámica"
            ],
            label_visibility="collapsed",
            help="Selecciona la técnica de análisis a aplicar"
        )
        
        st.markdown("---")
        st.markdown("#### 🤖 Modelo de IA")
        modelos = ["📊 Análisis Local"]
        if GEMINI_AVAILABLE:
            modelos.insert(0, "✨ Google Gemini")
        llm_model = st.selectbox("Modelo", modelos, label_visibility="collapsed")
        
        llm_api_key = ""
        if llm_model == "✨ Google Gemini":
            # Leer API key únicamente de .env (no se muestra en la UI por seguridad)
            llm_api_key = os.getenv("GEMINI_API_KEY", "")
            if llm_api_key:
                st.success("✅ API Key configurada desde `.env`")
            else:
                st.warning("⚠️ Configura `GEMINI_API_KEY` en tu archivo `.env`")
                st.markdown("<small><a href='https://aistudio.google.com/app/apikey'>🔗 Obtener API Key gratis</a></small>", unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("#### 🎛️ Visualizaciones")
        mostrar_comparacion = st.checkbox("📈 Gráfico comparativo", True)
        mostrar_grafico = st.checkbox("📊 Gráfico individual", True)
        mostrar_traza = st.checkbox("📍 Traza de ejecución", True)
        mostrar_diagramas = st.checkbox("🔀 Diagramas DOT", True)
        validar_llm = st.checkbox("🤖 Validar con IA", False)
        
        st.markdown("---")
        st.markdown("#### 📚 Temas de Clase")
        
        # Categorías organizadas por temas del curso
        categorias = {
            "📐 Notaciones Asintóticas": {
                "Búsqueda Lineal - O(n)": {
                    "archivo": "tests/ejemplos/busqueda_lineal.txt",
                    "desc": "Ejemplo básico: recorre secuencialmente. Complejidad lineal O(n)."
                },
                "Búsqueda Binaria - O(log n)": {
                    "archivo": "tests/ejemplos/busqueda_binaria.txt",
                    "desc": "Divide a la mitad en cada paso. Complejidad logarítmica O(log n)."
                },
                "Factorial Iterativo - O(n)": {
                    "archivo": "tests/ejemplos/factorial_recursivo.txt",
                    "desc": "Ejemplo de análisis de complejidad lineal en recursión."
                },
            },
            "⚔️ Divide y Vencerás": {
                "Merge Sort - O(n log n)": {
                    "archivo": "tests/ejemplos/merge_sort.txt",
                    "desc": "Divide el arreglo, ordena recursivamente y fusiona. Clásico D&V."
                },
                "QuickSort - O(n log n)": {
                    "archivo": "tests/ejemplos/quicksort.txt",
                    "desc": "Particiona con pivote y ordena subarreglos. Muy eficiente en práctica."
                },
                "Potencia Rápida - O(log n)": {
                    "archivo": "tests/ejemplos/potencia_rapida.txt",
                    "desc": "Calcula base^exp dividiendo exponente a la mitad. Divide y vencerás."
                },
            },
            "🔄 Ecuaciones de Recurrencia": {
                "Fibonacci Recursivo - O(2ⁿ)": {
                    "archivo": "tests/ejemplos/fibonacci_recursivo.txt",
                    "desc": "T(n) = T(n-1) + T(n-2) + O(1). Ejemplo de recurrencia exponencial."
                },
                "Factorial Recursivo - O(n)": {
                    "archivo": "tests/ejemplos/factorial_recursivo.txt",
                    "desc": "T(n) = T(n-1) + O(1). Recurrencia lineal simple."
                },
                "Torres de Hanoi - O(2ⁿ)": {
                    "archivo": "tests/ejemplos/torres_hanoi.txt",
                    "desc": "T(n) = 2T(n-1) + O(1). Requiere 2ⁿ-1 movimientos."
                },
                "Merge Sort (Recurrencia) - O(n log n)": {
                    "archivo": "tests/ejemplos/merge_sort.txt",
                    "desc": "T(n) = 2T(n/2) + O(n). Teorema Maestro: caso 2."
                },
            },
            "💾 Programación Dinámica": {
                "Fibonacci con Memoización - O(n)": {
                    "archivo": "tests/ejemplos/fibonacci_dp.txt",
                    "desc": "Almacena resultados previos. Reduce de O(2ⁿ) a O(n)."
                },
                "Mochila 0/1 - O(n×W)": {
                    "archivo": "tests/ejemplos/mochila_01.txt",
                    "desc": "Maximiza valor con capacidad limitada. Subestructura óptima."
                },
                "LCS (Subsecuencia Común) - O(n×m)": {
                    "archivo": "tests/ejemplos/lcs.txt",
                    "desc": "Encuentra subsecuencia común más larga. Tabla 2D."
                },
                "Líneas de Ensamblaje - O(n)": {
                    "archivo": "tests/ejemplos/lineas_ensamblaje.txt",
                    "desc": "Minimiza tiempo de producción entre dos líneas de ensamblaje."
                },
                "Multiplicación Matriz Encadenada - O(n³)": {
                    "archivo": "tests/ejemplos/matriz_encadenada.txt",
                    "desc": "Minimiza multiplicaciones escalares. Paréntesis óptimo."
                },
            },
            "🎯 Algoritmos Voraces (Greedy)": {
                "Cambio de Monedas Voraz - O(n)": {
                    "archivo": "tests/ejemplos/monedas_voraz.txt",
                    "desc": "Elige moneda mayor posible. Funciona para sistemas canónicos."
                },
                "Mochila Fraccionaria - O(n log n)": {
                    "archivo": "tests/ejemplos/mochila_fraccionaria.txt",
                    "desc": "Permite fracciones de items. Ordena por valor/peso."
                },
                "Dijkstra - O((V+E) log V)": {
                    "archivo": "tests/ejemplos/dijkstra.txt",
                    "desc": "Camino más corto con selección greedy del nodo mínimo."
                },
            },
            "🔙 Backtracking": {
                "N-Reinas - O(n!)": {
                    "archivo": "tests/ejemplos/n_reinas.txt",
                    "desc": "Coloca n reinas sin que se ataquen. Retrocede si hay conflicto."
                },
                "N-Reinas Optimizado (Bits) - O(n!)": {
                    "archivo": "tests/ejemplos/n_reinas_optimizado.txt",
                    "desc": "Versión 3-5x más rápida usando manipulación de bits. Conflictos en O(1)."
                },
                "Suma de Subconjuntos - O(2ⁿ)": {
                    "archivo": "tests/ejemplos/suma_subconjuntos_bt.txt",
                    "desc": "Encuentra subconjuntos que sumen objetivo. Poda cuando excede."
                },
                "Coloreado de Grafos - O(mⁿ)": {
                    "archivo": "tests/ejemplos/coloreado_grafos.txt",
                    "desc": "Colorea grafo con k colores sin adyacentes iguales."
                },
            },
            "🌳 Branch & Bound": {
                "TSP (Viajante) - B&B": {
                    "archivo": "tests/ejemplos/tsp_branch_bound.txt",
                    "desc": "Ruta mínima visitando todas las ciudades. Poda por cota inferior."
                },
                "Asignación de Trabajos - B&B": {
                    "archivo": "tests/ejemplos/trabajos_branch_bound.txt",
                    "desc": "Maximiza ganancia con plazos. Poda por cota superior."
                },
                "Minimax Alfa-Beta - Juego": {
                    "archivo": "tests/ejemplos/minimax_alfa_beta.txt",
                    "desc": "Búsqueda adversaria con poda alfa-beta para reducir ramas exploradas."
                },
            },
            "🌐 Grafos (Complemento)": {
                "BFS - O(V+E)": {
                    "archivo": "tests/ejemplos/bfs.txt",
                    "desc": "Recorrido por niveles. Usado en caminos más cortos no ponderados."
                },
                "DFS - O(V+E)": {
                    "archivo": "tests/ejemplos/dfs.txt",
                    "desc": "Recorrido en profundidad. Base para topológico, componentes, etc."
                },
            },
            "🧩 Algoritmos Heurísticos y Aproximados": {
                "TSP Vecino Cercano - O(n²)": {
                    "archivo": "tests/ejemplos/tsp_vecino_cercano.txt",
                    "desc": "Heurística constructiva: elige siempre ciudad más cercana no visitada."
                },
                "A* (A Estrella) - O(E log V)": {
                    "archivo": "tests/ejemplos/a_estrella.txt",
                    "desc": "Búsqueda informada con heurística. Óptimo si h es admisible."
                },
                "Algoritmo Genético TSP - Metaheurística": {
                    "archivo": "tests/ejemplos/tsp_genetico.txt",
                    "desc": "Evolución de población con selección, cruce y mutación."
                },
                "Recocido Simulado TSP - Metaheurística": {
                    "archivo": "tests/ejemplos/recocido_simulado.txt",
                    "desc": "Inspirado en metalurgia. Acepta soluciones peores para escapar óptimos locales."
                },
                "Set Cover Greedy - O(log n) aprox": {
                    "archivo": "tests/ejemplos/set_cover_greedy.txt",
                    "desc": "Cobertura de conjuntos voraz. Factor de aproximación O(log n)."
                },
                "PTAS Mochila - (1-ε) OPT": {
                    "archivo": "tests/ejemplos/ptas_mochila.txt",
                    "desc": "Esquema de aproximación polinomial. Garantiza (1-ε) del óptimo."
                },
            },
        }
        
        # Selector de categoría
        categoria_sel = st.selectbox(
            "Categoría:",
            ["-- Seleccionar categoría --"] + list(categorias.keys()),
            key="cat_sel"
        )
        
        ejemplo_sel = "-- Seleccionar --"
        ejemplo_desc = ""
        ejemplo_archivo = ""
        
        if categoria_sel != "-- Seleccionar categoría --":
            algoritmos_cat = categorias[categoria_sel]
            ejemplo_sel = st.selectbox(
                "Algoritmo:",
                ["-- Seleccionar --"] + list(algoritmos_cat.keys()),
                key="algo_sel"
            )
            
            if ejemplo_sel != "-- Seleccionar --":
                ejemplo_archivo = algoritmos_cat[ejemplo_sel]["archivo"]
                ejemplo_desc = algoritmos_cat[ejemplo_sel]["desc"]
                
                # Mostrar descripción del algoritmo
                st.markdown(f"""
                <div style="background:{COLORS['surface']}; 
                            border-radius:8px; padding:0.75rem; margin:0.5rem 0;
                            border:1px solid {COLORS['border']}; border-left:3px solid {COLORS['primary']}; font-size:0.8rem; color:{COLORS['text_secondary']};">
                    <span style='color:{COLORS['primary']};font-weight:600;'>📖 Descripción:</span> {ejemplo_desc}
                </div>
                """, unsafe_allow_html=True)

                # Cargar ejemplo en el editor solo cuando cambia la selección
                if ejemplo_archivo and st.session_state.last_example != ejemplo_archivo:
                    contenido_ej = load_example(ejemplo_archivo) or f"// {ejemplo_sel} no encontrado"
                    st.session_state.input_text = contenido_ej
                    st.session_state.last_example = ejemplo_archivo
    
    # Main
    col_in, col_out = st.columns([1, 1])
    
    with col_in:
        st.markdown("### 📝 Entrada de Algoritmo")
        
        if not st.session_state.input_text:
            st.session_state.input_text = (
                """ALGORITMO sumar_hasta_n
ENTRADA: n (entero positivo)
SALIDA: suma de 1 a n

INICIO
    suma <- 0
    PARA i <- 1 HASTA n HACER
        suma <- suma + i
    FIN_PARA
    RETORNAR suma
FIN"""
            )

        entrada = st.text_area(
            "Código",
            key="input_text",
            value=st.session_state.input_text,
            height=320,
            placeholder="Escribe pseudocódigo...",
            label_visibility="collapsed"
        )
        
        c1, c2, c3 = st.columns([1, 2, 1])
        with c2:
            if st.button("🚀 Analizar Algoritmo", use_container_width=True):  # TODO: cambiar a width='stretch' cuando se actualice Streamlit
                st.session_state.analyzed = True
    
    with col_out:
        if st.session_state.get("analyzed") and st.session_state.input_text.strip():
            with st.spinner("🔄 Analizando..."):
                try:
                    # Procesar
                    gemini = None
                    if llm_model == "✨ Google Gemini" and llm_api_key:
                        try:
                            gemini = GeminiClient(llm_api_key)
                            if not any(k in entrada.upper() for k in ["ALGORITMO", "INICIO", "FIN"]):
                                pseudo = gemini.translate_to_pseudocode(entrada)
                                st.success("✅ Traducido con Gemini")
                            else:
                                pseudo = st.session_state.input_text
                        except:
                            parser = NaturalLanguageParser()
                            pseudo = parser.to_pseudocode(st.session_state.input_text)
                    else:
                        parser = NaturalLanguageParser()
                        pseudo = parser.to_pseudocode(st.session_state.input_text)
                    
                    with st.expander("📄 Pseudocódigo", expanded=False):
                        st.code(pseudo, language="pascal")
                    
                    # Mapeo de técnica seleccionada
                    tecnica_map = {
                        "🤖 Automático": None,
                        "📐 Teorema Maestro": "teorema_maestro",
                        "🔄 Método de Sustitución": "sustitucion",
                        "🌳 Árbol de Recursión": "arbol_recursion",
                        "📊 Conteo de Operaciones": "conteo",
                        "🔗 Análisis de Grafos": "grafos",
                        "💾 Programación Dinámica": "programacion_dinamica"
                    }
                    tecnica_forzada = tecnica_map.get(tecnica_analisis)
                    
                    # Análisis
                    analyzer = ComplexityAnalyzer()
                    comp = analyzer.analyze(pseudo, tecnica_forzada=tecnica_forzada)
                    
                    # Mostrar técnica usada
                    if tecnica_analisis != "🤖 Automático":
                        st.info(f"🔬 **Técnica aplicada:** {tecnica_analisis.split(' ', 1)[1]}")
                    # Problema detectado (en español)
                    det_id, det_nombre = _detectar_algoritmo(pseudo)
                    st.markdown(f'''<div class="info-banner">
                        🧩 <strong>Problema detectado:</strong> {det_nombre}
                    </div>''', unsafe_allow_html=True)
                    
                    st.markdown("### ⚡ Complejidad Computacional")
                    
                    o_style = get_complexity_style(comp.get("O", ""))
                    t_style = get_complexity_style(comp.get("Theta", ""))
                    w_style = get_complexity_style(comp.get("Omega", ""))
                    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown(f'''<div class="complexity-card" style="--border-accent:{o_style['border']};background:{o_style['bg']};" role="group" aria-label="Cota superior">
                            <div class="complexity-label">O (Cota Superior)</div>
                            <div class="complexity-value">{comp.get("O","?")}</div>
                            <div class="complexity-desc">{o_style['desc']}</div>
                            <span class="complexity-chip">Superior</span>
                        </div>''', unsafe_allow_html=True)
                    with c2:
                        st.markdown(f'''<div class="complexity-card" style="--border-accent:{t_style['border']};background:{t_style['bg']};" role="group" aria-label="Cota ajustada">
                            <div class="complexity-label">Θ (Cota Ajustada)</div>
                            <div class="complexity-value">{comp.get("Theta","?")}</div>
                            <div class="complexity-desc">{t_style['desc']}</div>
                            <span class="complexity-chip">Ajustada</span>
                        </div>''', unsafe_allow_html=True)
                    with c3:
                        st.markdown(f'''<div class="complexity-card" style="--border-accent:{w_style['border']};background:{w_style['bg']};" role="group" aria-label="Cota inferior">
                            <div class="complexity-label">Ω (Cota Inferior)</div>
                            <div class="complexity-value">{comp.get("Omega","?")}</div>
                            <div class="complexity-desc">{w_style['desc']}</div>
                            <span class="complexity-chip">Inferior</span>
                        </div>''', unsafe_allow_html=True)
                    
                    # Interpretación
                    st.markdown(f'''<div class="info-banner">
                        <strong>🎯 Interpretación:</strong> {comp.get('Cota_Fuerte', 'N/A')}
                    </div>''', unsafe_allow_html=True)
                    
                    # Casos de Complejidad (Mejor, Promedio, Peor)
                    alg_id_casos, alg_nombre_casos = _detectar_algoritmo(pseudo)
                    casos_info = _obtener_casos_complejidad(alg_id_casos)
                    
                    if casos_info:
                        st.markdown("### 📊 Análisis por Casos de Complejidad")
                        st.markdown(f"**Algoritmo detectado:** {alg_nombre_casos}")
                        
                        col_mejor, col_prom, col_peor = st.columns(3)
                        
                        mejor = casos_info["mejor"]
                        promedio = casos_info["promedio"]
                        peor = casos_info["peor"]
                        
                        with col_mejor:
                            st.markdown(f'''<div style="background: linear-gradient(135deg, #1a3d1a 0%, #0f2d0f 100%); 
                                        border: 2px solid #2d5a2d; border-radius: 12px; padding: 1rem; text-align: center;">
                                <div style="font-size: 2rem;">{mejor[2]}</div>
                                <div style="color: #4ade80; font-weight: 700; font-size: 0.9rem;">MEJOR CASO</div>
                                <div style="color: #86efac; font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0;">{mejor[0]}</div>
                                <div style="color: #a7f3d0; font-size: 0.75rem;">{mejor[1]}</div>
                            </div>''', unsafe_allow_html=True)
                        
                        with col_prom:
                            st.markdown(f'''<div style="background: linear-gradient(135deg, #3d3d1a 0%, #2d2d0f 100%); 
                                        border: 2px solid #5a5a2d; border-radius: 12px; padding: 1rem; text-align: center;">
                                <div style="font-size: 2rem;">{promedio[2]}</div>
                                <div style="color: #fbbf24; font-weight: 700; font-size: 0.9rem;">CASO PROMEDIO</div>
                                <div style="color: #fde68a; font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0;">{promedio[0]}</div>
                                <div style="color: #fef3c7; font-size: 0.75rem;">{promedio[1]}</div>
                            </div>''', unsafe_allow_html=True)
                        
                        with col_peor:
                            st.markdown(f'''<div style="background: linear-gradient(135deg, #3d1a1a 0%, #2d0f0f 100%); 
                                        border: 2px solid #5a2d2d; border-radius: 12px; padding: 1rem; text-align: center;">
                                <div style="font-size: 2rem;">{peor[2]}</div>
                                <div style="color: #f87171; font-weight: 700; font-size: 0.9rem;">PEOR CASO</div>
                                <div style="color: #fca5a5; font-size: 1.5rem; font-weight: 700; margin: 0.5rem 0;">{peor[0]}</div>
                                <div style="color: #fecaca; font-size: 0.75rem;">{peor[1]}</div>
                            </div>''', unsafe_allow_html=True)
                        
                        # Descripción del algoritmo
                        st.markdown(f'''<div style="background: {COLORS['surface']}; border-left: 4px solid {COLORS['primary']}; 
                                    padding: 1rem; margin-top: 1rem; border-radius: 0 8px 8px 0;">
                            <strong style="color: {COLORS['primary']};">💡 Nota:</strong>
                            <span style="color: {COLORS['text_secondary']};">{casos_info["descripcion"]}</span>
                        </div>''', unsafe_allow_html=True)
                    
                    # Gráficos con Plotly
                    if mostrar_grafico:
                        fig_single = generate_single_chart(comp.get("O", "O(n)"))
                        fig_single.update_layout(height=400)
                        st.plotly_chart(fig_single, use_container_width=True)  # Plotly usa use_container_width

                    if mostrar_comparacion:
                        fig_comp = generate_comparison_chart()
                        fig_comp.update_layout(height=400)
                        st.plotly_chart(fig_comp, use_container_width=True)  # Plotly usa use_container_width
                    
                    # Razonamiento
                    if comp.get("Razonamiento"):
                        with st.expander("🧠 Razonamiento del Análisis", expanded=True):
                            st.markdown('''
                            <div style="background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-radius:12px; padding:1rem;">
                            ''', unsafe_allow_html=True)
                            for i, p in enumerate(comp["Razonamiento"], 1):
                                st.markdown(f'''
                                <div style="background:{COLORS['surface']}; 
                                            border-left:4px solid {COLORS['secondary']}; padding:0.75rem 1rem; 
                                            margin:0.45rem 0; border-radius:0 8px 8px 0; font-size:0.75rem;">
                                    <span style="color:{COLORS['primary']}; font-weight:700;">Paso {i}:</span>
                                    <span style="color:{COLORS['text_secondary']};">{p}</span>
                                </div>''', unsafe_allow_html=True)
                            st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Recurrencia
                    if comp.get("Relacion_Recurrencia"):
                        st.markdown("#### 🔢 Relación de Recurrencia")
                        st.code(comp["Relacion_Recurrencia"])
                        st.caption(f"📐 {comp.get('Tecnica_Aplicada', '')}")
                
                except Exception as e:
                    st.error(f"❌ Error: {e}")
        
        elif st.session_state.get("analyzed") and not st.session_state.input_text.strip():
            st.warning("⚠️ Ingresa un algoritmo para analizar.")
        else:
            st.markdown(f'''<div class="guide-box" role="note" aria-label="Guía inicial">
                <h3 style="color:{COLORS['primary']};">👈 Ingresa tu algoritmo</h3>
                <p style="color:{COLORS['text_secondary']};">Escribe pseudocódigo o describe el algoritmo en lenguaje natural.</p>
                <br>
                <p style="color:{COLORS['text_secondary']}; font-size: 0.85rem; line-height:1.4;">
                    ✅ Complejidad (O, Θ, Ω)<br>
                    ✅ Gráficos de crecimiento<br>
                    ✅ Patrones algorítmicos<br>
                    ✅ Traza de ejecución<br>
                    ✅ Integración con Gemini IA
                </p>
            </div>''', unsafe_allow_html=True)
    
    # Tabs adicionales
    if st.session_state.get("analyzed") and st.session_state.input_text.strip():
        st.markdown("---")
        tabs = st.tabs(["🎯 Patrón", "📍 Traza", "🌳 Árboles", "🔀 Diagramas", "🤖 IA", "💬 Chat"])
        
        parser = NaturalLanguageParser()
        entrada_txt = st.session_state.input_text
        pseudo = parser.to_pseudocode(entrada_txt) if not any(k in entrada_txt.upper() for k in ["ALGORITMO", "INICIO"]) else entrada_txt
        
        with tabs[0]:
            try:
                validator = AlgorithmValidator()
                matches = validator.get_all_matches(pseudo)
                
                if matches:
                    for m in matches[:3]:
                        st.markdown(f'''<div style="background:{COLORS['surface']};border:1px solid {COLORS['border']};border-left:4px solid {COLORS['secondary']};padding:1rem 1.1rem;border-radius:10px;margin:.55rem 0;">
                            <h3 style="margin:0;color:{COLORS['primary']};font-size:1.05rem;">🎯 {m.nombre}</h3>
                            <p style="margin:.4rem 0 .3rem;">
                                <span class="badge" style="background:{COLORS['primary']};color:#0E1117;border-color:{COLORS['primary']};">{m.confianza:.0%}</span>
                                <span class="badge" style="background:{COLORS['secondary']};color:#FAFAFA;border-color:{COLORS['secondary']};">{m.complejidad_esperada}</span>
                            </p>
                            <p style="color:{COLORS['text_secondary']};font-size:.75rem;"><b style="color:{COLORS['text_primary']};">Técnica:</b> {m.tecnica}</p>
                            <p style="color:{COLORS['text_secondary']};font-size:.75rem;">{m.descripcion}</p>
                        </div>''', unsafe_allow_html=True)
                else:
                    t = validator.match_template(pseudo)
                    if t:
                        st.success(f"✅ Patrón: **{t}**")
                    else:
                        st.info("🔍 No se detectó patrón conocido.")
            except Exception as e:
                st.warning(f"Error: {e}")
        
        with tabs[1]:
            if mostrar_traza:
                try:
                    # Detectar si el algoritmo necesita arreglo
                    det_id_traza, _ = _detectar_algoritmo(pseudo)
                    necesita_arreglo = det_id_traza in ['quicksort', 'mergesort', 'bfs', 'dfs', 'burbuja', 'insercion', 'seleccion', 'heapsort']
                    
                    if necesita_arreglo:
                        cn, ca = st.columns(2)
                        with cn:
                            st.number_input("Valor de n:", 1, 50, st.session_state.n_val, key="n_val")
                        with ca:
                            st.text_input("Arreglo (separado por comas):", st.session_state.arr_val, key="arr_val")
                    else:
                        st.number_input("Valor de n:", 1, 50, st.session_state.n_val, key="n_val")
                    
                    inputs = {"n": st.session_state.n_val}
                    if st.session_state.arr_val:
                        try:
                            inputs["arreglo"] = [int(x.strip()) for x in st.session_state.arr_val.split(",")]
                        except:
                            pass
                    
                    tracer = ExecutionTracer()
                    pasos = tracer.trace(pseudo, inputs)
                    
                    if pasos:
                        # Tabla de traza
                        st.markdown("#### 📋 Tabla de Ejecución")
                        
                        # Selector de cantidad de pasos a visualizar
                        limite_default = 15
                        limite = limite_default
                        if len(pasos) > limite_default:
                            col_lim, col_all = st.columns([1,1])
                            with col_lim:
                                limite = st.number_input(
                                    "Pasos a mostrar", 1, len(pasos), limite_default, 1, key="trace_limit"
                                )
                            with col_all:
                                if st.checkbox("Mostrar todos", value=False, key="trace_show_all"):
                                    limite = len(pasos)
                        
                        # Generar tabla completa en un solo bloque
                        rows_html = ""
                        for i, p in enumerate(pasos[:limite]):
                            vs = ", ".join([f"{k}={v}" for k, v in p.variables.items()]) if p.variables else "—"
                            rows_html += f'''<tr>
                                <td class="c-paso">{p.paso}</td>
                                <td class="c-linea">L{p.linea}</td>
                                <td class="c-op">{p.operacion[:50]}</td>
                                <td class="c-vars">{vs[:60]}</td>
                                <td class="c-costo">{p.costo_acumulado:.2f}μs</td>
                            </tr>'''
                        
                        st.markdown(f'''
                        <div class="table-wrapper">
                        <table class="trace-table">
                            <thead><tr>
                                <th>Paso</th>
                                <th>Línea</th>
                                <th>Operación</th>
                                <th>Variables</th>
                                <th>Costo</th>
                            </tr></thead>
                            <tbody>{rows_html}</tbody>
                        </table>
                        </div>
                        ''', unsafe_allow_html=True)
                        
                        if len(pasos) > limite_default and limite != len(pasos):
                            st.info(f"📊 Mostrando {limite}/{len(pasos)} pasos")
                        elif limite == len(pasos) and len(pasos) > limite_default:
                            st.success(f"✅ Mostrando todos los {len(pasos)} pasos")
                        
                        # Resumen de métricas
                        st.markdown("#### 📊 Resumen de Ejecución")
                        mc1, mc2, mc3 = st.columns(3)
                        with mc1:
                            st.metric("Total Pasos", len(pasos))
                        with mc2:
                            st.metric("Costo Total", f"{pasos[-1].costo_acumulado:.2f}μs" if pasos else "0μs")
                        with mc3:
                            ops_count = len(set(p.operacion for p in pasos))
                            st.metric("Ops Únicas", ops_count)

                        if "LLAMAR" in pseudo.upper():
                            st.markdown("#### 📚 Pila de Llamadas")
                            st.code(tracer.generar_pila_llamadas(pseudo))

                        # Seguimiento especial: QuickSort estilo Cormen (CLRS)
                        det_id, _det_nom = _detectar_algoritmo(pseudo)
                        if det_id == "quicksort":
                            st.markdown("---")
                            st.markdown("### 🧭 Seguimiento QuickSort (estilo Cormen)")
                            try:
                                arr_q = [int(x.strip()) for x in (st.session_state.arr_val or "").split(',') if x.strip() != ""]
                                pasos_q, res_q = _quicksort_seguimiento(arr_q)
                                st.caption("Basado en: Cormen, Leiserson, Rivest y Stein — Introduction to Algorithms (CLRS)")
                                if pasos_q:
                                    paso_idx = st.slider("Paso", 1, len(pasos_q), 1, key="qs_step")
                                    pcur = pasos_q[paso_idx-1]
                                    st.info(f"Nivel {pcur['nivel']} • Subarreglo: {pcur['subarreglo']} • Pivote: {pcur['pivote'] if pcur['pivote'] is not None else '—'}")
                                def _fmt_list(lst):
                                    if lst is None:
                                        return '—'
                                    s = '[' + ','.join(str(x) for x in lst) + ']'
                                    return s if len(s) <= 22 else s[:19] + '…]'
                                
                                # Generar tabla QuickSort completa
                                qs_rows = ""
                                for i, p in enumerate(pasos_q[:20]):
                                    qs_rows += f'''<tr>
                                        <td class="c-nivel">{p['nivel']}</td>
                                        <td class="c-subarr">{_fmt_list(p['subarreglo'])}</td>
                                        <td class="c-pivot">{p['pivote'] if p['pivote'] is not None else '—'}</td>
                                        <td class="c-men">{_fmt_list(p['menores'])}</td>
                                        <td class="c-eq">{_fmt_list(p['iguales'])}</td>
                                        <td class="c-may">{_fmt_list(p['mayores'])}</td>
                                        <td class="c-nota">{p['nota']}</td>
                                    </tr>'''
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>
                                        <th>Nivel</th>
                                        <th>Subarreglo</th>
                                        <th>Pivote</th>
                                        <th>Menores</th>
                                        <th>=</th>
                                        <th>Mayores</th>
                                        <th>Nota</th>
                                    </tr></thead>
                                    <tbody>{qs_rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                st.success(f"✅ Resultado final (ordenado): {res_q}")
                            except Exception:
                                st.info("Proporciona un arreglo válido (ej.: 5,3,8,1,9) para ver el seguimiento CLRS.")
                        # Visualización de camino óptimo para Dijkstra (independiente del pseudocódigo ejecutado)
                        if det_id == 'dijkstra':
                            st.markdown("---")
                            st.markdown("### 🛣️ Camino Óptimo (Dijkstra)")
                            st.caption("Introduce un grafo como lista de aristas: A-B:3, A-C:5, B-C:1 ...")
                            graf_txt = st.text_input("Grafo (aristas peso)", value=st.session_state.get('dijk_graph', 'A-B:2, A-C:5, B-C:1, B-D:4, C-D:1'), key='dijk_graph')
                            origen = st.text_input("Origen", value=st.session_state.get('dijk_src', 'A'), key='dijk_src')
                            destino = st.text_input("Destino", value=st.session_state.get('dijk_dst', 'D'), key='dijk_dst')

                            def parse_graph(text):
                                edges = []
                                for chunk in text.split(','):
                                    chunk = chunk.strip()
                                    if not chunk:
                                        continue
                                    try:
                                        nodes_part, weight_part = chunk.split(':')
                                        a, b = nodes_part.split('-')
                                        w = float(weight_part)
                                        edges.append((a.strip(), b.strip(), w))
                                    except Exception:
                                        pass
                                return edges

                            def build_adj(edges):
                                adj = {}
                                for a,b,w in edges:
                                    adj.setdefault(a, []).append((b,w))
                                    adj.setdefault(b, []).append((a,w))
                                return adj

                            def dijkstra(edges, src):
                                adj = build_adj(edges)
                                import heapq
                                dist = {v: float('inf') for v in adj.keys()}
                                prev = {v: None for v in adj.keys()}
                                dist[src] = 0
                                pq = [(0, src)]
                                while pq:
                                    d,u = heapq.heappop(pq)
                                    if d>dist[u]:
                                        continue
                                    for v,w in adj[u]:
                                        nd = d + w
                                        if nd < dist.get(v, float('inf')):
                                            dist[v]=nd
                                            prev[v]=u
                                            heapq.heappush(pq,(nd,v))
                                return dist, prev, adj

                            edges = parse_graph(graf_txt)
                            if edges:
                                dist, prev, adj = dijkstra(edges, origen)
                                if destino not in dist or dist[destino] == float('inf'):
                                    st.warning("No hay camino alcanzable entre origen y destino.")
                                else:
                                    # Reconstruir camino
                                    path = []
                                    cur = destino
                                    while cur is not None:
                                        path.append(cur)
                                        cur = prev[cur]
                                    path = list(reversed(path))
                                    st.success(f"Costo mínimo: {dist[destino]:.2f}")
                                    chips = ' '.join([f"<span style='background:#1e3a8a;color:white;padding:4px 10px;margin:2px;border-radius:16px;font-size:13px;'>{n}</span>" for n in path])
                                    st.markdown(f"<div style='margin:6px 0;'>{chips}</div>", unsafe_allow_html=True)
                                    
                                    # Crear conjunto de aristas del camino óptimo
                                    path_edges = set()
                                    for i in range(len(path)-1):
                                        path_edges.add((path[i], path[i+1]))
                                        path_edges.add((path[i+1], path[i]))  # bidireccional
                                    
                                    # DOT del grafo completo con camino resaltado
                                    dot_lines = [
                                        "digraph Dijkstra {",
                                        "  rankdir=LR;",
                                        "  bgcolor=\"transparent\";",
                                        f"  node [shape=circle, style=filled, fillcolor=\"#dbeafe\", fontname=\"Arial\", fontsize=12, color=\"#1e3a8a\"];",
                                        f"  edge [fontname=\"Arial\", fontsize=10, color=\"#94a3b8\"];",
                                    ]
                                    
                                    # Resaltar nodos del camino
                                    for n in path:
                                        dot_lines.append(f'  "{n}" [fillcolor="#22c55e", fontcolor="white", color="#166534"];')
                                    
                                    # Resaltar origen y destino
                                    if path:
                                        dot_lines.append(f'  "{path[0]}" [fillcolor="#3b82f6", fontcolor="white", color="#1e40af", penwidth=3];')
                                        dot_lines.append(f'  "{path[-1]}" [fillcolor="#ef4444", fontcolor="white", color="#991b1b", penwidth=3];')
                                    
                                    # Agregar todas las aristas (evitar duplicados)
                                    seen_edges = set()
                                    for a, b, w in edges:
                                        edge_key = tuple(sorted([a, b]))
                                        if edge_key not in seen_edges:
                                            seen_edges.add(edge_key)
                                            if (a, b) in path_edges:
                                                # Arista del camino óptimo - resaltada
                                                dot_lines.append(f'  "{a}" -> "{b}" [label="{w}", color="#22c55e", penwidth=3, fontcolor="#166534", dir=none];')
                                            else:
                                                # Arista normal
                                                dot_lines.append(f'  "{a}" -> "{b}" [label="{w}", dir=none];')
                                    
                                    dot_lines.append("}")
                                    dot_code = '\n'.join(dot_lines)
                                    
                                    # Renderizar grafo visualmente
                                    try:
                                        st.graphviz_chart(dot_code)
                                    except Exception as e:
                                        st.warning(f"No se pudo renderizar el grafo: {e}")
                                        st.code(dot_code, language='dot')
                                    
                                    # Mostrar tabla de distancias
                                    with st.expander("📊 Tabla de distancias desde origen"):
                                        dist_sorted = sorted(dist.items(), key=lambda x: x[1])
                                        dist_html = "<table style='width:100%;'><tr><th>Nodo</th><th>Distancia</th></tr>"
                                        for nodo, d in dist_sorted:
                                            marca = "✓" if nodo in path else ""
                                            dist_html += f"<tr><td>{nodo} {marca}</td><td>{d if d != float('inf') else '∞'}</td></tr>"
                                        dist_html += "</table>"
                                        st.markdown(dist_html, unsafe_allow_html=True)
                            else:
                                st.info("Formato de grafo inválido o vacío.")
                        
                        # ========== SEGUIMIENTO MERGE SORT ==========
                        if det_id == "mergesort":
                            st.markdown("---")
                            st.markdown("### 🔀 Seguimiento Merge Sort")
                            try:
                                arr_ms = [int(x.strip()) for x in (st.session_state.arr_val or "5,3,8,1,9,2,7").split(',') if x.strip() != ""]
                                if len(arr_ms) >= 2:
                                    pasos_ms, res_ms = _mergesort_seguimiento(arr_ms)
                                    
                                    # Mostrar información de complejidad
                                    info = COMPLEJIDAD_ORDENAMIENTO.get("mergesort", {})
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("🟢 Mejor caso", info.get("mejor", "O(n log n)"))
                                        st.caption(info.get("mejor_desc", ""))
                                    with col2:
                                        st.metric("🟡 Caso promedio", info.get("promedio", "O(n log n)"))
                                    with col3:
                                        st.metric("🔴 Peor caso", info.get("peor", "O(n log n)"))
                                        st.caption(info.get("peor_desc", ""))
                                    
                                    ms_rows = ""
                                    for p in pasos_ms:
                                        color = "#22c55e" if p['fase'] == "Fusión" else "#3b82f6" if p['fase'] == "División" else "#9ca3af"
                                        ms_rows += f'''<tr style="background: {color}15;">
                                            <td>{p['fase']}</td>
                                            <td>{p['nivel']}</td>
                                            <td>{p['izquierda']}</td>
                                            <td>{p['derecha']}</td>
                                            <td><strong>{p['resultado']}</strong></td>
                                            <td>{p['nota']}</td>
                                        </tr>'''
                                    
                                    st.markdown(f'''
                                    <div class="table-wrapper">
                                    <table class="trace-table">
                                        <thead><tr>
                                            <th>Fase</th>
                                            <th>Nivel</th>
                                            <th>Izquierda</th>
                                            <th>Derecha</th>
                                            <th>Resultado</th>
                                            <th>Nota</th>
                                        </tr></thead>
                                        <tbody>{ms_rows}</tbody>
                                    </table>
                                    </div>
                                    ''', unsafe_allow_html=True)
                                    st.success(f"✅ Resultado final: {res_ms}")
                            except Exception as e:
                                st.info(f"Proporciona un arreglo válido para ver el seguimiento. Error: {e}")
                        
                        # ========== SEGUIMIENTO BUBBLE SORT ==========
                        if det_id == "burbuja":
                            st.markdown("---")
                            st.markdown("### 🫧 Seguimiento Bubble Sort")
                            try:
                                arr_bb = [int(x.strip()) for x in (st.session_state.arr_val or "5,3,8,1,9").split(',') if x.strip() != ""]
                                if len(arr_bb) >= 2:
                                    pasos_bb, res_bb = _bubblesort_seguimiento(arr_bb)
                                    
                                    info = COMPLEJIDAD_ORDENAMIENTO.get("burbuja", {})
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("🟢 Mejor caso", info.get("mejor", "O(n)"))
                                        st.caption(info.get("mejor_desc", ""))
                                    with col2:
                                        st.metric("🟡 Caso promedio", info.get("promedio", "O(n²)"))
                                    with col3:
                                        st.metric("🔴 Peor caso", info.get("peor", "O(n²)"))
                                        st.caption(info.get("peor_desc", ""))
                                    
                                    bb_rows = ""
                                    for p in pasos_bb[:30]:
                                        swap_color = "#ef4444" if p['intercambio'] == "Sí" else "#22c55e"
                                        bb_rows += f'''<tr>
                                            <td>{p['pasada']}</td>
                                            <td>{p['comparacion']}</td>
                                            <td>{p['valores']}</td>
                                            <td style="color:{swap_color};font-weight:bold;">{p['intercambio']}</td>
                                            <td><code>{p['arreglo']}</code></td>
                                        </tr>'''
                                    
                                    st.markdown(f'''
                                    <div class="table-wrapper">
                                    <table class="trace-table">
                                        <thead><tr>
                                            <th>Pasada</th>
                                            <th>Comparación</th>
                                            <th>Valores</th>
                                            <th>Intercambio</th>
                                            <th>Arreglo</th>
                                        </tr></thead>
                                        <tbody>{bb_rows}</tbody>
                                    </table>
                                    </div>
                                    ''', unsafe_allow_html=True)
                                    st.success(f"✅ Resultado final: {res_bb}")
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO INSERTION SORT ==========
                        if det_id == "insercion":
                            st.markdown("---")
                            st.markdown("### 📥 Seguimiento Insertion Sort")
                            try:
                                arr_is = [int(x.strip()) for x in (st.session_state.arr_val or "5,3,8,1,9").split(',') if x.strip() != ""]
                                if len(arr_is) >= 2:
                                    pasos_is, res_is = _insertionsort_seguimiento(arr_is)
                                    
                                    info = COMPLEJIDAD_ORDENAMIENTO.get("insercion", {})
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("🟢 Mejor caso", info.get("mejor", "O(n)"))
                                        st.caption(info.get("mejor_desc", ""))
                                    with col2:
                                        st.metric("🟡 Caso promedio", info.get("promedio", "O(n²)"))
                                    with col3:
                                        st.metric("🔴 Peor caso", info.get("peor", "O(n²)"))
                                        st.caption(info.get("peor_desc", ""))
                                    
                                    is_rows = ""
                                    for p in pasos_is:
                                        is_rows += f'''<tr>
                                            <td>{p['iteracion']}</td>
                                            <td><strong>{p['elemento']}</strong></td>
                                            <td>{p['pos_original']} → {p['pos_final']}</td>
                                            <td>{p['comparaciones']}</td>
                                            <td>{p['desplazamientos']}</td>
                                            <td><code>{p['arreglo']}</code></td>
                                        </tr>'''
                                    
                                    st.markdown(f'''
                                    <div class="table-wrapper">
                                    <table class="trace-table">
                                        <thead><tr>
                                            <th>Iter</th>
                                            <th>Elemento</th>
                                            <th>Movimiento</th>
                                            <th>Comparaciones</th>
                                            <th>Desplazamientos</th>
                                            <th>Arreglo</th>
                                        </tr></thead>
                                        <tbody>{is_rows}</tbody>
                                    </table>
                                    </div>
                                    ''', unsafe_allow_html=True)
                                    st.success(f"✅ Resultado final: {res_is}")
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO SELECTION SORT ==========
                        if det_id == "seleccion":
                            st.markdown("---")
                            st.markdown("### 🎯 Seguimiento Selection Sort")
                            try:
                                arr_ss = [int(x.strip()) for x in (st.session_state.arr_val or "5,3,8,1,9").split(',') if x.strip() != ""]
                                if len(arr_ss) >= 2:
                                    pasos_ss, res_ss = _selectionsort_seguimiento(arr_ss)
                                    
                                    info = COMPLEJIDAD_ORDENAMIENTO.get("seleccion", {})
                                    col1, col2, col3 = st.columns(3)
                                    with col1:
                                        st.metric("🟢 Mejor caso", info.get("mejor", "O(n²)"))
                                        st.caption(info.get("mejor_desc", ""))
                                    with col2:
                                        st.metric("🟡 Caso promedio", info.get("promedio", "O(n²)"))
                                    with col3:
                                        st.metric("🔴 Peor caso", info.get("peor", "O(n²)"))
                                        st.caption(info.get("peor_desc", ""))
                                    
                                    ss_rows = ""
                                    for p in pasos_ss:
                                        ss_rows += f'''<tr>
                                            <td>{p['iteracion']}</td>
                                            <td>{p['buscando_en']}</td>
                                            <td><strong>{p['minimo_encontrado']}</strong></td>
                                            <td>{p['intercambio']}</td>
                                            <td>{p['comparaciones']}</td>
                                            <td><code>{p['arreglo']}</code></td>
                                        </tr>'''
                                    
                                    st.markdown(f'''
                                    <div class="table-wrapper">
                                    <table class="trace-table">
                                        <thead><tr>
                                            <th>Iter</th>
                                            <th>Buscando en</th>
                                            <th>Mínimo</th>
                                            <th>Intercambio</th>
                                            <th>Comparaciones</th>
                                            <th>Arreglo</th>
                                        </tr></thead>
                                        <tbody>{ss_rows}</tbody>
                                    </table>
                                    </div>
                                    ''', unsafe_allow_html=True)
                                    st.success(f"✅ Resultado final: {res_ss}")
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO BÚSQUEDA BINARIA ==========
                        if det_id == "busqueda_binaria":
                            st.markdown("---")
                            st.markdown("### 🔍 Seguimiento Búsqueda Binaria")
                            col_arr, col_obj = st.columns(2)
                            with col_arr:
                                arr_txt = st.text_input("Arreglo ordenado:", value="1,3,5,7,9,11,13,15,17,19", key="bin_arr")
                            with col_obj:
                                objetivo = st.number_input("Buscar elemento:", value=7, key="bin_obj")
                            
                            try:
                                arr_bin = [int(x.strip()) for x in arr_txt.split(',') if x.strip()]
                                pasos_bin, encontrado, arr_ord = _busqueda_binaria_seguimiento(arr_bin, objetivo)
                                
                                st.info(f"📊 Complejidad: **O(log n)** | Arreglo ordenado: {arr_ord}")
                                
                                bin_rows = ""
                                for p in pasos_bin:
                                    color = "#22c55e" if "Encontrado" in p['decision'] else "#3b82f6"
                                    bin_rows += f'''<tr style="background: {color}15;">
                                        <td>{p['iteracion']}</td>
                                        <td>{p['bajo']}</td>
                                        <td>{p['alto']}</td>
                                        <td><strong>{p['medio']}</strong></td>
                                        <td>{p['valor_medio']}</td>
                                        <td>{p['decision']}</td>
                                        <td>{p['elementos_restantes']}</td>
                                    </tr>'''
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>
                                        <th>Iter</th>
                                        <th>Bajo</th>
                                        <th>Alto</th>
                                        <th>Medio</th>
                                        <th>Valor[medio]</th>
                                        <th>Decisión</th>
                                        <th>Elem. restantes</th>
                                    </tr></thead>
                                    <tbody>{bin_rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                
                                if encontrado:
                                    st.success(f"✅ Elemento {objetivo} encontrado en {len(pasos_bin)} iteraciones")
                                else:
                                    st.warning(f"❌ Elemento {objetivo} no encontrado después de {len(pasos_bin)} iteraciones")
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO FIBONACCI DP ==========
                        if det_id == "fibonacci_dp":
                            st.markdown("---")
                            st.markdown("### 📊 Seguimiento Fibonacci (Programación Dinámica)")
                            n_fib = st.slider("Calcular F(n):", 1, 20, 10, key="fib_n")
                            
                            try:
                                pasos_fib, resultado = _fibonacci_dp_seguimiento(n_fib)
                                
                                st.info(f"📊 Complejidad: **O(n)** tiempo, **O(n)** espacio (puede optimizarse a O(1))")
                                
                                fib_rows = ""
                                for p in pasos_fib:
                                    tipo_color = "#22c55e" if p['tipo'] == "Caso base" else "#3b82f6"
                                    dp_str = str(p['dp_actual'])
                                    if len(dp_str) > 40:
                                        dp_str = dp_str[:37] + "..."
                                    fib_rows += f'''<tr style="background: {tipo_color}15;">
                                        <td>{p['paso']}</td>
                                        <td>{p['i']}</td>
                                        <td>{p['calculo']}</td>
                                        <td><code>{dp_str}</code></td>
                                        <td>{p['tipo']}</td>
                                    </tr>'''
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>
                                        <th>Paso</th>
                                        <th>i</th>
                                        <th>Cálculo</th>
                                        <th>Tabla DP</th>
                                        <th>Tipo</th>
                                    </tr></thead>
                                    <tbody>{fib_rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                st.success(f"✅ F({n_fib}) = {resultado}")
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO BFS ==========
                        if det_id == "bfs":
                            st.markdown("---")
                            st.markdown("### 🌊 Seguimiento BFS (Búsqueda en Amplitud)")
                            col_g, col_i = st.columns(2)
                            with col_g:
                                grafo_bfs = st.text_input("Grafo (aristas):", value="A-B, A-C, B-D, B-E, C-F, D-G", key="bfs_grafo")
                            with col_i:
                                inicio_bfs = st.text_input("Nodo inicio:", value="A", key="bfs_inicio")
                            
                            try:
                                pasos_bfs, orden = _bfs_seguimiento(grafo_bfs, inicio_bfs)
                                
                                st.info(f"📊 Complejidad: **O(V + E)** | Usa cola FIFO")
                                
                                bfs_rows = ""
                                for p in pasos_bfs:
                                    bfs_rows += f'''<tr>
                                        <td>{p['paso']}</td>
                                        <td><strong>{p['nodo_actual']}</strong></td>
                                        <td>{p['vecinos']}</td>
                                        <td style="color:#22c55e;">{p['agregados_cola']}</td>
                                        <td><code>{p['cola']}</code></td>
                                        <td>{p['visitados']}</td>
                                    </tr>'''
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>
                                        <th>Paso</th>
                                        <th>Nodo actual</th>
                                        <th>Vecinos</th>
                                        <th>Agregados</th>
                                        <th>Cola</th>
                                        <th>Visitados</th>
                                    </tr></thead>
                                    <tbody>{bfs_rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                st.success(f"✅ Orden de visita: {' → '.join(orden)}")
                                
                                # Grafo visual de BFS
                                grafo_dot = _generar_grafo_bfs_dfs(grafo_bfs, orden, "bfs")
                                if grafo_dot:
                                    st.markdown("#### 🌐 Visualización del Recorrido BFS")
                                    st.graphviz_chart(grafo_dot)
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== SEGUIMIENTO DFS ==========
                        if det_id == "dfs":
                            st.markdown("---")
                            st.markdown("### 🔍 Seguimiento DFS (Búsqueda en Profundidad)")
                            col_g, col_i = st.columns(2)
                            with col_g:
                                grafo_dfs = st.text_input("Grafo (aristas):", value="A-B, A-C, B-D, B-E, C-F, D-G", key="dfs_grafo")
                            with col_i:
                                inicio_dfs = st.text_input("Nodo inicio:", value="A", key="dfs_inicio")
                            
                            try:
                                pasos_dfs, orden = _dfs_seguimiento(grafo_dfs, inicio_dfs)
                                
                                st.info(f"📊 Complejidad: **O(V + E)** | Usa pila LIFO")
                                
                                dfs_rows = ""
                                for p in pasos_dfs:
                                    dfs_rows += f'''<tr>
                                        <td>{p['paso']}</td>
                                        <td><strong>{p['nodo_actual']}</strong></td>
                                        <td>{p['vecinos']}</td>
                                        <td style="color:#8b5cf6;">{p['agregados_pila']}</td>
                                        <td><code>{p['pila']}</code></td>
                                        <td>{p['visitados']}</td>
                                    </tr>'''
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>
                                        <th>Paso</th>
                                        <th>Nodo actual</th>
                                        <th>Vecinos</th>
                                        <th>Agregados</th>
                                        <th>Pila</th>
                                        <th>Visitados</th>
                                    </tr></thead>
                                    <tbody>{dfs_rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                st.success(f"✅ Orden de visita: {' → '.join(orden)}")
                                
                                # Grafo visual de DFS
                                grafo_dot = _generar_grafo_bfs_dfs(grafo_dfs, orden, "dfs")
                                if grafo_dot:
                                    st.markdown("#### 🌐 Visualización del Recorrido DFS")
                                    st.graphviz_chart(grafo_dot)
                            except Exception as e:
                                st.info(f"Error: {e}")
                        
                        # ========== LÍNEAS DE ENSAMBLAJE ==========
                        if det_id == "ensamblaje":
                            st.markdown("### 🏭 Líneas de Ensamblaje - Seguimiento Visual")
                            st.info("Problema de encontrar el camino óptimo a través de dos líneas de producción.")
                            
                            n_est = st.slider("Número de estaciones:", 3, 8, 4, key="ensamblaje_n")
                            
                            pasos, tabla_dp, ruta, dot = _lineas_ensamblaje_seguimiento(n_est)
                            
                            # Mostrar grafo visual
                            st.markdown("#### 📊 Diagrama de Líneas (Ruta Óptima en Verde)")
                            st.graphviz_chart(dot)
                            
                            # Tabla de decisiones
                            st.markdown("#### 📋 Tabla de Decisiones por Estación")
                            tabla_rows = ""
                            for p in pasos:
                                tabla_rows += f'''<tr>
                                    <td>{p['paso']}</td>
                                    <td>{p['f1']}</td>
                                    <td>{p['f2']}</td>
                                    <td style="font-size:0.75rem;">{p['decision_1']}</td>
                                    <td style="font-size:0.75rem;">{p['decision_2']}</td>
                                </tr>'''
                            
                            st.markdown(f'''
                            <div class="table-wrapper">
                            <table class="trace-table">
                                <thead><tr>
                                    <th>Estación</th>
                                    <th>f₁[j]</th>
                                    <th>f₂[j]</th>
                                    <th>Decisión Línea 1</th>
                                    <th>Decisión Línea 2</th>
                                </tr></thead>
                                <tbody>{tabla_rows}</tbody>
                            </table>
                            </div>
                            ''', unsafe_allow_html=True)
                            
                            st.success(f"✅ Ruta óptima: {' → '.join(ruta)} | Costo total: {tabla_dp['f_star']}")
                            
                            with st.expander("📐 Datos del problema"):
                                col_a, col_t = st.columns(2)
                                with col_a:
                                    st.write("**Tiempos de estación (a):**")
                                    st.write(f"Línea 1: {tabla_dp['a'][0]}")
                                    st.write(f"Línea 2: {tabla_dp['a'][1]}")
                                with col_t:
                                    st.write("**Tiempos de transferencia (t):**")
                                    st.write(f"L1→L2: {tabla_dp['t'][0]}")
                                    st.write(f"L2→L1: {tabla_dp['t'][1]}")
                                st.write(f"**Entrada:** e₁={tabla_dp['e'][0]}, e₂={tabla_dp['e'][1]}")
                                st.write(f"**Salida:** x₁={tabla_dp['x'][0]}, x₂={tabla_dp['x'][1]}")
                        
                        # ========== LCS ==========
                        if det_id == "lcs":
                            st.markdown("### 🔤 LCS - Subsecuencia Común más Larga")
                            
                            col_s1, col_s2 = st.columns(2)
                            with col_s1:
                                s1 = st.text_input("Cadena 1:", value="ABCBDAB", key="lcs_s1")
                            with col_s2:
                                s2 = st.text_input("Cadena 2:", value="BDCAB", key="lcs_s2")
                            
                            if s1 and s2:
                                dp, pasos, lcs_result, camino = _lcs_seguimiento(s1, s2)
                                
                                st.markdown("#### 📊 Tabla DP")
                                # Construir tabla visual
                                header = "<th></th>" + "".join(f"<th>{c}</th>" for c in " " + s2)
                                rows = ""
                                for i, row in enumerate(dp):
                                    char = " " + s1 if i > 0 else "  "
                                    cells = "".join(
                                        f'<td style="background:{"#48bb78" if (i,j) in camino else "#2d3748"};">{v}</td>'
                                        for j, v in enumerate(row)
                                    )
                                    rows += f"<tr><th>{char[i] if i < len(char) else ''}</th>{cells}</tr>"
                                
                                st.markdown(f'''
                                <div class="table-wrapper">
                                <table class="trace-table">
                                    <thead><tr>{header}</tr></thead>
                                    <tbody>{rows}</tbody>
                                </table>
                                </div>
                                ''', unsafe_allow_html=True)
                                
                                st.success(f"✅ LCS encontrado: **{lcs_result}** (longitud: {len(lcs_result)})")
                                st.info("Las celdas verdes muestran el camino de backtracking para reconstruir el LCS.")
                        
                        # ========== MOCHILA CON VISUALIZACIÓN ==========
                        if det_id == "knapsack":
                            st.markdown("### 🎒 Mochila 0/1 - Seguimiento Visual")
                            
                            col_p, col_v, col_c = st.columns(3)
                            with col_p:
                                pesos_txt = st.text_input("Pesos:", value="2,3,4,5", key="mochila_pesos")
                            with col_v:
                                valores_txt = st.text_input("Valores:", value="3,4,5,6", key="mochila_valores")
                            with col_c:
                                capacidad = st.number_input("Capacidad:", min_value=1, value=8, key="mochila_cap")
                            
                            try:
                                pesos = [int(x.strip()) for x in pesos_txt.split(',')]
                                valores = [int(x.strip()) for x in valores_txt.split(',')]
                                
                                if len(pesos) == len(valores):
                                    dp, pasos, items_sel, valor_max = _mochila_seguimiento(pesos, valores, capacidad)
                                    
                                    st.markdown("#### 📋 Decisiones por Item")
                                    for p in pasos:
                                        emoji = "✅" if p['item'] in items_sel else "❌"
                                        st.write(f"{emoji} **Item {p['item']}** (peso={p['peso']}, valor={p['valor']}): {p['decision']} → DP[{p['item']}][{p['capacidad']}] = {p['dp_valor']}")
                                    
                                    st.success(f"✅ Valor máximo: **{valor_max}** | Items seleccionados: {items_sel}")
                            except Exception as e:
                                st.warning(f"Error: {e}")
                        
                        # ========== DIJKSTRA MEJORADO ==========
                        if det_id == "dijkstra":
                            st.markdown("### 🛤️ Dijkstra - Camino Mínimo (Seguimiento)")
                            
                            col_g, col_i = st.columns(2)
                            with col_g:
                                grafo_dijkstra = st.text_input(
                                    "Grafo (arista:peso):",
                                    value="A-B:4, A-C:2, B-C:1, B-D:5, C-D:8, C-E:10, D-E:2",
                                    key="dijkstra_grafo_traza"
                                )
                            with col_i:
                                inicio_dijkstra = st.text_input("Nodo inicio:", value="A", key="dijkstra_inicio_traza")
                            
                            try:
                                pasos_d, dist, prev, dot = _dijkstra_seguimiento(grafo_dijkstra, inicio_dijkstra)
                                
                                if pasos_d:
                                    # Grafo visual
                                    st.markdown("#### 🌐 Grafo con Caminos Mínimos")
                                    st.graphviz_chart(dot)
                                    
                                    # Tabla de pasos
                                    st.markdown("#### 📋 Pasos del Algoritmo")
                                    for p in pasos_d:
                                        with st.expander(f"Paso {p['paso']}: Procesar nodo **{p['nodo']}** (d={p['distancia']})"):
                                            if p['actualizaciones']:
                                                for act in p['actualizaciones']:
                                                    st.write(f"  ↳ Relajar {p['nodo']}→{act['nodo']}: {act['dist_anterior']} → **{act['dist_nueva']}** (vía {act['via']})")
                                            else:
                                                st.write("  Sin actualizaciones")
                                    
                                    # Distancias finales
                                    st.markdown("#### 📊 Distancias Finales")
                                    dist_cols = st.columns(len(dist))
                                    for col, (nodo, d) in zip(dist_cols, dist.items()):
                                        with col:
                                            d_str = str(d) if d != float('inf') else "∞"
                                            st.metric(nodo, d_str)
                            except Exception as e:
                                st.warning(f"Error: {e}")
                        
                        # ========== MOSTRAR COMPLEJIDAD PARA QUICKSORT ==========
                        if det_id == "quicksort":
                            info = COMPLEJIDAD_ORDENAMIENTO.get("quicksort", {})
                            st.markdown("---")
                            st.markdown("### 📈 Análisis de Complejidad")
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("🟢 Mejor caso", info.get("mejor", "O(n log n)"))
                                st.caption(info.get("mejor_desc", ""))
                            with col2:
                                st.metric("🟡 Caso promedio", info.get("promedio", "O(n log n)"))
                            with col3:
                                st.metric("🔴 Peor caso", info.get("peor", "O(n²)"))
                                st.caption(info.get("peor_desc", ""))
                    else:
                        st.info("No se generaron pasos de traza.")
                except Exception as e:
                    st.warning(f"Error en traza: {e}")
            else:
                st.info("👆 Activa la traza en la barra lateral.")
        
        with tabs[2]:
            # ===== VISUALIZACIÓN DE ÁRBOLES DE RECURSIÓN =====
            st.markdown("### 🌳 Árbol de Recursión")
            
            # Usar texto actual persistido (no 'pseudo', que se fija tras analizar)
            codigo_actual = st.session_state.input_text.upper() if st.session_state.input_text else ""
            detected_algo = None
            algo_name = "No detectado"
            
            # Orden importante: detectar patrones más específicos primero
            # N-Reinas debe ir antes de otros patrones
            if 'REINA' in codigo_actual or 'NQUEENS' in codigo_actual or 'N-REINAS' in codigo_actual or 'ESSEGURO' in codigo_actual:
                detected_algo = 'nqueens'
                algo_name = "N-Reinas (Backtracking)"
            elif 'HANOI' in codigo_actual or 'TORRES_HANOI' in codigo_actual:
                detected_algo = 'hanoi'
                algo_name = "Torres de Hanoi"
            elif 'MOCHILA' in codigo_actual or 'KNAPSACK' in codigo_actual:
                detected_algo = 'knapsack'
                algo_name = "Mochila 0/1"
            elif 'MERGE' in codigo_actual or 'MERGESORT' in codigo_actual or 'MERGE_SORT' in codigo_actual:
                detected_algo = 'mergesort'
                algo_name = "Merge Sort"
            elif 'QUICKSORT' in codigo_actual or 'QUICK_SORT' in codigo_actual:
                detected_algo = 'quicksort'
                algo_name = "QuickSort (divide y conquista)"
            elif 'MINIMAX' in codigo_actual or ('ALFA' in codigo_actual and 'BETA' in codigo_actual) or 'ALPHA' in codigo_actual:
                detected_algo = 'minimax'
                algo_name = "Minimax / Podas α-β"
            elif 'TSP' in codigo_actual or 'VIAJANTE' in codigo_actual:
                detected_algo = 'tspbb'
                algo_name = "TSP Branch & Bound"
            elif 'TRABAJO' in codigo_actual and ('BRANCH' in codigo_actual or 'BOUND' in codigo_actual or 'PLAZO' in codigo_actual):
                detected_algo = 'jobs_bb'
                algo_name = "Asignación de Trabajos (Branch & Bound)"
            elif 'BRANCH' in codigo_actual and 'BOUND' in codigo_actual:
                # Branch & Bound genérico (no TSP ni trabajos)
                detected_algo = 'generic_bb'
                algo_name = "Branch & Bound (Genérico)"
            elif 'FACTORIAL' in codigo_actual or 'FACT(' in codigo_actual:
                detected_algo = 'factorial'
                algo_name = "Factorial"
            elif 'FIBONACCI' in codigo_actual or 'FIB(' in codigo_actual or 'FIB (' in codigo_actual or 'FIB_' in codigo_actual:
                detected_algo = 'fibonacci'
                algo_name = "Fibonacci"
            
            if detected_algo:
                st.markdown(f"""
                <div class="info-banner">
                    <strong>🔍 Algoritmo detectado: {algo_name}</strong><br>
                    • <span style="color:#10b981;">■</span> Verde: Casos base / Soluciones<br>
                    • <span style="color:#3b82f6;">■</span> Azul: Llamadas recursivas<br>
                    • <span style="color:#ef4444;">■</span> Rojo (punteado): Nodos podados<br>
                    • <span style="color:#8b5cf6;">■</span> Púrpura: División / Raíz
                </div>
                """, unsafe_allow_html=True)
                
                col_params, col_memo = st.columns(2)
                
                with col_params:
                    if detected_algo in ['fibonacci', 'factorial']:
                        tree_n = st.slider("Valor de n:", 1, 10, 5, key="tree_n_param")
                    elif detected_algo in ['mergesort', 'quicksort']:
                        # Modos específicos por algoritmo de división
                        if detected_algo == 'quicksort':
                            st.radio(
                                "Modo de QuickSort:",
                                ["Balanceado (n)", "Desde arreglo"],
                                index=0,
                                key="qs_mode"
                            )
                            st.radio(
                                "Pivote:",
                                ["Último", "Primero", "Mediana de tres"],
                                index=0,
                                key="qs_pivot"
                            )
                        if detected_algo == 'mergesort':
                            st.radio(
                                "Modo de Merge Sort:",
                                ["Balanceado (n)", "Desde arreglo"],
                                index=0,
                                key="ms_mode"
                            )
                        tree_n = st.slider("Tamaño del arreglo:", 2, 16, 8, key="tree_n_param")
                    elif detected_algo == 'hanoi':
                        tree_n = st.slider("Número de discos:", 1, 5, 3, key="tree_n_param")
                    elif detected_algo == 'knapsack':
                        tree_n = st.slider("Número de items:", 2, 6, 4, key="tree_n_param")
                    elif detected_algo == 'nqueens':
                        tree_n = st.slider("Tamaño del tablero (N):", 3, 6, 4, key="tree_n_param")
                    elif detected_algo == 'minimax':
                        st.slider("Profundidad (niveles)", 1, 6, 3, key="mm_depth")
                        st.slider("Factor de ramificación", 2, 5, 2, key="mm_branch")
                        tree_n = st.session_state.get('mm_depth', 3)  # reutilizado para control visual
                    elif detected_algo == 'tspbb':
                        st.slider("Ciudades", 3, 8, 5, key="tsp_n")
                        tree_n = st.session_state.get('tsp_n', 5)
                    elif detected_algo in ['jobs_bb', 'generic_bb']:
                        # No se necesita slider para estos
                        tree_n = 4
                        st.caption("⚙️ Algoritmo Branch & Bound detectado")
                    else:
                        tree_n = st.slider("Profundidad:", 1, 8, 4, key="tree_n_param")
                
                with col_memo:
                    if detected_algo in ['fibonacci', 'knapsack']:
                        use_memo = st.checkbox("🔴 Mostrar podas (memo)", value=True, key="tree_memo")
                    elif detected_algo == 'nqueens':
                        use_memo = st.checkbox("🔴 Mostrar podas (conflictos)", value=True, key="tree_memo")
                        if use_memo:
                            st.success("✂️ Poda ACTIVADA: se resaltarán nodos en rojo punteado.")
                    elif detected_algo == 'minimax':
                        st.checkbox("✂️ Poda α-β", value=True, key="mm_ab")
                        use_memo = False  # manejo separado
                        st.caption("MAX en azul, MIN en naranja, hojas grises, podas rojo punteado.")
                    elif detected_algo == 'tspbb':
                        st.checkbox("✂️ Poda por bound", value=True, key="tsp_bound")
                        use_memo = False
                        st.caption("Nodos podados si bound ≥ mejor ruta actual.")
                    elif detected_algo in ['jobs_bb', 'generic_bb']:
                        use_memo = False
                        st.info("ℹ️ Visualización de árbol no disponible para este algoritmo B&B.")
                        st.caption("El análisis de complejidad sí está disponible.")
                    else:
                        use_memo = False
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.caption("ℹ️ Sin memoización")
                
                # Generar árbol automáticamente
                try:
                    if detected_algo == 'fibonacci':
                        result = generate_recursion_tree_visualization(
                            'fibonacci', {'n': tree_n}, use_memoization=use_memo
                        )
                    elif detected_algo == 'mergesort':
                        # Modo desde arreglo para mostrar hojas con valores
                        ms_params = {'n': tree_n}
                        if st.session_state.get('ms_mode') == 'Desde arreglo':
                            try:
                                arr_ms = [int(x.strip()) for x in (st.session_state.arr_val or "").split(',') if x.strip() != ""]
                                if len(arr_ms) >= 1:
                                    ms_params = {'array': arr_ms}
                                else:
                                    st.info("Ingresa un arreglo válido (ej.: 5,3,8,1,9). Usando modo balanceado.")
                            except Exception:
                                st.info("No se pudo leer el arreglo. Usando modo balanceado.")
                        result = generate_recursion_tree_visualization('mergesort', ms_params)
                    elif detected_algo == 'quicksort':
                        # Si el usuario elige desde arreglo, intentar parsear el arreglo actual
                        pivot_map = {
                            'Último': 'last',
                            'Primero': 'first',
                            'Mediana de tres': 'median3'
                        }
                        pivot_sel = pivot_map.get(st.session_state.get('qs_pivot', 'Último'), 'last')
                        params = {'n': tree_n, 'pivot': pivot_sel}
                        if st.session_state.get('qs_mode') == 'Desde arreglo':
                            try:
                                arr_q = [int(x.strip()) for x in (st.session_state.arr_val or "").split(',') if x.strip() != ""]
                                if len(arr_q) >= 1:
                                    params = {'array': arr_q, 'pivot': pivot_sel}
                                else:
                                    st.info("Ingresa un arreglo válido (ej.: 5,3,8,1,9). Usando modo balanceado.")
                            except Exception:
                                st.info("No se pudo leer el arreglo. Usando modo balanceado.")
                        result = generate_recursion_tree_visualization('quicksort', params)
                    elif detected_algo == 'hanoi':
                        result = generate_recursion_tree_visualization(
                            'hanoi', {'n': tree_n}
                        )
                    elif detected_algo == 'knapsack':
                        # Modo automático o entrada personalizada
                        st.radio(
                            "Modo de Mochila 0/1:",
                            ["Automático (n items)", "Desde items"],
                            index=0,
                            key="kn_mode"
                        )
                        kn_params = {'items': [(i+1, i*2+1) for i in range(tree_n)], 'capacity': tree_n * 2}
                        if st.session_state.get('kn_mode') == 'Desde items':
                            # Inputs para items y capacidad
                            st.text_input("Items (peso:valor, ...)", value=st.session_state.get('knap_items_txt', '2:3,3:4,4:5,5:6'), key='knap_items_txt')
                            st.number_input("Capacidad", min_value=1, max_value=200, value=st.session_state.get('knap_cap', 8), key='knap_cap')
                            try:
                                pairs = []
                                for chunk in (st.session_state.knap_items_txt or '').split(','):
                                    chunk = chunk.strip()
                                    if not chunk:
                                        continue
                                    w, v = chunk.split(':')
                                    pairs.append((int(w.strip()), int(v.strip())))
                                if pairs:
                                    kn_params = {'items': pairs, 'capacity': int(st.session_state.knap_cap)}
                                else:
                                    st.info("Especifica items como 'peso:valor' separados por coma. Usando modo automático.")
                            except Exception:
                                st.info("No se pudo leer los items/capacidad. Usando modo automático.")
                        result = generate_recursion_tree_visualization('knapsack', kn_params, use_memoization=use_memo)
                    elif detected_algo == 'nqueens':
                        # Generar árbol de N-Reinas con podas visuales
                        nq_max_nodes = st.slider("Máx. nodos", 20, 200, st.session_state.get('nq_max_nodes', 60), key='nq_max_nodes')
                        solutions, nodes, edges, tree_stats = generate_nqueens_tree(tree_n, max_nodes=nq_max_nodes)
                        dot_code = tree_to_dot(nodes, edges, f"N-Reinas (n={tree_n}) - Backtracking", show_pruned=use_memo)
                        result = {
                            'dot_code': dot_code,
                            'stats': {
                                'n': tree_n,
                                'soluciones': len(solutions),
                                'nodos_explorados': tree_stats['explored'],
                                'nodos_podados': tree_stats['pruned'],
                                'eficiencia_poda': f"{(tree_stats['pruned'] / max(tree_stats['explored'] + tree_stats['pruned'], 1)) * 100:.1f}%",
                                'complejidad': 'O(N!)'
                            },
                            'solutions': solutions
                        }
                    elif detected_algo == 'factorial':
                        result = generate_recursion_tree_with_pruning(entrada_txt, tree_n, use_memo)
                    elif detected_algo == 'minimax':
                        mm_params = {
                            'depth': st.session_state.get('mm_depth', 3),
                            'branching': st.session_state.get('mm_branch', 2),
                            'alpha_beta': st.session_state.get('mm_ab', True)
                        }
                        result = generate_recursion_tree_visualization('minimax', mm_params)
                        # Fallback si módulo cacheado no reconoce minimax
                        if result.get('error') and 'minimax' in result['error']:
                            if generate_minimax_tree_fn:
                                nodes, edges, mm_stats = generate_minimax_tree_fn(
                                    mm_params['depth'], mm_params['branching'], mm_params['alpha_beta']
                                )
                                dot_code = tree_to_dot(nodes, edges, f"Minimax (prof={mm_params['depth']}, b={mm_params['branching']})" + (" α-β" if mm_params['alpha_beta'] else ""))
                                result = {
                                    'dot_code': dot_code,
                                    'stats': mm_stats,
                                    'nodes': nodes,
                                    'edges': edges,
                                    'title': 'Minimax'
                                }
                            else:
                                result = {
                                    'dot_code': '',
                                    'stats': {},
                                    'nodes': [],
                                    'edges': [],
                                    'title': 'Minimax',
                                    'error': 'Función generate_minimax_tree no disponible tras recarga.'
                                }
                    elif detected_algo == 'tspbb':
                        tsp_params = {
                            'cities': st.session_state.get('tsp_n', 5),
                            'bound_pruning': st.session_state.get('tsp_bound', True)
                        }
                        result = generate_recursion_tree_visualization('tspbb', tsp_params)
                    elif detected_algo in ['jobs_bb', 'generic_bb']:
                        # No generar árbol para estos algoritmos B&B
                        result = {
                            'dot_code': '',
                            'stats': {},
                            'error': None
                        }
                        st.info("🌳 La visualización de árbol para **Asignación de Trabajos** y otros algoritmos Branch & Bound genéricos está en desarrollo.")
                        st.markdown("""
                        **Características del algoritmo:**
                        - Explora el espacio de soluciones usando una cola de prioridad
                        - Poda ramas cuya cota superior no supera la mejor solución actual
                        - Complejidad: O(2ⁿ) en el peor caso, pero la poda reduce significativamente
                        """)
                    else:
                        result = generate_recursion_tree_with_pruning(entrada_txt, tree_n, use_memo)
                    
                    if 'error' in result and result['error']:
                        st.warning(result['error'])
                    elif result.get('dot_code'):
                        # Mostrar estadísticas con colores por algoritmo
                        st.markdown("#### 📊 Estadísticas del Árbol")
                        stats = result.get('stats', {})
                        
                        if stats:
                            # Para N-Reinas, mostrar solo las estadísticas relevantes
                            if detected_algo == 'nqueens':
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("🎯 Soluciones", stats.get('soluciones', 0))
                                with col2:
                                    st.metric("📍 Explorados", stats.get('nodos_explorados', 0))
                                with col3:
                                    st.metric("✂️ Podados", stats.get('nodos_podados', 0))
                                with col4:
                                    st.metric("⚡ Eficiencia", stats.get('eficiencia_poda', '0%'))
                                    st.caption("Rojo punteado = rama podada por conflicto")
                            elif detected_algo == 'tspbb':
                                # Estadísticas especiales para TSP
                                col1, col2, col3, col4 = st.columns(4)
                                with col1:
                                    st.metric("🏙️ Ciudades", stats.get('ciudades', 0))
                                with col2:
                                    st.metric("📍 Explorados", stats.get('nodos_explorados', 0))
                                with col3:
                                    st.metric("✂️ Podados", stats.get('nodos_podados', 0))
                                with col4:
                                    mejor_costo = stats.get('mejor_costo', '?')
                                    st.metric("💰 Mejor Costo", mejor_costo if mejor_costo else '?')
                                
                                # Mostrar mejor ruta encontrada
                                mejor_ruta = stats.get('mejor_ruta')
                                if mejor_ruta:
                                    ruta_str = ' → '.join(str(c) for c in mejor_ruta)
                                    st.success(f"🛣️ **Mejor ruta:** {ruta_str}")
                            else:
                                # Estadísticas genéricas - filtrar valores no numéricos
                                stats_numericos = {k: v for k, v in stats.items() 
                                                   if isinstance(v, (int, float, str)) and not isinstance(v, bool)
                                                   and k not in ['distancia_matriz', 'mejor_ruta']}
                                num_cols = min(len(stats_numericos), 4) if stats_numericos else 1
                                stat_cols = st.columns(num_cols)
                                for i, (key, value) in enumerate(stats_numericos.items()):
                                    with stat_cols[i % num_cols]:
                                        label = key.replace('_', ' ').title()
                                        st.metric(label, value)
                        
                        # Mostrar soluciones de N-Reinas como tableros
                        if detected_algo == 'nqueens' and result.get('solutions'):
                            solutions = result['solutions']
                            st.markdown("#### 👑 Soluciones Encontradas")
                            
                            sol_cols = st.columns(min(len(solutions), 3))
                            for sol_idx, solution in enumerate(solutions[:6]):  # Máximo 6 soluciones
                                with sol_cols[sol_idx % 3]:
                                    # Crear tablero visual
                                    n = len(solution)
                                    board_html = f'<div style="font-family: monospace; font-size: 14px; margin-bottom: 10px;"><strong>Solución {sol_idx + 1}</strong>: {solution}<br>'
                                    board_html += '<table style="border-collapse: collapse; margin-top: 5px;">'
                                    for row in range(n):
                                        board_html += '<tr>'
                                        for col in range(n):
                                            is_queen = solution[row] == col
                                            bg_color = '#10b981' if is_queen else ('#f3f4f6' if (row + col) % 2 == 0 else '#d1d5db')
                                            content = '👑' if is_queen else ''
                                            board_html += f'<td style="width: 28px; height: 28px; text-align: center; background: {bg_color}; border: 1px solid #9ca3af;">{content}</td>'
                                        board_html += '</tr>'
                                    board_html += '</table></div>'
                                    st.markdown(board_html, unsafe_allow_html=True)
                            
                            if len(solutions) > 6:
                                st.info(f"📊 Se encontraron {len(solutions)} soluciones en total. Mostrando las primeras 6.")
                        
                        # Comparación si hay podas (badge y explicación)
                        if use_memo and stats.get('nodos_podados', 0) > 0:
                            podados = stats.get('nodos_podados', 0)
                            explorados = stats.get('nodos_explorados', stats.get('total_nodos', 1))
                            ahorro = (podados / max(explorados + podados, 1)) * 100
                            
                            if detected_algo == 'nqueens':
                                st.markdown(f"""
                                <div style="background: linear-gradient(135deg, rgb(254, 226, 226), rgb(254, 202, 202))); 
                                            border-radius: 12px; padding: 1rem; margin: 1rem 0;
                                            border-left: 4px solid #ef4444;">
                                    <strong>✂️ Eficiencia del Backtracking:</strong><br>
                                    • Nodos podados por conflictos: <strong>{podados}</strong><br>
                                    • Ahorro de exploración: <strong>~{ahorro:.0f}%</strong><br>
                                    • Sin poda tendríamos: O(N^N) = {tree_n}^{tree_n} = {tree_n**tree_n} nodos<br>
                                    • Con poda: O(N!) ≈ {math.factorial(tree_n)} nodos máximo
                                </div>
                                """, unsafe_allow_html=True)
                            else:
                                st.markdown(f"""
                                <div style="background: linear-gradient(135deg, rgb(47 84 255), rgb(214 6 6))); 
                                            border-radius: 12px; padding: 1rem; margin: 1rem 0;
                                            border-left: 4px solid #ef4444;">
                                    <strong>🔴 Ahorro por Memoización:</strong><br>
                                    • Nodos podados: <strong>{podados}</strong><br>
                                    • Llamadas evitadas: <strong>~{ahorro:.0f}%</strong> del árbol original<br>
                                    • Sin memo: {stats.get('complejidad_sin_memo', 'O(2^n)')}<br>
                                    • Con memo: {stats.get('complejidad_con_memo', 'O(n)')}
                                </div>
                                """, unsafe_allow_html=True)
                        
                        # Mostrar código DOT
                        st.markdown("#### 🔀 Código DOT (Graphviz)")
                        st.code(result['dot_code'], language="dot")
                        
                        st.markdown('''
                        <div class="info-banner">
                            📌 <strong>Copia el código y visualízalo en:</strong><br>
                            <a href='https://dreampuf.github.io/GraphvizOnline/' target='_blank'>🔗 Graphviz Online</a> |
                            <a href='https://edotor.net/' target='_blank'>🔗 Edotor</a> |
                            <a href='https://viz-js.com/' target='_blank'>🔗 Viz.js</a>
                        </div>
                        ''', unsafe_allow_html=True)
                    
                except Exception as e:
                    st.error(f"Error generando árbol: {e}")
            else:
                # No se detectó algoritmo recursivo compatible
                st.info("""
                    👆 **Carga un algoritmo recursivo desde los ejemplos** para ver su árbol.
                    
                    Algoritmos soportados:
                    - 👑 **N-Reinas** (Backtracking con podas)
                    - 🔢 **Fibonacci** (recursivo o DP)
                    - 🔀 **Merge Sort** / QuickSort
                    - 🗼 **Torres de Hanoi**
                    - 🎒 **Mochila 0/1**
                    - 📐 **Factorial**
                    
                    💡 Usa el selector de ejemplos en la barra lateral.
                """)
        
        with tabs[3]:
            if mostrar_diagramas:
                try:
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("#### 📊 Diagrama de Flujo")
                        flow_dot = pseudocode_to_flowchart_dot(pseudo)
                        try:
                            st.graphviz_chart(flow_dot)
                        except Exception:
                            st.code(flow_dot, language="dot")
                            st.caption("⚠️ No se pudo renderizar. Copia el código DOT.")
                    with c2:
                        st.markdown("#### 🌳 Árbol de Recursión")
                        # Detectar recursión de forma más robusta
                        pseudo_up = pseudo.upper()
                        tiene_recursion = any(k in pseudo_up for k in ["LLAMAR", "RECURSIVO", "RECURSIVE", "CALL(", "LLAMADA("])
                        if tiene_recursion:
                            rec_dot = pseudocode_to_recursion_tree_dot(pseudo)
                            try:
                                st.graphviz_chart(rec_dot)
                            except Exception:
                                st.code(rec_dot, language="dot")
                                st.caption("⚠️ No se pudo renderizar. Copia el código DOT.")
                        else:
                            st.info("Sin recursión detectada en el pseudocódigo.")
                    
                    with st.expander("📝 Ver código DOT"):
                        st.code(flow_dot, language="dot")
                        if tiene_recursion:
                            st.code(rec_dot, language="dot")
                except Exception as e:
                    st.warning(f"Error generando diagramas: {e}")
            else:
                st.info("👆 Activa diagramas en la barra lateral.")
        
        with tabs[4]:
            if validar_llm and llm_model == "✨ Google Gemini" and llm_api_key:
                try:
                    gemini = GeminiClient(llm_api_key)
                    analyzer = ComplexityAnalyzer()
                    comp = analyzer.analyze(pseudo)
                    
                    with st.spinner("🤖 Consultando Gemini..."):
                        result = gemini.validate_analysis(pseudo, comp)
                    st.markdown(result)
                except Exception as e:
                    st.warning(f"Error: {e}")
            else:
                st.info("👆 Configura Gemini y activa validación IA.")
        
        with tabs[5]:
            st.markdown("### 💬 Chat con Gemini IA")
            st.caption("Pregunta sobre algoritmos, complejidad, o pide explicaciones del código analizado.")
            
            if llm_model == "✨ Google Gemini" and llm_api_key:
                # Mostrar historial de chat
                chat_container = st.container()
                with chat_container:
                    for role, text in st.session_state.chat_history:
                        if role == "user":
                            st.markdown(f'''
                            <div style="background:{COLORS['surface']};border:1px solid {COLORS['border']};
                                        border-radius:12px;padding:0.8rem 1rem;margin:0.5rem 0;text-align:right;">
                                <span style="color:{COLORS['primary']};font-weight:600;">Tú:</span>
                                <span style="color:{COLORS['text_primary']};">{text}</span>
                            </div>''', unsafe_allow_html=True)
                        else:
                            st.markdown(f'''
                            <div style="background:#1a1a2e;border:1px solid {COLORS['secondary']};
                                        border-radius:12px;padding:0.8rem 1rem;margin:0.5rem 0;">
                                <span style="color:{COLORS['secondary']};font-weight:600;">🤖 Gemini:</span>
                                <div style="color:{COLORS['text_primary']};margin-top:0.3rem;">{text}</div>
                            </div>''', unsafe_allow_html=True)
                
                # Preguntas sugeridas
                st.markdown("**💡 Preguntas sugeridas:**")
                col_s1, col_s2 = st.columns(2)
                with col_s1:
                    if st.button("📝 Explica este algoritmo", use_container_width=True, key="sug1"):
                        st.session_state.suggested_q = f"Explica paso a paso cómo funciona este algoritmo:\n{pseudo[:500]}"
                    if st.button("📈 ¿Cómo optimizarlo?", use_container_width=True, key="sug3"):
                        st.session_state.suggested_q = f"¿Cómo podría optimizar este algoritmo?\n{pseudo[:500]}"
                with col_s2:
                    if st.button("⏱️ ¿Por qué tiene esta complejidad?", use_container_width=True, key="sug2"):
                        analyzer_chat = ComplexityAnalyzer()
                        comp_chat = analyzer_chat.analyze(pseudo)
                        st.session_state.suggested_q = f"Explica por qué este algoritmo tiene complejidad {comp_chat.get('O', 'desconocida')}:\n{pseudo[:500]}"
                    if st.button("🎯 Ejemplo con datos", use_container_width=True, key="sug4"):
                        st.session_state.suggested_q = f"Dame un ejemplo paso a paso de cómo funcionaría este algoritmo con datos concretos:\n{pseudo[:500]}"
                
                # Entrada de chat
                default_val = st.session_state.get('suggested_q', '')
                if default_val:
                    st.session_state.pop('suggested_q', None)
                
                user_input = st.text_area(
                    "Escribe tu pregunta:",
                    value=default_val,
                    height=100,
                    key=f"chat_input_{st.session_state.chat_input_key}",
                    placeholder="Ej: ¿Por qué QuickSort tiene complejidad O(n log n) en promedio?"
                )
                
                col_send, col_clear = st.columns([3, 1])
                with col_send:
                    send_btn = st.button("📨 Enviar", use_container_width=True, type="primary")
                with col_clear:
                    if st.button("🗑️ Limpiar", use_container_width=True):
                        st.session_state.chat_history = []
                        st.session_state.chat_input_key += 1
                        st.rerun()
                
                if send_btn and user_input.strip():
                    try:
                        gemini_chat = GeminiClient(llm_api_key)
                        st.session_state.chat_history.append(("user", user_input.strip()))
                        
                        # Crear prompt con contexto del algoritmo
                        context_prompt = f"""Eres un asistente experto en análisis de algoritmos y complejidad computacional.
Contexto: El usuario está analizando este pseudocódigo:
```
{pseudo[:1000]}
```

Responde de forma clara, didáctica y en español."""
                        
                        with st.spinner("🤖 Pensando..."):
                            # Usar el método chat con historial
                            full_history = [("system", context_prompt)] + st.session_state.chat_history[:-1]
                            response = gemini_chat.chat(user_input.strip(), full_history)
                        
                        st.session_state.chat_history.append(("assistant", response))
                        st.session_state.chat_input_key += 1
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error al comunicarse con Gemini: {e}")
                
                # Info sobre historial
                if st.session_state.chat_history:
                    st.caption(f"💬 {len(st.session_state.chat_history)} mensajes en la conversación")
            else:
                st.warning("""
                🔑 **Configura Gemini para usar el chat:**
                1. En la barra lateral, selecciona **✨ Google Gemini**
                2. Ingresa tu API Key (obténla gratis en [Google AI Studio](https://aistudio.google.com/app/apikey))
                3. O configura `GEMINI_API_KEY` en tu archivo `.env`
                """)
    
    # Footer
    st.markdown("---")
    st.markdown("""<div style="text-align:center;color:#6b7280;padding:1rem;">
        <b>Analizador de Complejidades Algorítmicas</b><br>
        Universidad de Caldas • Ingeniería de Sistemas • 2025
    </div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
