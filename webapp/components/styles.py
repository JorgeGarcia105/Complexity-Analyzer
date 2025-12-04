"""
Estilos y constantes de la aplicación.
"""

# Paleta de colores principal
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

# Costos de instrucciones en microsegundos (estimados)
INSTRUCTION_COSTS = {
    "ASIGNACION": 0.2,
    "CONDICIONAL": 0.3,
    "CICLO": 0.5,
    "RECURSION": 2.0,
    "RETORNO": 0.1,
    "ESTRUCTURA": 0.3,
    "OPERACION": 0.5,
}


def get_complexity_style(complexity: str) -> dict:
    """Obtiene el estilo visual para una complejidad dada."""
    c = (complexity or '').upper().replace(' ', '')
    for key, style in COMPLEXITY_STYLES.items():
        if key.replace(' ', '') in c:
            return {**style, "label": style["desc"]}
    return {
        "border": COLORS["border"], 
        "bg": COLORS["surface"], 
        "desc": "Desconocida", 
        "color": COLORS["primary"], 
        "label": "Desconocida"
    }


def get_complexity_emoji(complexity: str) -> str:
    """Retorna un emoji representativo de la complejidad."""
    c = (complexity or '').upper()
    if "O(1)" in c:
        return "🟢"
    elif "LOG N)" in c and "N LOG" not in c:
        return "🟢"
    elif "N LOG" in c:
        return "🟡"
    elif "O(N)" in c and "N²" not in c and "N^" not in c:
        return "🟡"
    elif "N²" in c or "N^2" in c:
        return "🟠"
    elif "N³" in c or "N^3" in c:
        return "🟠"
    elif "2^N" in c or "2N" in c:
        return "🔴"
    elif "N!" in c:
        return "🔴"
    return "⚪"


def get_css() -> str:
    """Retorna el CSS principal de la aplicación."""
    return f"""
    <style>
        html, body, .main {{ background: {COLORS['background']}; color: {COLORS['text_primary']}; }}
        .header {{ background: {COLORS['surface']}; border: 1px solid {COLORS['border']}; padding: 1.4rem 1.8rem; border-radius: 14px; margin-bottom: 1.2rem; }}
        .header h1 {{ margin:0; font-size:1.8rem; color:{COLORS['primary']}; font-weight:700; }}
        .header p {{ margin:0.4rem 0 0; color:{COLORS['text_secondary']}; font-size:0.9rem; }}
        .complexity-card {{ background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-top:4px solid var(--border-accent); padding:1.1rem; border-radius:12px; position:relative; transition:transform .25s; }}
        .complexity-card:hover {{ transform:translateY(-4px); }}
        .complexity-label {{ font-size:0.7rem; letter-spacing:1px; text-transform:uppercase; color:{COLORS['text_secondary']}; font-weight:600; }}
        .complexity-value {{ font-size:1.55rem; font-weight:700; margin:.35rem 0 .25rem; color:{COLORS['text_primary']}; }}
        .complexity-desc {{ font-size:0.72rem; color:{COLORS['text_secondary']}; }}
        .info-banner {{ background:{COLORS['surface']}; border-left:4px solid {COLORS['primary']}; padding:0.9rem 1.1rem; border-radius:0 10px 10px 0; font-size:0.85rem; color:{COLORS['text_primary']}; }}
        .stButton > button {{ background:{COLORS['primary']}; color:#0E1117; font-weight:700; border:1px solid {COLORS['border']}; padding:0.65rem 1.3rem; border-radius:8px; }}
        .stButton > button:hover {{ background:{COLORS['success']}; }}
        textarea, input, select {{ background:{COLORS['surface']} !important; color:{COLORS['text_primary']} !important; border:1px solid {COLORS['border']} !important; }}
        .guide-box {{ text-align:center; padding:2.5rem 2rem; background:{COLORS['surface']}; border:2px dashed {COLORS['border']}; border-radius:14px; color:{COLORS['text_secondary']}; }}
        .guide-box h3 {{ color:{COLORS['text_primary']}; margin-top:0; }}
        .stPlotlyChart {{ background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-radius:14px; padding:0.6rem; }}
        .trace-table {{ width:100%; border-collapse:collapse; background:{COLORS['surface']}; border:1px solid {COLORS['border']}; border-radius:10px; overflow:hidden; font-size:.78rem; }}
        .trace-table th {{ background:{COLORS['secondary']}; color:#FAFAFA; font-weight:600; text-transform:uppercase; font-size:.68rem; padding:.65rem .8rem; text-align:left; }}
        .trace-table td {{ padding:.6rem .8rem; border-bottom:1px solid {COLORS['border']}; }}
        .trace-table tr:nth-child(even) {{ background:#121721; }}
        .trace-table tr:nth-child(odd) {{ background:#161B23; }}
    </style>
    """


# Categorías de algoritmos de ejemplo (compacto)
EJEMPLO_CATEGORIAS = {
    "📐 Notaciones Asintóticas": {
        "Búsqueda Lineal - O(n)": ("tests/ejemplos/busqueda_lineal.txt", "Complejidad lineal"),
        "Búsqueda Binaria - O(log n)": ("tests/ejemplos/busqueda_binaria.txt", "Complejidad logarítmica"),
    },
    "⚔️ Divide y Vencerás": {
        "Merge Sort - O(n log n)": ("tests/ejemplos/merge_sort.txt", "Divide, ordena y fusiona"),
        "QuickSort - O(n log n)": ("tests/ejemplos/quicksort.txt", "Particiona con pivote"),
        "Potencia Rápida - O(log n)": ("tests/ejemplos/potencia_rapida.txt", "Divide exponente"),
    },
    "🔄 Recurrencias": {
        "Fibonacci Recursivo - O(2ⁿ)": ("tests/ejemplos/fibonacci_recursivo.txt", "Recurrencia exponencial"),
        "Torres de Hanoi - O(2ⁿ)": ("tests/ejemplos/torres_hanoi.txt", "2ⁿ-1 movimientos"),
    },
    "💾 Programación Dinámica": {
        "Fibonacci DP - O(n)": ("tests/ejemplos/fibonacci_dp.txt", "Con memoización"),
        "Mochila 0/1 - O(n×W)": ("tests/ejemplos/mochila_01.txt", "Subestructura óptima"),
        "LCS - O(n×m)": ("tests/ejemplos/lcs.txt", "Subsecuencia común"),
        "Líneas Ensamblaje - O(n)": ("tests/ejemplos/lineas_ensamblaje.txt", "Minimiza tiempo"),
    },
    "🎯 Voraces": {
        "Dijkstra - O((V+E) log V)": ("tests/ejemplos/dijkstra.txt", "Camino más corto"),
        "Mochila Fraccionaria": ("tests/ejemplos/mochila_fraccionaria.txt", "Permite fracciones"),
    },
    "🔙 Backtracking": {
        "N-Reinas - O(n!)": ("tests/ejemplos/n_reinas.txt", "Coloca n reinas"),
        "Suma Subconjuntos": ("tests/ejemplos/suma_subconjuntos_bt.txt", "Encuentra subconjuntos"),
    },
    "🌐 Grafos": {
        "BFS - O(V+E)": ("tests/ejemplos/bfs.txt", "Recorrido por niveles"),
        "DFS - O(V+E)": ("tests/ejemplos/dfs.txt", "Recorrido en profundidad"),
    },
}
