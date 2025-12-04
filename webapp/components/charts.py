"""
Generación de gráficos con Plotly.
"""

import math
import plotly.graph_objects as go
from .styles import COLORS, get_complexity_style


def generate_comparison_chart():
    """Genera un gráfico Plotly comparando todas las complejidades."""
    n_values = list(range(1, 20))
    
    # Paleta de colores armónica
    funcs = {
        "O(1) Constante": (lambda n: 1, "#059669"),
        "O(log n) Logarítmica": (lambda n: max(1, math.log2(n)), "#0891b2"),
        "O(n) Lineal": (lambda n: n, "#2563eb"),
        "O(n log n) Cuasilineal": (lambda n: n * max(1, math.log2(n)), "#7c3aed"),
        "O(n²) Cuadrática": (lambda n: n * n, "#ea580c"),
        "O(2ⁿ) Exponencial": (lambda n: min(2 ** n, 300), "#dc2626"),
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
