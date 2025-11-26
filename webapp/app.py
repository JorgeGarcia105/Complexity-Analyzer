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

try:
    from src.parser import NaturalLanguageParser
    from src.complexity import ComplexityAnalyzer
    from src.validator import AlgorithmValidator
    from src.utils.diagram import (
        pseudocode_to_flowchart_dot, 
        pseudocode_to_recursion_tree_dot,
        generate_recursion_tree_visualization,
        generate_recursion_tree_with_pruning,
        generate_nqueens_tree,
        tree_to_dot
    )
    from src.utils.tracer import ExecutionTracer
except ImportError as e:
    st.error(f"Error al importar módulos: {e}")
    st.stop()

GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    pass


# ============ PALETA DE COLORES ARMÓNICA ============
# Basada en una paleta profesional con gradientes suaves
COLORS = {
    "primary": "#1e3a8a",      # Dark Blue
    "primary_light": "#3b82f6",
    "secondary": "#6d28d9",    # Purple  
    "accent": "#0ea5e9",       # Sky
    "success": "#10b981",      # Emerald
    "warning": "#f59e0b",      # Amber
    "danger": "#ef4444",       # Red
    "info": "#22d3ee",         # Cyan
    "neutral": "#64748b",      # Slate
    "bg_gradient": "linear-gradient(135deg, #667eea 0%, #764ba2 100%)",
    "card_bg": "#ffffff",
    "text_primary": "#1f2937",
    "text_secondary": "#6b7280",
}

# Colores para complejidades (escala de eficiencia)
COMPLEXITY_COLORS = {
    "O(1)": {"color": "#10b981", "bg": "#062e27", "label": "Constante - Excelente"},
    "O(log n)": {"color": "#22d3ee", "bg": "#042a2f", "label": "Logarítmica - Muy buena"},
    "O(n)": {"color": "#3b82f6", "bg": "#0b1f3a", "label": "Lineal - Buena"},
    "O(n log n)": {"color": "#6d28d9", "bg": "#130a2b", "label": "Cuasilineal - Aceptable"},
    "O(n²)": {"color": "#f59e0b", "bg": "#2a1902", "label": "Cuadrática - Moderada"},
    "O(n³)": {"color": "#f97316", "bg": "#2a1007", "label": "Cúbica - Costosa"},
    "O(2^n)": {"color": "#ef4444", "bg": "#2b0b0b", "label": "Exponencial - Muy costosa"},
    "O(n!)": {"color": "#dc2626", "bg": "#2c0a0a", "label": "Factorial - Impráctica"},
}


def get_complexity_style(complexity: str) -> dict:
    """Obtiene el estilo visual para una complejidad."""
    c = complexity.upper()
    for key, style in COMPLEXITY_COLORS.items():
        if key.upper().replace(" ", "") in c.replace(" ", ""):
            return style
    return {"color": COLORS["neutral"], "bg": "#f3f4f6", "label": "Desconocida"}


class GeminiClient:
    def __init__(self, api_key: str):
        if not GEMINI_AVAILABLE:
            raise RuntimeError("google-generativeai no está instalado")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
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
            font=dict(size=18, color='#1e293b', family='Arial'),
            x=0.5
        ),
        xaxis=dict(
            title=dict(text='n (tamaño de entrada)', font=dict(color='#334155', size=12)),
            gridcolor='rgba(148, 163, 184, 0.3)',
            linecolor='#64748b',
            tickfont=dict(color='#334155', size=11)
        ),
        yaxis=dict(
            title=dict(text='Operaciones', font=dict(color='#334155', size=12)),
            gridcolor='rgba(148, 163, 184, 0.3)',
            linecolor='#64748b',
            tickfont=dict(color='#334155', size=11)
        ),
        plot_bgcolor='#f1f5f9',
        paper_bgcolor='#e2e8f0',
        legend=dict(
            orientation='h',
            yanchor='bottom',
            y=1.02,
            xanchor='center',
            x=0.5,
            font=dict(size=11, color='#334155'),
            bgcolor='rgba(241, 245, 249, 0.8)'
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
        line=dict(color=color, width=4, shape='spline'),
        marker=dict(
            size=8,
            color=color,
            line=dict(width=2, color='#f1f5f9')
        ),
        hovertemplate='<b>n = %{x}</b><br>Operaciones: %{y:.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text=f'📊 Crecimiento: {name}',
            font=dict(size=18, color=color, family='Arial'),
            x=0.5
        ),
        xaxis=dict(
            title=dict(text='n (tamaño de entrada)', font=dict(color='#334155', size=12)),
            gridcolor='rgba(148, 163, 184, 0.4)',
            linecolor=color,
            linewidth=2,
            tickfont=dict(color='#334155', size=11),
            zeroline=False
        ),
        yaxis=dict(
            title=dict(text='Número de operaciones', font=dict(color='#334155', size=12)),
            gridcolor='rgba(148, 163, 184, 0.4)',
            linecolor=color,
            linewidth=2,
            tickfont=dict(color='#334155', size=11),
            zeroline=False
        ),
        plot_bgcolor='#f1f5f9',
        paper_bgcolor='#e2e8f0',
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
    if "FIBONACCI" in txt:
        return "fibonacci", "Fibonacci"
    if "FACTORIAL" in txt:
        return "factorial", "Factorial"
    if any(k in txt for k in ["HANOI", "TORRES_HANOI"]):
        return "hanoi", "Torres de Hanoi"
    if any(k in txt for k in ["REINAS", "N-REINAS", "NQUEENS"]):
        return "nqueens", "N-Reinas (Backtracking)"
    if "MOCHILA" in txt:
        return "knapsack", "Mochila 0/1"
    if any(k in txt for k in ["BFS", "AMPLITUD"]):
        return "bfs", "BFS (Búsqueda en Amplitud)"
    if any(k in txt for k in ["DFS", "PROFUNDIDAD"]):
        return "dfs", "DFS (Búsqueda en Profundidad)"
    return None, "No detectado"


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
    
    # CSS con paleta armónica
    st.markdown(f"""
    <style>
        .main {{ background: linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%); }}
        
        .header {{
            background: {COLORS['bg_gradient']};
            padding: 1.8rem 2rem;
            border-radius: 16px;
            margin-bottom: 1.5rem;
            box-shadow: 0 10px 40px rgba(99, 102, 241, 0.25);
        }}
        .header h1 {{ color: white; margin: 0; font-size: 1.9rem; font-weight: 700; }}
        .header p {{ color: rgba(255,255,255,0.9); margin: 0.4rem 0 0; }}
        
        .metric-card {{
            background: linear-gradient(135deg, #f8fafc, #eef2ff);
            border-radius: 16px;
            padding: 1.3rem;
            text-align: center;
            box-shadow: 0 4px 20px rgba(0,0,0,0.06);
            transition: all 0.3s ease;
            border: 1px solid #e2e8f0;
            position: relative;
        }}
        .metric-card .chip {{
            position: absolute; top: -10px; right: 12px;
            background: #111827; color: white; font-size: 0.7rem; padding: 4px 8px; border-radius: 999px;
        }}
        .metric-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 12px 30px rgba(0,0,0,0.1);
        }}
        .metric-label {{ 
            color: {COLORS['text_secondary']}; 
            font-size: 0.8rem; 
            text-transform: uppercase; 
            letter-spacing: 1.5px;
            font-weight: 600;
        }}
        .metric-value {{ 
            font-size: 2rem; 
            font-weight: 800; 
            margin: 0.4rem 0;
            letter-spacing: -0.5px;
            color: #0f172a;
        }}
        .metric-desc {{ 
            color: {COLORS['text_secondary']}; 
            font-size: 0.75rem;
            font-weight: 500;
        }}
        
        .chart-container {{
            background: linear-gradient(135deg, #f8fafc, #f1f5f9);
            border-radius: 16px;
            padding: 1.2rem;
            margin: 1.2rem 0;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            border: 1px solid #e2e8f0;
        }}
        
        .info-banner {{
            background: linear-gradient(135deg, {COLORS['accent']}20, {COLORS['primary']}20);
            border-left: 4px solid {COLORS['primary']};
            border-radius: 0 12px 12px 0;
            padding: 1rem 1.3rem;
            margin: 1rem 0;
            color: #1e293b;
        }}
        
        .pattern-card {{
            background: linear-gradient(135deg, #ecfdf5, #d1fae5);
            color: #065f46;
            border-radius: 16px;
            padding: 1.4rem;
            margin: 0.6rem 0;
            box-shadow: 0 4px 20px rgba(16, 185, 129, 0.15);
            border: 1px solid rgba(16, 185, 129, 0.25);
        }}
        
        .step-item {{
            background: linear-gradient(135deg, #6366f115, #8b5cf615);
            border-left: 4px solid {COLORS['primary']};
            padding: 0.85rem 1.1rem;
            margin: 0.4rem 0;
            border-radius: 0 10px 10px 0;
            transition: all 0.2s;
            color: #1f2937;
        }}
        .step-item:hover {{ 
            background: linear-gradient(135deg, #6366f125, #8b5cf625);
            border-left-color: {COLORS['secondary']};
        }}
        .step-item b {{
            color: #4F46E5;
        }}
        
        .timeline-item {{
            background: linear-gradient(135deg, #f8fafc, #f1f5f9);
            border-radius: 12px;
            padding: 1rem;
            margin: 0.5rem 0;
            border-left: 4px solid {COLORS['primary']};
            box-shadow: 0 2px 8px rgba(0,0,0,0.04);
        }}
        
        .stButton > button {{
            background: linear-gradient(135deg, #1e3a8a, #4338ca);
            color: #ffffff;
            border: none;
            padding: 0.8rem 2rem;
            font-size: 1rem;
            font-weight: 600;
            border-radius: 30px;
            box-shadow: 0 4px 15px rgba(17, 24, 39, 0.35);
            transition: all 0.3s ease;
        }}
        .stButton > button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 8px 25px rgba(17, 24, 39, 0.5);
        }}
        
        .badge {{
            display: inline-block;
            padding: 0.3rem 0.8rem;
            border-radius: 20px;
            font-size: 0.75rem;
            font-weight: 600;
            margin: 0.2rem;
        }}
        
        .guide-box {{
            text-align: center;
            padding: 3rem;
            background: linear-gradient(135deg, #f8fafc, #e2e8f0);
            border-radius: 16px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
            border: 2px dashed #cbd5e1;
        }}
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="header">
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
            llm_api_key = st.text_input("API Key", type="password", label_visibility="collapsed", placeholder="Tu API Key de Gemini...")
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
                <div style="background: linear-gradient(135deg, #e0e7ff, #c7d2fe); 
                            border-radius: 8px; padding: 0.75rem; margin: 0.5rem 0;
                            border-left: 3px solid #6366f1; font-size: 0.85rem;">
                    📖 {ejemplo_desc}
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
            if st.button("🚀 Analizar Algoritmo", use_container_width=True):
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
                        st.markdown(f'''<div class="metric-card" style="border-top: 4px solid {o_style['color']};">
                            <div class="metric-label">O (Cota Superior)</div>
                            <div class="metric-value">{comp.get("O","?")}</div>
                            <div class="metric-desc">{o_style['label']}</div>
                            <span class="chip">Superior</span>
                        </div>''', unsafe_allow_html=True)
                    with c2:
                        st.markdown(f'''<div class="metric-card" style="border-top: 4px solid {t_style['color']};">
                            <div class="metric-label">Θ (Cota Ajustada)</div>
                            <div class="metric-value">{comp.get("Theta","?")}</div>
                            <div class="metric-desc">{t_style['label']}</div>
                            <span class="chip">Ajustada</span>
                        </div>''', unsafe_allow_html=True)
                    with c3:
                        st.markdown(f'''<div class="metric-card" style="border-top: 4px solid {w_style['color']};">
                            <div class="metric-label">Ω (Cota Inferior)</div>
                            <div class="metric-value">{comp.get("Omega","?")}</div>
                            <div class="metric-desc">{w_style['label']}</div>
                            <span class="chip">Inferior</span>
                        </div>''', unsafe_allow_html=True)
                    
                    # Interpretación
                    st.markdown(f'''<div class="info-banner">
                        <strong>🎯 Interpretación:</strong> {comp.get('Cota_Fuerte', 'N/A')}
                    </div>''', unsafe_allow_html=True)
                    
                    # Gráficos con Plotly
                    if mostrar_grafico:
                        st.markdown("#### 📊 Gráfico de Crecimiento")
                        fig_single = generate_single_chart(comp.get("O", "O(n)"))
                        st.plotly_chart(fig_single, width='stretch')
                    
                    if mostrar_comparacion:
                        st.markdown("#### 📈 Comparación de Complejidades")
                        fig_comp = generate_comparison_chart()
                        st.plotly_chart(fig_comp, width='stretch')
                    
                    # Razonamiento
                    if comp.get("Razonamiento"):
                        with st.expander("🧠 Razonamiento del Análisis", expanded=True):
                            st.markdown('''
                            <div style="background: linear-gradient(135deg, #f1f5f9, #e2e8f0); border-radius: 12px; padding: 1rem;">
                            ''', unsafe_allow_html=True)
                            for i, p in enumerate(comp["Razonamiento"], 1):
                                st.markdown(f'''
                                <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.1), rgba(139, 92, 246, 0.15)); 
                                            border-left: 4px solid #6366f1; padding: 0.9rem 1.2rem; 
                                            margin: 0.5rem 0; border-radius: 0 10px 10px 0;">
                                    <span style="color: #4f46e5; font-weight: 700;">Paso {i}:</span>
                                    <span style="color: #1e293b;">{p}</span>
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
            st.markdown('''<div class="guide-box">
                <h3 style="color: #374151;">👈 Ingresa tu algoritmo</h3>
                <p style="color: #6b7280;">Escribe pseudocódigo o describe el algoritmo en lenguaje natural.</p>
                <br>
                <p style="color: #6b7280; font-size: 0.9rem;">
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
        tabs = st.tabs(["🎯 Patrón", "📍 Traza", "🌳 Árboles", "🔀 Diagramas", "🤖 IA"])
        
        parser = NaturalLanguageParser()
        entrada_txt = st.session_state.input_text
        pseudo = parser.to_pseudocode(entrada_txt) if not any(k in entrada_txt.upper() for k in ["ALGORITMO", "INICIO"]) else entrada_txt
        
        with tabs[0]:
            try:
                validator = AlgorithmValidator()
                matches = validator.get_all_matches(pseudo)
                
                if matches:
                    for m in matches[:3]:
                        st.markdown(f'''<div class="pattern-card">
                            <h3 style="margin:0;">🎯 {m.nombre}</h3>
                                     <p><span class="badge" style="background:#065f4615;color:#065f46;">{m.confianza:.0%}</span>
                                         <span class="badge" style="background:#065f4615;color:#065f46;">{m.complejidad_esperada}</span></p>
                            <p><b>Técnica:</b> {m.tecnica}</p>
                            <p>{m.descripcion}</p>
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
                    cn, ca = st.columns(2)
                    with cn:
                        st.number_input("Valor de n:", 1, 50, st.session_state.n_val, key="n_val")
                    with ca:
                        st.text_input("Arreglo (para QuickSort u otros):", st.session_state.arr_val, key="arr_val")
                    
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
                        
                        # Header de tabla
                        st.markdown('''
                        <table style="width:100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.08);">
                            <thead>
                                <tr style="background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white;">
                                    <th style="padding: 12px 15px; text-align: left; font-weight: 600;">Paso</th>
                                    <th style="padding: 12px 15px; text-align: left; font-weight: 600;">Línea</th>
                                    <th style="padding: 12px 15px; text-align: left; font-weight: 600;">Operación</th>
                                    <th style="padding: 12px 15px; text-align: left; font-weight: 600;">Variables</th>
                                    <th style="padding: 12px 15px; text-align: right; font-weight: 600;">Costo</th>
                                </tr>
                            </thead>
                            <tbody>
                        ''', unsafe_allow_html=True)
                        
                        for i, p in enumerate(pasos[:15]):
                            vs = ", ".join([f"{k}={v}" for k, v in p.variables.items()]) if p.variables else "—"
                            bg_color = "#f8fafc" if i % 2 == 0 else "#ffffff"
                            st.markdown(f'''
                                <tr style="background: {bg_color}; border-bottom: 1px solid #e5e7eb;">
                                    <td style="padding: 10px 15px; color: #6366f1; font-weight: 700;">{p.paso}</td>
                                    <td style="padding: 10px 15px; color: #6b7280;">L{p.linea}</td>
                                    <td style="padding: 10px 15px; color: #1f2937; font-family: monospace;">{p.operacion[:40]}</td>
                                    <td style="padding: 10px 15px; color: #059669; font-family: monospace;">{vs[:35]}</td>
                                    <td style="padding: 10px 15px; color: #f59e0b; text-align: right; font-weight: 600;">{p.costo_acumulado:.2f}μs</td>
                                </tr>
                            ''', unsafe_allow_html=True)
                        
                        st.markdown('</tbody></table>', unsafe_allow_html=True)
                        
                        if len(pasos) > 15:
                            st.info(f"📊 Mostrando 15/{len(pasos)} pasos")
                        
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
                                st.markdown('''
                                <table style="width:100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 15px rgba(0,0,0,0.08);">
                                    <thead>
                                        <tr style="background: linear-gradient(135deg, #1e3a8a, #6d28d9); color: white;">
                                            <th style="padding: 10px; text-align:left;">Nivel</th>
                                            <th style="padding: 10px; text-align:left;">Subarreglo</th>
                                            <th style="padding: 10px; text-align:left;">Pivote</th>
                                            <th style="padding: 10px; text-align:left;">Menores</th>
                                            <th style="padding: 10px; text-align:left;">=</th>
                                            <th style="padding: 10px; text-align:left;">Mayores</th>
                                            <th style="padding: 10px; text-align:left;">Nota</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                ''', unsafe_allow_html=True)
                                for i, p in enumerate(pasos_q[:20]):
                                    bg = "#f8fafc" if i % 2 == 0 else "#ffffff"
                                    st.markdown(f'''
                                    <tr style="background:{bg}; border-bottom:1px solid #e5e7eb;">
                                        <td style="padding:8px 10px;">{p['nivel']}</td>
                                        <td style="padding:8px 10px;">{p['subarreglo']}</td>
                                        <td style="padding:8px 10px; color:#f59e0b;">{p['pivote'] if p['pivote'] is not None else '—'}</td>
                                        <td style="padding:8px 10px; color:#10b981;">{p['menores']}</td>
                                        <td style="padding:8px 10px; color:#6b7280;">{p['iguales']}</td>
                                        <td style="padding:8px 10px; color:#ef4444;">{p['mayores']}</td>
                                        <td style="padding:8px 10px;">{p['nota']}</td>
                                    </tr>
                                    ''', unsafe_allow_html=True)
                                st.markdown("</tbody></table>", unsafe_allow_html=True)
                                st.success(f"✅ Resultado final (ordenado): {res_q}")
                            except Exception:
                                st.info("Proporciona un arreglo válido (ej.: 5,3,8,1,9) para ver el seguimiento CLRS.")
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
                    else:
                        tree_n = st.slider("Profundidad:", 1, 8, 4, key="tree_n_param")
                
                with col_memo:
                    if detected_algo in ['fibonacci', 'knapsack']:
                        use_memo = st.checkbox("🔴 Mostrar podas (memo)", value=True, key="tree_memo")
                    elif detected_algo == 'nqueens':
                        use_memo = st.checkbox("🔴 Mostrar podas (conflictos)", value=True, key="tree_memo")
                        if use_memo:
                            st.success("✂️ Poda ACTIVADA: se resaltarán nodos en rojo punteado.")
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
                            else:
                                num_cols = min(len(stats), 4)
                                stat_cols = st.columns(num_cols)
                                for i, (key, value) in enumerate(stats.items()):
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
                                <div style="background: linear-gradient(135deg, #fee2e2, #fecaca); 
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
                                <div style="background: linear-gradient(135deg, #fee2e2, #fecaca); 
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
                        st.markdown("#### 📊 Flujo")
                        st.code(pseudocode_to_flowchart_dot(pseudo), language="dot")
                    with c2:
                        st.markdown("#### 🌳 Recursión")
                        if "LLAMAR" in pseudo.upper():
                            st.code(pseudocode_to_recursion_tree_dot(pseudo), language="dot")
                        else:
                            st.info("Sin recursión detectada")
                    
                    st.markdown(f'''<div class="info-banner">
                        📌 Visualiza en <a href='https://dreampuf.github.io/GraphvizOnline/' target='_blank'>Graphviz Online</a>
                    </div>''', unsafe_allow_html=True)
                except Exception as e:
                    st.warning(f"Error: {e}")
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
    
    # Footer
    st.markdown("---")
    st.markdown("""<div style="text-align:center;color:#6b7280;padding:1rem;">
        <b>Analizador de Complejidades Algorítmicas</b><br>
        Universidad de Caldas • Ingeniería de Sistemas • 2025
    </div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
