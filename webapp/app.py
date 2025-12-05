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
        tree_to_dot,
        generate_generic_recursion_tree  # Árboles recursivos genéricos - Jorge García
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
    from src.utils.real_executor import RealAlgorithmExecutor, get_algoritmos_disponibles
except ImportError as e:
    st.error(f"Error al importar módulos: {e}")
    st.stop()

# Importar componentes refactorizados
from components.styles import COLORS, COMPLEXITY_STYLES, get_complexity_style, get_css
from components.charts import generate_comparison_chart, generate_single_chart
from components.algorithms import detectar_algoritmo as _detectar_algoritmo, obtener_casos_complejidad as _obtener_casos_complejidad
from components.gemini_client import GeminiClient
from components.advanced_tracing import (
    COMPLEJIDAD_ORDENAMIENTO,
    _quicksort_seguimiento,
    _mergesort_seguimiento,
    _bubblesort_seguimiento,
    _insertionsort_seguimiento,
    _selectionsort_seguimiento,
    _busqueda_binaria_seguimiento,
    _fibonacci_dp_seguimiento,
    _bfs_seguimiento,
    _dfs_seguimiento,
    _dijkstra_seguimiento,
    _lineas_ensamblaje_seguimiento,
    _lcs_seguimiento,
    _matriz_encadenada_seguimiento,
    _mochila_seguimiento,
    _generar_grafo_bfs_dfs,
)

# Cargar variables de entorno desde .env (opcional, no subir .env a git)
load_dotenv()

GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    pass


# COLORS, COMPLEXITY_STYLES, get_complexity_style ahora vienen de components.styles
# generate_comparison_chart, generate_single_chart ahora vienen de components.charts
# GeminiClient ahora viene de components.gemini_client
# Funciones de seguimiento ahora vienen de components.advanced_tracing


def load_example(filename: str) -> str:
    try:
        path = os.path.join(os.path.dirname(__file__), '..', filename)
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    except:
        return ""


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
    
    # Sidebar - REORGANIZADO: Ejemplos primero (punto de entrada más común)
    with st.sidebar:
        # ===== EJEMPLOS PRIMERO =====
        st.markdown("## 📂 Ejemplos de Algoritmos")
        st.caption("Selecciona un algoritmo para ver su análisis")
        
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
            "📊 Ordenamientos Simples": {
                "Burbuja - O(n²)": {
                    "archivo": "tests/ejemplos/burbuja.txt",
                    "desc": "Compara e intercambia elementos adyacentes. Simple pero ineficiente."
                },
                "Inserción - O(n²)": {
                    "archivo": "tests/ejemplos/insercion.txt",
                    "desc": "Inserta cada elemento en su posición correcta. Bueno para datos casi ordenados."
                },
                "Selección - O(n²)": {
                    "archivo": "tests/ejemplos/seleccion.txt",
                    "desc": "Selecciona el mínimo en cada pasada. Mínimo de intercambios."
                },
                "HeapSort - O(n log n)": {
                    "archivo": "tests/ejemplos/heap_sort.txt",
                    "desc": "Usa un heap binario para ordenar. In-place y estable en tiempo."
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
            "📝 Evaluación (Algoritmos XXX)": {
                "XXX1 - Verificar Primo - O(n)": {
                    "archivo": "tests/ejemplos/xxx1_primo.txt",
                    "desc": "Recursión lineal: T(n) = T(n-1) + O(1). Verifica si num1 es divisible por num2...1."
                },
                "XXX2 - Par/Impar Mutua - O(n)": {
                    "archivo": "tests/ejemplos/xxx2_mutuamente_recursivo.txt",
                    "desc": "Recursión mutua: XXX21↔XXX22. T(n) = T(n-1) + O(1). Determina paridad."
                },
                "XXX3 - MCD Euclides - O(log n)": {
                    "archivo": "tests/ejemplos/xxx3_mcd_euclides.txt",
                    "desc": "Algoritmo de Euclides. Reduce b a (a MOD b). Complejidad logarítmica."
                },
                "CP - Contar Pares - O(n)": {
                    "archivo": "tests/ejemplos/xxx4_contar_pares.txt",
                    "desc": "Ciclo simple de 1 a n. Cuenta elementos pares en arreglo."
                },
            },
            "🧪 Pruebas Sustentación (Jorge García)": {
                "Prueba1 - XXX1 Divisibilidad - O(n)": {
                    "archivo": "tests/ejemplos/Prueba1.txt",
                    "desc": "Recursión lineal: verifica si num1 es divisible por num2. T(n)=T(n-1)+O(1)"
                },
                "Prueba2 - XXX21/XXX22 Mutua - O(n)": {
                    "archivo": "tests/ejemplos/Prueba2.txt",
                    "desc": "Recursión mutua entre XXX21 y XXX22. Determina paridad de n."
                },
                "Prueba3 - XXX3 Euclides MCD - O(log n)": {
                    "archivo": "tests/ejemplos/Prueba3.txt",
                    "desc": "Algoritmo de Euclides para MCD. T(n)=T(n mod m)+O(1). Complejidad logarítmica."
                },
                "Prueba4 - CP Contar Pares - O(n)": {
                    "archivo": "tests/ejemplos/prueba4.txt",
                    "desc": "Ciclo PARA que cuenta números pares en arreglo. Demuestra conteo OPD."
                },
                "Prueba5 - Imprimir Pares - O(n)": {
                    "archivo": "tests/ejemplos/prueba5.txt",
                    "desc": "Ciclo PARA con condicional. Imprime números y marca pares."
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
        
        # ===== CONFIGURACIÓN (colapsable) =====
        st.markdown("---")
        with st.expander("⚙️ Configuración Avanzada", expanded=False):
            st.markdown("##### 📐 Método de Análisis")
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
            
            st.markdown("##### 🤖 Modelo de IA")
            modelos = ["📊 Análisis Local"]
            if GEMINI_AVAILABLE:
                modelos.insert(0, "✨ Google Gemini")
            llm_model = st.selectbox("Modelo", modelos, label_visibility="collapsed")
            
            llm_api_key = ""
            if llm_model == "✨ Google Gemini":
                llm_api_key = os.getenv("GEMINI_API_KEY", "")
                if llm_api_key:
                    st.success("✅ API Key desde `.env`")
                else:
                    st.warning("⚠️ Configura `GEMINI_API_KEY` en `.env`")
                    st.markdown("<small><a href='https://aistudio.google.com/app/apikey'>🔗 Obtener API Key</a></small>", unsafe_allow_html=True)
        
        # ===== VISUALIZACIONES =====
        st.markdown("---")
        st.markdown("#### 📊 Mostrar")
        col_v1, col_v2 = st.columns(2)
        with col_v1:
            mostrar_grafico = st.checkbox("Gráficos", True)
            mostrar_traza = st.checkbox("Traza", True)
        with col_v2:
            mostrar_comparacion = st.checkbox("Comparar", True)
            mostrar_diagramas = st.checkbox("Diagramas", True)
        validar_llm = st.checkbox("🤖 Validar con IA", False)
    
    # ===== ÁREA PRINCIPAL =====
    # Layout responsivo: entrada arriba, resultados abajo para mejor lectura
    
    st.markdown("### 📝 Código del Algoritmo")
    
    # Diseño de dos columnas para entrada compacta
    col_in, col_btn = st.columns([4, 1])
        
    with col_in:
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
            height=220,
            placeholder="Escribe o pega tu pseudocódigo aquí...",
            label_visibility="collapsed"
        )
    
    with col_btn:
        st.markdown("<br>", unsafe_allow_html=True)  # Espaciado
        if st.button("🚀 Analizar", use_container_width=True, type="primary", help="Ctrl+Enter"):
            st.session_state.analyzed = True
        st.caption("💡 Ejemplos en el menú lateral")
    
    # ===== ZONA DE RESULTADOS =====
    if st.session_state.get("analyzed") and st.session_state.input_text.strip():
        st.markdown("---")
        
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
                
                # Pseudocódigo colapsado
                with st.expander("📄 Ver Pseudocódigo Procesado", expanded=False):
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
                
                # Problema detectado y técnica usada
                det_id, det_nombre = _detectar_algoritmo(pseudo)
                
                # ===== SECCIÓN 1: INFORMACIÓN DEL ANÁLISIS =====
                col_info1, col_info2 = st.columns(2)
                with col_info1:
                    st.markdown(f'''<div class="info-banner">
                        🧩 <strong>Algoritmo:</strong> {det_nombre}
                    </div>''', unsafe_allow_html=True)
                with col_info2:
                    if tecnica_analisis != "🤖 Automático":
                        st.info(f"🔬 Técnica: {tecnica_analisis.split(' ', 1)[1]}")
                    else:
                        st.info("🤖 Técnica: Automática")
                
                # ===== SECCIÓN 2: ERRORES DETECTADOS (Siempre visible) =====
                st.markdown("### ⚠️ Errores Detectados")
                errores_encontrados = []
                
                # Validar estructura del pseudocódigo
                lineas_codigo = pseudo.strip().split('\n')
                tiene_algoritmo = any('ALGORITMO' in l.upper() for l in lineas_codigo)
                # =====================================================
                # Validación de sintaxis - Soporta gramática Pascal y Español
                # Autor: Jorge Iván García Torres - Diciembre 2025
                # Pascal: begin/end, for/to/do, while/do, if/then/else
                # Español: INICIO/FIN, PARA/HASTA/HACER, MIENTRAS, SI/ENTONCES
                # =====================================================
                tiene_inicio = any('INICIO' in l.upper() or 'BEGIN' in l.upper() for l in lineas_codigo)
                tiene_fin = any(l.strip().upper() in ('FIN', 'END') for l in lineas_codigo)
                
                # Contar estructuras de control (Pascal + Español)
                # FOR loops: "for ... to ... do" o "PARA ... HASTA ... HACER"
                count_for = sum(1 for l in lineas_codigo if 
                    ('FOR ' in l.upper() and ' TO ' in l.upper()) or
                    ('PARA ' in l.upper() or l.strip().upper().startswith('PARA')))
                # Los ciclos FOR en Pascal terminan con END, no necesitan FIN_PARA específico
                count_end = sum(1 for l in lineas_codigo if l.strip().upper() in ('END', 'FIN_PARA', 'FIN PARA'))
                
                # WHILE loops: "while ... do" o "MIENTRAS"
                count_while = sum(1 for l in lineas_codigo if 'WHILE ' in l.upper() or 'MIENTRAS ' in l.upper())
                count_fin_while = sum(1 for l in lineas_codigo if 
                    'FIN_MIENTRAS' in l.upper() or 'FIN MIENTRAS' in l.upper() or
                    l.strip().upper() == 'END')
                
                # IF conditionals: "if ... then" o "SI ... ENTONCES"
                count_if = sum(1 for l in lineas_codigo if 
                    ('IF ' in l.upper() and ' THEN' in l.upper()) or
                    ((' SI ' in l.upper() or l.strip().upper().startswith('SI ')) and 'ENTONCES' in l.upper()))
                count_fin_si = sum(1 for l in lineas_codigo if 
                    'FIN_SI' in l.upper() or 'FIN SI' in l.upper() or
                    l.strip().upper() == 'END')
                
                # Verificar errores de estructura
                if not tiene_algoritmo:
                    errores_encontrados.append(("⚠️", "Falta declaración ALGORITMO", "Se recomienda iniciar con 'ALGORITMO nombre'"))
                if not tiene_inicio:
                    errores_encontrados.append(("⚠️", "Falta palabra clave INICIO/BEGIN", "Se recomienda usar 'begin' o 'INICIO' después de la declaración"))
                if not tiene_fin:
                    errores_encontrados.append(("⚠️", "Falta palabra clave FIN/END", "Se recomienda cerrar con 'end' o 'FIN'"))
                
                # Mostrar errores o éxito
                if errores_encontrados:
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #3d1a1a 0%, #2d0f0f 100%); 
                                border: 2px solid #5a2d2d; border-radius: 12px; padding: 1rem; margin-bottom: 1rem;">
                        <div style="color: #f87171; font-weight: 700; font-size: 1rem; margin-bottom: 0.5rem;">
                            ⚠️ Se encontraron {len(errores_encontrados)} problema(s)
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                    
                    for icono, titulo, detalle in errores_encontrados:
                        color_borde = "#ef4444" if icono == "❌" else "#f59e0b"
                        st.markdown(f'''
                        <div style="background: {COLORS['surface']}; border-left: 4px solid {color_borde}; 
                                    padding: 0.6rem 1rem; margin: 0.3rem 0; border-radius: 0 8px 8px 0;">
                            <span style="font-size: 1rem;">{icono}</span>
                            <strong style="color: {COLORS['text_primary']};">{titulo}</strong>
                            <div style="color: {COLORS['text_secondary']}; font-size: 0.8rem; margin-top: 0.2rem;">{detalle}</div>
                        </div>
                        ''', unsafe_allow_html=True)
                else:
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #1a3d1a 0%, #0f2d0f 100%); 
                                border: 2px solid #2d5a2d; border-radius: 12px; padding: 1rem; text-align: center;">
                        <div style="font-size: 2rem;">✅</div>
                        <div style="color: #4ade80; font-weight: 700; font-size: 1rem;">Sin Errores Detectados</div>
                        <div style="color: #86efac; font-size: 0.8rem;">El pseudocódigo tiene una estructura válida</div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # ===== SECCIÓN 3: COMPLEJIDAD (Resultado Principal) =====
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
                
                # =====================================================
                # SECCIÓN OPD: Operaciones Básicas Detectadas
                # Autor: Jorge Iván García Torres
                # Fecha: Diciembre 2025
                # Descripción: Muestra el conteo total de operaciones
                # básicas identificadas en el análisis del pseudocódigo
                # =====================================================
                st.markdown("### 🔢 OPD - Operaciones Básicas Detectadas")
                
                opd_total = comp.get("OPD", 0)
                opd_desglose = comp.get("OPD_Desglose", {})
                
                # Tarjeta principal de OPD
                st.markdown(f'''
                <div style="background: linear-gradient(135deg, #1e3a5f 0%, #0f1d2d 100%); 
                            border: 3px solid #3b82f6; border-radius: 16px; padding: 1.5rem; 
                            margin: 1rem 0; text-align: center; box-shadow: 0 4px 15px rgba(59, 130, 246, 0.3);">
                    <div style="color: #60a5fa; font-weight: 600; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 2px;">
                        Total Operaciones Básicas
                    </div>
                    <div style="color: #ffffff; font-size: 3.5rem; font-weight: 800; margin: 0.5rem 0; 
                                text-shadow: 0 0 20px rgba(59, 130, 246, 0.5);">
                        {opd_total}
                    </div>
                    <div style="color: #93c5fd; font-size: 0.85rem;">
                        operaciones detectadas en el pseudocódigo
                    </div>
                </div>
                ''', unsafe_allow_html=True)
                
                # Desglose por tipo de operación
                if opd_desglose:
                    st.markdown("##### 📋 Desglose por Tipo de Operación")
                    
                    # Colores para cada tipo de operación
                    colores_ops = {
                        "CICLO": ("#3b82f6", "🔄"),
                        "CONDICIONAL": ("#f59e0b", "❓"),
                        "ASIGNACION": ("#8b5cf6", "📝"),
                        "RECURSION": ("#ef4444", "🔁"),
                        "RETORNO": ("#10b981", "↩️"),
                        "ESTRUCTURA": ("#ec4899", "📦"),
                        "OPERACION": ("#6b7280", "⚙️")
                    }
                    
                    # Crear columnas para el desglose
                    cols = st.columns(min(len(opd_desglose), 4))
                    for idx, (tipo, cantidad) in enumerate(sorted(opd_desglose.items(), key=lambda x: -x[1])):
                        color, icono = colores_ops.get(tipo, ("#6b7280", "•"))
                        with cols[idx % len(cols)]:
                            st.markdown(f'''
                            <div style="background: {color}20; border: 1px solid {color}; 
                                        border-radius: 8px; padding: 0.8rem; text-align: center; margin: 0.3rem 0;">
                                <div style="font-size: 1.5rem;">{icono}</div>
                                <div style="color: {color}; font-weight: 700; font-size: 1.3rem;">{cantidad}</div>
                                <div style="color: #9ca3af; font-size: 0.7rem; text-transform: uppercase;">{tipo}</div>
                            </div>
                            ''', unsafe_allow_html=True)
                
                # Casos de Complejidad (Mejor, Promedio, Peor)
                alg_id_casos, alg_nombre_casos = _detectar_algoritmo(pseudo)
                casos_info = _obtener_casos_complejidad(alg_id_casos)
                
                if casos_info:
                    st.markdown("### 📊 Análisis por Casos")
                    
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
                    st.caption(f"💡 {casos_info['descripcion']}")
                
                # Gráficos con Plotly (en expander para no ocupar tanto espacio)
                with st.expander("📈 Gráficos de Crecimiento", expanded=False):
                    if mostrar_grafico:
                        fig_single = generate_single_chart(comp.get("O", "O(n)"))
                        fig_single.update_layout(height=350)
                        st.plotly_chart(fig_single, use_container_width=True)

                    if mostrar_comparacion:
                        fig_comp = generate_comparison_chart()
                        fig_comp.update_layout(height=350)
                        st.plotly_chart(fig_comp, use_container_width=True)
                
                # ===== SECCIÓN 4: ECUACIÓN DE RECURRENCIA (Siempre visible) =====
                st.markdown("### 📐 Ecuación de Recurrencia")
                
                recurrencia = comp.get("Relacion_Recurrencia", "")
                tecnica = comp.get("Tecnica_Aplicada", "")
                
                if recurrencia and recurrencia.strip():
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #1a2d4a 0%, #0f1d2d 100%); 
                                border: 2px solid #2d4a6a; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem;">
                        <div style="color: #60a5fa; font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem;">
                            📊 Relación de Recurrencia Detectada
                        </div>
                        <div style="background: #0f172a; border-radius: 8px; padding: 1rem; margin: 0.5rem 0;
                                    font-family: 'Consolas', 'Monaco', monospace; font-size: 1.3rem; 
                                    color: #22d3ee; text-align: center; border: 1px solid #334155;">
                            {recurrencia}
                        </div>
                        <div style="color: #94a3b8; font-size: 0.85rem; margin-top: 0.5rem;">
                            <strong style="color: #60a5fa;">Técnica aplicada:</strong> {tecnica if tecnica else 'Análisis automático'}
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    # Si no hay recurrencia explícita, mostrar la complejidad como ecuación
                    complejidad_o = comp.get("O", "O(n)")
                    st.markdown(f'''
                    <div style="background: linear-gradient(135deg, #2d2d1a 0%, #1d1d0f 100%); 
                                border: 2px solid #4a4a2d; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem;">
                        <div style="color: #fbbf24; font-weight: 700; font-size: 0.9rem; margin-bottom: 0.5rem;">
                            📊 Ecuación de Complejidad
                        </div>
                        <div style="background: #1a1a0f; border-radius: 8px; padding: 1rem; margin: 0.5rem 0;
                                    font-family: 'Consolas', 'Monaco', monospace; font-size: 1.3rem; 
                                    color: #fde68a; text-align: center; border: 1px solid #3d3d1d;">
                            T(n) = {complejidad_o}
                        </div>
                        <div style="color: #a3a390; font-size: 0.85rem; margin-top: 0.5rem;">
                            <strong style="color: #fbbf24;">Tipo:</strong> Algoritmo iterativo (sin recurrencia explícita)
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                
                # Razonamiento (colapsado por defecto)
                if comp.get("Razonamiento"):
                    with st.expander("🧠 Razonamiento del Análisis", expanded=False):
                        for i, p in enumerate(comp["Razonamiento"], 1):
                            st.markdown(f'''
                            <div style="background:{COLORS['surface']}; 
                                        border-left:4px solid {COLORS['secondary']}; padding:0.75rem 1rem; 
                                        margin:0.45rem 0; border-radius:0 8px 8px 0; font-size:0.85rem;">
                                <span style="color:{COLORS['primary']}; font-weight:700;">Paso {i}:</span>
                                <span style="color:{COLORS['text_secondary']};">{p}</span>
                            </div>''', unsafe_allow_html=True)
            
            except Exception as e:
                st.error(f"❌ Error: {e}")
    
    elif st.session_state.get("analyzed") and not st.session_state.input_text.strip():
        st.warning("⚠️ Ingresa un algoritmo para analizar.")
    else:
        st.markdown(f'''<div class="guide-box" role="note" aria-label="Guía inicial">
            <h3 style="color:{COLORS['primary']};">👈 Ingresa tu algoritmo</h3>
            <p style="color:{COLORS['text_secondary']};">Escribe pseudocódigo o selecciona un ejemplo del menú lateral.</p>
            <p style="color:{COLORS['text_secondary']}; font-size: 0.85rem; line-height:1.6; margin-top:1rem;">
                ✅ Complejidad (O, Θ, Ω) &nbsp;•&nbsp; ✅ Gráficos de crecimiento<br>
                ✅ Patrones algorítmicos &nbsp;•&nbsp; ✅ Traza de ejecución<br>
                ✅ Integración con Gemini IA
            </p>
        </div>''', unsafe_allow_html=True)
    
    # Tabs adicionales - REORGANIZADAS con nombres más claros
    if st.session_state.get("analyzed") and st.session_state.input_text.strip():
        st.markdown("---")
        # Reducido de 7 a 5 tabs (fusionando IA + Chat)
        tabs = st.tabs([
            "🎯 Patrón",
            "📍 Traza", 
            "⏱️ Benchmark",
            "🌳 Árboles",
            "🔀 Diagramas",
            "🤖 IA & Chat"
        ])
        
        parser = NaturalLanguageParser()
        entrada_txt = st.session_state.input_text
        pseudo = parser.to_pseudocode(entrada_txt) if not any(k in entrada_txt.upper() for k in ["ALGORITMO", "INICIO"]) else entrada_txt
        
        # ===== TAB 0: PATRÓN =====
        with tabs[0]:
            st.markdown("#### 🎯 Patrón Algorítmico Detectado")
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
                        st.info("🔍 No se detectó un patrón común. El análisis sigue siendo válido.")
            except Exception as e:
                st.warning(f"Error: {e}")
        
        # ===== TAB 1: TRAZA =====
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
                        st.markdown("#### 📋 Tabla de Ejecución (Tiempos Reales)")
                        
                        # Leyenda explicativa de tiempos
                        with st.expander("ℹ️ ¿Cómo se miden los tiempos?", expanded=False):
                            st.markdown("""
                            **Los tiempos mostrados son mediciones REALES** de trabajo computacional proporcional a cada tipo de operación:
                            
                            | Columna | Descripción |
                            |---------|-------------|
                            | **T.Paso (μs)** | Tiempo real de trabajo proporcional al tipo de operación |
                            | **T.Acum (μs)** | Tiempo acumulado desde el inicio hasta este paso |
                            
                            **Costos teóricos base por tipo:**
                            | Tipo | Costo Base | Descripción |
                            |------|------------|-------------|
                            | DECLARACION | 1 μs | Declarar algoritmos y variables |
                            | ASIGNACION | 2 μs | Asignar valores |
                            | CONDICIONAL | 3 μs | Evaluar condiciones IF/ELSE |
                            | ESTRUCTURA | 4 μs | Operaciones de cola/pila |
                            | CICLO | 5 μs | Iniciar/evaluar bucles |
                            | LLAMADA | 15 μs | Llamadas recursivas (push stack) |
                            | RETORNO | 2 μs | Retornar valores (pop stack) |
                            
                            **Unidades:**
                            - **1 μs** (microsegundo) = 0.000001 segundos
                            - **1 ms** (milisegundo) = 1000 μs
                            
                            > ⚡ Los tiempos reales son proporcionales al costo teórico, permitiendo comparar 
                            > el costo relativo entre tipos de operaciones de forma visual.
                            """)
                        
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
                            tiempo_paso = getattr(p, 'tiempo_paso', 0.0)
                            rows_html += f'''<tr>
                                <td class="c-paso">{p.paso}</td>
                                <td class="c-linea">L{p.linea}</td>
                                <td class="c-tipo" style="font-size:10px; color:#888;">{p.tipo}</td>
                                <td class="c-op">{p.operacion[:45]}</td>
                                <td class="c-vars">{vs[:50]}</td>
                                <td class="c-costo">{tiempo_paso:.2f}</td>
                                <td class="c-costo">{p.costo_acumulado:.2f}</td>
                            </tr>'''
                        
                        st.markdown(f'''
                        <div class="table-wrapper">
                        <table class="trace-table">
                            <thead><tr>
                                <th>Paso</th>
                                <th>Línea</th>
                                <th>Tipo</th>
                                <th>Operación</th>
                                <th>Variables</th>
                                <th>T.Paso (μs)</th>
                                <th>T.Acum (μs)</th>
                            </tr></thead>
                            <tbody>{rows_html}</tbody>
                        </table>
                        </div>
                        ''', unsafe_allow_html=True)
                        
                        if len(pasos) > limite_default and limite != len(pasos):
                            st.info(f"📊 Mostrando {limite}/{len(pasos)} pasos")
                        elif limite == len(pasos) and len(pasos) > limite_default:
                            st.success(f"✅ Mostrando todos los {len(pasos)} pasos")
                        
                        # Desglose detallado de tiempos
                        st.markdown("#### ⏱️ Desglose de Tiempos Reales")
                        
                        tiempo_total = pasos[-1].costo_acumulado if pasos else 0
                        tiempo_promedio = tiempo_total / len(pasos) if pasos else 0
                        tiempo_max = max((getattr(p, 'tiempo_paso', 0) for p in pasos), default=0)
                        tiempo_min = min((getattr(p, 'tiempo_paso', 0) for p in pasos if getattr(p, 'tiempo_paso', 0) > 0), default=0)
                        
                        # Métricas principales
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("⏱️ Tiempo Total", f"{tiempo_total:.2f} μs", 
                                     delta=f"{tiempo_total/1000:.3f} ms" if tiempo_total >= 1000 else None)
                        with col2:
                            st.metric("📊 Promedio/Paso", f"{tiempo_promedio:.2f} μs")
                        with col3:
                            st.metric("🔺 Paso Más Lento", f"{tiempo_max:.2f} μs")
                        with col4:
                            st.metric("🔻 Paso Más Rápido", f"{tiempo_min:.2f} μs")
                        
                        # Desglose por tipo de operación
                        st.markdown("##### 📈 Tiempo por Tipo de Operación")
                        
                        # Agrupar tiempos por tipo
                        tiempos_por_tipo = {}
                        conteo_por_tipo = {}
                        for p in pasos:
                            tipo = getattr(p, 'tipo', 'OTRO')
                            tiempo = getattr(p, 'tiempo_paso', 0)
                            tiempos_por_tipo[tipo] = tiempos_por_tipo.get(tipo, 0) + tiempo
                            conteo_por_tipo[tipo] = conteo_por_tipo.get(tipo, 0) + 1
                        
                        # Crear tabla de desglose
                        if tiempos_por_tipo:
                            desglose_html = "<table style='width:100%; font-size:13px; border-collapse:collapse;'>"
                            desglose_html += "<tr style='background:#1e1e2e; color:white;'><th style='padding:8px; text-align:left;'>Tipo</th><th style='padding:8px;'>Cantidad</th><th style='padding:8px;'>Tiempo Total</th><th style='padding:8px;'>% del Total</th><th style='padding:8px;'>Promedio</th></tr>"
                            
                            # Colores por tipo
                            colores_tipo = {
                                "CICLO": "#3b82f6",
                                "CONDICIONAL": "#f59e0b", 
                                "LLAMADA": "#ef4444",
                                "RETORNO": "#10b981",
                                "ASIGNACION": "#8b5cf6",
                                "DECLARACION": "#06b6d4",
                                "OPERACION": "#6b7280",
                                "ESTRUCTURA": "#ec4899",
                                "FIN_CICLO": "#64748b"
                            }
                            
                            for tipo, tiempo in sorted(tiempos_por_tipo.items(), key=lambda x: -x[1]):
                                conteo = conteo_por_tipo[tipo]
                                porcentaje = (tiempo / tiempo_total * 100) if tiempo_total > 0 else 0
                                promedio = tiempo / conteo if conteo > 0 else 0
                                color = colores_tipo.get(tipo, "#888")
                                
                                # Barra de progreso visual
                                barra_width = min(porcentaje, 100)
                                barra = f"<div style='background:linear-gradient(90deg, {color} {barra_width}%, #333 {barra_width}%); height:8px; border-radius:4px; margin-top:4px;'></div>"
                                
                                desglose_html += f"""<tr style='border-bottom:1px solid #333;'>
                                    <td style='padding:8px;'><span style='color:{color}; font-weight:bold;'>●</span> {tipo}</td>
                                    <td style='padding:8px; text-align:center;'>{conteo}</td>
                                    <td style='padding:8px; text-align:right;'>{tiempo:.2f} μs</td>
                                    <td style='padding:8px; text-align:center;'>{porcentaje:.1f}%{barra}</td>
                                    <td style='padding:8px; text-align:right;'>{promedio:.2f} μs</td>
                                </tr>"""
                            
                            desglose_html += "</table>"
                            st.markdown(desglose_html, unsafe_allow_html=True)
                        
                        # Resumen final
                        st.markdown("##### 📋 Resumen")
                        mc1, mc2, mc3 = st.columns(3)
                        with mc1:
                            st.metric("Total Pasos", len(pasos))
                        with mc2:
                            ops_count = len(set(p.operacion for p in pasos))
                            st.metric("Ops Únicas", ops_count)
                        with mc3:
                            tipos_count = len(tiempos_por_tipo)
                            st.metric("Tipos de Op.", tipos_count)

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
            # ===== EJECUCIÓN REAL DE ALGORITMOS =====
            st.markdown("### ⏱️ Ejecución Real de Algoritmos")
            st.markdown("""
            <div style="background:#1a1a2e;border:1px solid #16213e;padding:1rem;border-radius:10px;margin-bottom:1rem;">
                <p style="color:#e94560;font-weight:bold;margin:0;">⚡ TIEMPOS REALES</p>
                <p style="color:#a0a0a0;font-size:0.85rem;margin:0.5rem 0 0 0;">
                    Esta sección ejecuta algoritmos <b>realmente en Python</b> y mide tiempos verdaderos.
                    Fibonacci(35) toma ~10 segundos reales, Fibonacci(40) ~1 minuto.
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            # Selector de algoritmo
            algo_real = st.selectbox(
                "Selecciona algoritmo a ejecutar:",
                ["fibonacci", "quicksort", "burbuja", "busqueda_lineal"],
                format_func=lambda x: {
                    "fibonacci": "🔢 Fibonacci Recursivo - O(2^n)",
                    "quicksort": "⚡ QuickSort - O(n log n)", 
                    "burbuja": "🔵 Ordenamiento Burbuja - O(n²)",
                    "busqueda_lineal": "🔍 Búsqueda Lineal - O(n)"
                }.get(x, x),
                key="algo_real_select"
            )
            
            # Parámetros según algoritmo
            col_param1, col_param2 = st.columns(2)
            
            if algo_real == "fibonacci":
                with col_param1:
                    n_fib = st.slider("Valor de n:", 5, 40, 25, 
                                      help="⚠️ n>35 puede tomar más de 10 segundos")
                with col_param2:
                    st.markdown("""
                    **Tiempos estimados:**
                    - n=20: ~0.1s
                    - n=30: ~7s  
                    - n=35: ~30s
                    - n=40: ~5min
                    """)
                params_real = {"n": n_fib}
                
            elif algo_real in ["quicksort", "burbuja"]:
                with col_param1:
                    n_arr = st.slider("Tamaño del arreglo:", 10, 5000, 100,
                                      help="Burbuja es O(n²), usa valores pequeños")
                with col_param2:
                    orden = st.selectbox("Orden inicial:", 
                                         ["aleatorio", "ordenado", "inverso"])
                import random
                if orden == "aleatorio":
                    arr = list(range(n_arr))
                    random.shuffle(arr)
                elif orden == "ordenado":
                    arr = list(range(n_arr))
                else:
                    arr = list(range(n_arr, 0, -1))
                params_real = {"arr": arr}
                
            else:  # busqueda_lineal
                with col_param1:
                    n_busq = st.slider("Tamaño del arreglo:", 100, 1000000, 10000)
                with col_param2:
                    objetivo = st.number_input("Buscar valor:", 0, n_busq, n_busq // 2)
                params_real = {"arr": list(range(n_busq)), "objetivo": objetivo}
            
            # Botón de ejecución
            if st.button("🚀 Ejecutar Algoritmo Real", type="primary", key="btn_exec_real"):
                executor = RealAlgorithmExecutor()
                
                with st.spinner(f"⏳ Ejecutando {algo_real}... (puede tomar varios segundos)"):
                    import time as time_mod
                    inicio_real = time_mod.time()
                    
                    try:
                        if algo_real == "fibonacci":
                            resultado = executor.ejecutar_fibonacci_recursivo(params_real["n"])
                        elif algo_real == "quicksort":
                            resultado = executor.ejecutar_quicksort(params_real["arr"])
                        elif algo_real == "burbuja":
                            resultado = executor.ejecutar_burbuja(params_real["arr"])
                        else:
                            resultado = executor.ejecutar_busqueda_lineal(
                                params_real["arr"], params_real["objetivo"]
                            )
                        
                        fin_real = time_mod.time()
                        tiempo_ejecucion = fin_real - inicio_real
                        
                        # Mostrar resultados
                        st.success(f"✅ Ejecución completada en **{tiempo_ejecucion:.3f} segundos**")
                        
                        # Métricas principales
                        col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                        with col_m1:
                            st.metric("⏱️ Tiempo Real", f"{resultado['tiempo_total_s']:.3f} s")
                        with col_m2:
                            st.metric("📊 Milisegundos", f"{resultado['tiempo_total_ms']:.2f} ms")
                        with col_m3:
                            st.metric("📈 Pasos", f"{resultado['num_pasos']:,}")
                        with col_m4:
                            st.metric("🎯 Complejidad", resultado['complejidad'])
                        
                        # Resultado del algoritmo
                        if algo_real == "fibonacci":
                            st.info(f"🔢 **Resultado:** fib({params_real['n']}) = **{resultado['resultado']:,}**")
                        elif algo_real == "busqueda_lineal":
                            if resultado['resultado'] >= 0:
                                st.info(f"🔍 **Encontrado en posición:** {resultado['resultado']}")
                            else:
                                st.warning("❌ Elemento no encontrado")
                        else:
                            st.info(f"✅ Arreglo ordenado correctamente")
                        
                        # Tabla de pasos (limitada)
                        if resultado['pasos']:
                            with st.expander(f"📋 Ver primeros pasos ({min(50, len(resultado['pasos']))} de {len(resultado['pasos'])})", expanded=False):
                                pasos_html = "<table style='width:100%;font-size:0.8rem;'>"
                                pasos_html += "<tr><th>#</th><th>Operación</th><th>Tipo</th><th>Tiempo</th><th>Acum.</th></tr>"
                                for p in resultado['pasos'][:50]:
                                    pasos_html += f"<tr><td>{p.paso}</td><td>{p.operacion}</td><td>{p.tipo}</td><td>{p.tiempo_paso:.2f}μs</td><td>{p.tiempo_acumulado:.2f}μs</td></tr>"
                                pasos_html += "</table>"
                                st.markdown(pasos_html, unsafe_allow_html=True)
                        
                        # Desglose por tipo
                        tipos_count = {}
                        for p in resultado['pasos']:
                            if p.tipo not in tipos_count:
                                tipos_count[p.tipo] = {"count": 0, "tiempo": 0.0}
                            tipos_count[p.tipo]["count"] += 1
                            tipos_count[p.tipo]["tiempo"] += p.tiempo_paso
                        
                        if tipos_count:
                            st.markdown("#### 📊 Desglose por Tipo de Operación")
                            for tipo, data in sorted(tipos_count.items(), key=lambda x: x[1]["tiempo"], reverse=True):
                                pct = (data["tiempo"] / resultado['tiempo_total_us']) * 100 if resultado['tiempo_total_us'] > 0 else 0
                                st.markdown(f"**{tipo}**: {data['count']} ops | {data['tiempo']:.2f} μs | {pct:.1f}%")
                        
                    except Exception as e:
                        st.error(f"❌ Error en ejecución: {e}")
            
            # Información adicional
            with st.expander("ℹ️ Sobre la ejecución real"):
                st.markdown("""
                **¿Qué hace esta sección?**
                
                A diferencia de la traza simulada, aquí se **ejecuta el algoritmo realmente en Python** 
                y se miden los tiempos con `time.perf_counter()`.
                
                **Algoritmos disponibles:**
                
                | Algoritmo | Complejidad | Tiempo para ver diferencias |
                |-----------|-------------|----------------------------|
                | Fibonacci Recursivo | O(2^n) | n=30-40 (segundos a minutos) |
                | QuickSort | O(n log n) | n=10000+ (milisegundos) |
                | Burbuja | O(n²) | n=1000+ (segundos) |
                | Búsqueda Lineal | O(n) | n=1000000 (milisegundos) |
                
                **Nota:** Los tiempos varían según tu CPU y carga del sistema.
                """)
        
        with tabs[3]:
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
            
            # =====================================================
            # Detección de algoritmos recursivos genéricos
            # Autor: Jorge Iván García Torres - Diciembre 2025
            # Detecta funciones que se llaman a sí mismas (XXX1, XXX21, etc.)
            # =====================================================
            if detected_algo is None:
                import re
                # Buscar definición de función
                func_match = re.search(r'(?:FUNCTION|ALGORITMO|PROCEDURE)\s+(\w+)', codigo_actual)
                if func_match:
                    nombre_funcion = func_match.group(1)
                    # Buscar si se llama a sí misma (patrón: return FUNC(...) o FUNC(...))
                    patron_llamada = rf'\b{nombre_funcion}\s*\('
                    llamadas = re.findall(patron_llamada, codigo_actual)
                    if len(llamadas) > 1:  # Más de 1 = declaración + llamada recursiva
                        detected_algo = 'generic_recursive'
                        algo_name = f"Recursivo Genérico ({nombre_funcion})"
            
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
                    elif detected_algo == 'generic_recursive':
                        # Algoritmo recursivo genérico (pruebas de la profesora)
                        tree_n = st.slider("Valor de n:", 1, 10, 5, key="tree_n_param")
                        st.caption("🔄 Recursión genérica detectada")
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
                    elif detected_algo == 'generic_recursive':
                        # =====================================================
                        # Árbol de recursión genérico - Pruebas de profesora
                        # Autor: Jorge Iván García Torres - Diciembre 2025
                        # =====================================================
                        result = generate_generic_recursion_tree(entrada_txt, tree_n)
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
        
        with tabs[4]:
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
                        # =====================================================
                        # Detección mejorada de recursión
                        # Autor: Jorge Iván García Torres - Diciembre 2025
                        # Detecta: llamadas explícitas Y auto-llamadas de funciones
                        # =====================================================
                        pseudo_up = pseudo.upper()
                        
                        # Método 1: Palabras clave explícitas
                        tiene_recursion_explicita = any(k in pseudo_up for k in ["LLAMAR", "RECURSIVO", "RECURSIVE", "CALL(", "LLAMADA("])
                        
                        # Método 2: Detectar auto-llamadas (función que se llama a sí misma)
                        import re
                        # Buscar nombre de función en declaración
                        func_match = re.search(r'(?:FUNCTION|ALGORITMO|PROCEDURE)\s+(\w+)', pseudo_up)
                        tiene_auto_llamada = False
                        nombre_funcion = None
                        if func_match:
                            nombre_funcion = func_match.group(1)
                            # Buscar si ese nombre aparece como llamada (seguido de paréntesis)
                            patron_llamada = rf'\b{nombre_funcion}\s*\('
                            llamadas = re.findall(patron_llamada, pseudo_up)
                            # Si aparece más de 1 vez (declaración + llamada), es recursivo
                            tiene_auto_llamada = len(llamadas) > 1
                        
                        # Método 3: Detectar "return FUNC(...)" que es patrón recursivo común
                        tiene_return_recursivo = bool(re.search(r'RETURN\s+\w+\s*\(', pseudo_up))
                        
                        tiene_recursion = tiene_recursion_explicita or tiene_auto_llamada or tiene_return_recursivo
                        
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
        
        # ===== TAB 5: IA & CHAT (fusionado) =====
        with tabs[5]:
            st.markdown("### 🤖 Asistente IA & Chat")
            
            # Sección de validación automática
            if validar_llm and llm_model == "✨ Google Gemini" and llm_api_key:
                with st.expander("🔍 Validación Automática del Análisis", expanded=True):
                    try:
                        gemini = GeminiClient(llm_api_key)
                        analyzer = ComplexityAnalyzer()
                        comp = analyzer.analyze(pseudo)
                        
                        with st.spinner("🤖 Consultando Gemini..."):
                            result = gemini.validate_analysis(pseudo, comp)
                        st.markdown(result)
                    except Exception as e:
                        st.warning(f"Error: {e}")
            
            st.markdown("---")
            
            # Sección de chat
            st.markdown("#### 💬 Chat Interactivo")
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
