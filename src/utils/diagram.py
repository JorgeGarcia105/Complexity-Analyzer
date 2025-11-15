"""Helpers para generar diagramas de flujo y árboles de recursión a partir de pseudocódigo."""

from graphviz import Digraph
import tempfile
import os

def pseudocode_to_flowchart(pseudocode: str, output_path: str) -> str:
    """Genera un diagrama de flujo básico a partir de pseudocódigo y lo guarda como PNG."""
    dot = Digraph(comment='Diagrama de Flujo')
    dot.attr(rankdir='TB', size='8,5')
    lines = [l.strip() for l in pseudocode.splitlines() if l.strip()]
    prev = None
    for idx, line in enumerate(lines):
        node_id = f"n{idx}"
        label = line.replace('PARA', 'For').replace('MIENTRAS', 'While').replace('SI', 'If').replace('RETORNAR', 'Return')
        dot.node(node_id, label)
        if prev is not None:
            dot.edge(prev, node_id)
        prev = node_id
    png_path = output_path
    dot.render(png_path, format='png', cleanup=True)
    return png_path + '.png'

def pseudocode_to_recursion_tree(pseudocode: str, output_path: str) -> str:
    """Genera un árbol de recursión simple a partir de pseudocódigo y lo guarda como PNG."""
    dot = Digraph(comment='Árbol de Recursión')
    dot.attr(rankdir='TB', size='8,5')
    lines = [l.strip() for l in pseudocode.splitlines() if l.strip()]
    root = 'root'
    dot.node(root, 'Inicio')
    for idx, line in enumerate(lines):
        if 'LLAMAR' in line.upper() or 'RETORNAR' in line.upper():
            node_id = f"rec{idx}"
            dot.node(node_id, line)
            dot.edge(root, node_id)
    png_path = output_path
    dot.render(png_path, format='png', cleanup=True)
    return png_path + '.png'

def pseudocode_to_flowchart_dot(pseudocode: str) -> str:
    """Devuelve el código DOT para el diagrama de flujo del pseudocódigo."""
    dot = Digraph()
    dot.attr(rankdir='TB', size='8,5')
    lines = [l.strip() for l in pseudocode.splitlines() if l.strip()]
    prev = None
    for idx, line in enumerate(lines):
        node_id = f"n{idx}"
        label = line.replace('PARA', 'For').replace('MIENTRAS', 'While').replace('SI', 'If').replace('RETORNAR', 'Return')
        dot.node(node_id, label)
        if prev is not None:
            dot.edge(prev, node_id)
        prev = node_id
    return dot.source

def pseudocode_to_recursion_tree_dot(pseudocode: str) -> str:
    """Devuelve el código DOT para el árbol de recursión del pseudocódigo."""
    dot = Digraph()
    dot.attr(rankdir='TB', size='8,5')
    lines = [l.strip() for l in pseudocode.splitlines() if l.strip()]
    root = 'root'
    dot.node(root, 'Inicio')
    for idx, line in enumerate(lines):
        if 'LLAMAR' in line.upper() or 'RETORNAR' in line.upper():
            node_id = f"rec{idx}"
            dot.node(node_id, line)
            dot.edge(root, node_id)
    return dot.source

# Puedes agregar funciones similares para árboles de recursión si lo necesitas
