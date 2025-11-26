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


# ============================================================================
# VISUALIZACIÓN AVANZADA DE ÁRBOLES DE RECURSIÓN CON PODAS
# ============================================================================

def generate_fibonacci_tree(n: int, memo: dict = None, node_id: str = "0", 
                           use_memoization: bool = False) -> tuple:
    """
    Genera el árbol de recursión de Fibonacci.
    
    Args:
        n: Valor a calcular
        memo: Diccionario de memoización
        node_id: ID del nodo actual
        use_memoization: Si usar memoización (mostrar podas)
    
    Returns:
        (valor, lista_de_nodos, lista_de_aristas)
    """
    if memo is None:
        memo = {}
    
    nodes = []
    edges = []
    
    # Verificar si ya está calculado (poda)
    is_pruned = use_memoization and n in memo
    
    if n <= 1:
        nodes.append({
            'id': node_id,
            'label': f'fib({n})={n}',
            'value': n,
            'type': 'base',
            'pruned': False
        })
        if use_memoization:
            memo[n] = n
        return n, nodes, edges
    
    if is_pruned:
        nodes.append({
            'id': node_id,
            'label': f'fib({n})={memo[n]}',
            'value': memo[n],
            'type': 'pruned',
            'pruned': True
        })
        return memo[n], nodes, edges
    
    # Nodo actual
    nodes.append({
        'id': node_id,
        'label': f'fib({n})',
        'value': None,
        'type': 'internal',
        'pruned': False
    })
    
    # Llamada izquierda: fib(n-1)
    left_id = f"{node_id}L"
    left_val, left_nodes, left_edges = generate_fibonacci_tree(
        n - 1, memo, left_id, use_memoization
    )
    edges.append({'from': node_id, 'to': left_id, 'label': 'n-1'})
    nodes.extend(left_nodes)
    edges.extend(left_edges)
    
    # Llamada derecha: fib(n-2)
    right_id = f"{node_id}R"
    right_val, right_nodes, right_edges = generate_fibonacci_tree(
        n - 2, memo, right_id, use_memoization
    )
    edges.append({'from': node_id, 'to': right_id, 'label': 'n-2'})
    nodes.extend(right_nodes)
    edges.extend(right_edges)
    
    result = left_val + right_val
    
    # Actualizar el nodo con el resultado
    for node in nodes:
        if node['id'] == node_id:
            node['label'] = f'fib({n})={result}'
            node['value'] = result
            break
    
    if use_memoization:
        memo[n] = result
    
    return result, nodes, edges


def generate_mergesort_tree(arr_size: int, depth: int = 0, node_id: str = "0",
                            start: int = 0, end: int = None) -> tuple:
    """
    Genera el árbol de recursión de Merge Sort.
    
    Args:
        arr_size: Tamaño del arreglo
        depth: Profundidad actual
        node_id: ID del nodo
        start: Índice inicial
        end: Índice final
    
    Returns:
        (lista_de_nodos, lista_de_aristas)
    """
    if end is None:
        end = arr_size - 1
    
    nodes = []
    edges = []
    
    size = end - start + 1
    
    if size <= 1:
        nodes.append({
            'id': node_id,
            'label': f'[{start}]',
            'type': 'base',
            'depth': depth,
            'work': 0
        })
        return nodes, edges
    
    mid = (start + end) // 2
    
    nodes.append({
        'id': node_id,
        'label': f'[{start}..{end}]',
        'type': 'divide',
        'depth': depth,
        'work': size  # Trabajo de merge
    })
    
    # Subárbol izquierdo
    left_id = f"{node_id}L"
    left_nodes, left_edges = generate_mergesort_tree(
        arr_size, depth + 1, left_id, start, mid
    )
    edges.append({'from': node_id, 'to': left_id, 'label': 'izq'})
    nodes.extend(left_nodes)
    edges.extend(left_edges)
    
    # Subárbol derecho
    right_id = f"{node_id}R"
    right_nodes, right_edges = generate_mergesort_tree(
        arr_size, depth + 1, right_id, mid + 1, end
    )
    edges.append({'from': node_id, 'to': right_id, 'label': 'der'})
    nodes.extend(right_nodes)
    edges.extend(right_edges)
    
    return nodes, edges

def generate_mergesort_tree_from_array(arr: list, depth: int = 0, node_id: str = "0",
                                       start: int = 0, end: int = None) -> tuple:
    """
    Genera el árbol de Merge Sort a partir de un arreglo, mostrando valores en hojas.
    La estructura de división es por índices, los valores solo anotan las hojas.
    """
    if end is None:
        end = len(arr) - 1

    nodes = []
    edges = []

    size = end - start + 1
    if size <= 1:
        val = arr[start] if 0 <= start < len(arr) else ''
        nodes.append({
            'id': node_id,
            'label': f'{val}',
            'type': 'base',
            'depth': depth,
            'work': 0
        })
        return nodes, edges

    mid = (start + end) // 2
    nodes.append({
        'id': node_id,
        'label': f'[{start}..{end}]',
        'type': 'divide',
        'depth': depth,
        'work': size
    })

    left_id = f"{node_id}L"
    left_nodes, left_edges = generate_mergesort_tree_from_array(arr, depth + 1, left_id, start, mid)
    edges.append({'from': node_id, 'to': left_id, 'label': 'izq'})
    nodes.extend(left_nodes)
    edges.extend(left_edges)

    right_id = f"{node_id}R"
    right_nodes, right_edges = generate_mergesort_tree_from_array(arr, depth + 1, right_id, mid + 1, end)
    edges.append({'from': node_id, 'to': right_id, 'label': 'der'})
    nodes.extend(right_nodes)
    edges.extend(right_edges)

    return nodes, edges


def generate_quicksort_tree_from_array(arr: list, depth: int = 0, node_id: str = "0", pivot: str = 'last') -> tuple:
    """
    Genera el árbol de QuickSort real a partir de un arreglo dado.
    Usa el último elemento como pivote (estilo CLRS estándar) y recurre
    sobre menores y mayores (iguales no recursan).

    Returns:
        (lista_de_nodos, lista_de_aristas)
    """
    nodes = []
    edges = []

    # Caso base: vacío o elemento único
    if len(arr) <= 1:
        label = f"{arr}" if arr else "[]"
        nodes.append({
            'id': node_id,
            'label': label,
            'type': 'base',
            'depth': depth
        })
        return nodes, edges

    # Elegir pivote según estrategia
    if pivot == 'first':
        piv_val = arr[0]
    elif pivot == 'median3' and len(arr) >= 3:
        a, b, c = arr[0], arr[len(arr)//2], arr[-1]
        tri = sorted([a, b, c])
        piv_val = tri[1]
    else:
        piv_val = arr[-1]

    menores = [x for x in arr if x < piv_val]
    iguales = [x for x in arr if x == piv_val]
    mayores = [x for x in arr if x > piv_val]

    # Nodo de partición
    nodes.append({
        'id': node_id,
        'label': f"{arr} | piv={piv_val}",
        'type': 'divide',
        'depth': depth
    })

    # Subárbol izquierdo (menores)
    left_id = f"{node_id}L"
    left_nodes, left_edges = generate_quicksort_tree_from_array(menores, depth + 1, left_id, pivot)
    if left_nodes:
        edges.append({'from': node_id, 'to': left_id, 'label': 'izq'})
        nodes.extend(left_nodes)
        edges.extend(left_edges)

    # Nodo intermedio para pivotes (iguales) como base agrupada
    mid_id = f"{node_id}M"
    nodes.append({
        'id': mid_id,
        'label': f"{iguales}",
        'type': 'base',
        'depth': depth + 1
    })
    edges.append({'from': node_id, 'to': mid_id, 'label': '='})

    # Subárbol derecho (mayores)
    right_id = f"{node_id}R"
    right_nodes, right_edges = generate_quicksort_tree_from_array(mayores, depth + 1, right_id, pivot)
    if right_nodes:
        edges.append({'from': node_id, 'to': right_id, 'label': 'der'})
        nodes.extend(right_nodes)
        edges.extend(right_edges)

    return nodes, edges


def generate_hanoi_tree(n: int, source: str = 'A', target: str = 'C', 
                        aux: str = 'B', node_id: str = "0") -> tuple:
    """
    Genera el árbol de recursión de Torres de Hanoi.
    
    Args:
        n: Número de discos
        source: Torre origen
        target: Torre destino
        aux: Torre auxiliar
        node_id: ID del nodo
    
    Returns:
        (lista_de_nodos, lista_de_aristas)
    """
    nodes = []
    edges = []
    
    if n == 0:
        return nodes, edges
    
    if n == 1:
        nodes.append({
            'id': node_id,
            'label': f'Mover {source}→{target}',
            'type': 'move',
            'disks': 1
        })
        return nodes, edges
    
    nodes.append({
        'id': node_id,
        'label': f'Hanoi({n}, {source}→{target})',
        'type': 'recursive',
        'disks': n
    })
    
    # Paso 1: Mover n-1 discos de source a aux
    left_id = f"{node_id}L"
    left_nodes, left_edges = generate_hanoi_tree(n - 1, source, aux, target, left_id)
    if left_nodes:
        edges.append({'from': node_id, 'to': left_id, 'label': f'{n-1} discos'})
        nodes.extend(left_nodes)
        edges.extend(left_edges)
    
    # Paso 2: Mover disco n de source a target (nodo intermedio)
    mid_id = f"{node_id}M"
    nodes.append({
        'id': mid_id,
        'label': f'Mover disco {n}: {source}→{target}',
        'type': 'move',
        'disks': 1
    })
    edges.append({'from': node_id, 'to': mid_id, 'label': 'disco grande'})
    
    # Paso 3: Mover n-1 discos de aux a target
    right_id = f"{node_id}R"
    right_nodes, right_edges = generate_hanoi_tree(n - 1, aux, target, source, right_id)
    if right_nodes:
        edges.append({'from': node_id, 'to': right_id, 'label': f'{n-1} discos'})
        nodes.extend(right_nodes)
        edges.extend(right_edges)
    
    return nodes, edges


def generate_nqueens_tree(n: int = 4, max_nodes: int = 50) -> tuple:
    """
    Genera el árbol de backtracking de N-Reinas con podas visuales.
    
    Args:
        n: Tamaño del tablero (número de reinas)
        max_nodes: Límite de nodos para evitar árboles muy grandes
    
    Returns:
        (soluciones, lista_de_nodos, lista_de_aristas, estadisticas)
    """
    nodes = []
    edges = []
    solutions = []
    stats = {
        'explored': 0,
        'pruned': 0,
        'solutions': 0
    }
    
    def is_safe(board, row, col):
        """Verifica si es seguro colocar reina en (row, col)"""
        for i in range(row):
            # Misma columna
            if board[i] == col:
                return False, "columna"
            # Diagonal izquierda
            if board[i] == col - (row - i):
                return False, "diagonal↙"
            # Diagonal derecha
            if board[i] == col + (row - i):
                return False, "diagonal↘"
        return True, ""
    
    def solve(row, board, node_id, parent_id=None):
        nonlocal nodes, edges, solutions, stats
        
        if len(nodes) >= max_nodes:
            return
        
        stats['explored'] += 1
        
        # Caso base: solución encontrada
        if row == n:
            stats['solutions'] += 1
            sol_label = f"🎉 SOLUCIÓN {stats['solutions']}\\n{board[:]}"
            nodes.append({
                'id': node_id,
                'label': sol_label,
                'type': 'solution',
                'board': board[:],
                'pruned': False
            })
            if parent_id:
                edges.append({'from': parent_id, 'to': node_id, 'label': ''})
            solutions.append(board[:])
            return
        
        # Probar cada columna
        for col in range(n):
            if len(nodes) >= max_nodes:
                return
                
            child_id = f"{node_id}_{col}"
            safe, reason = is_safe(board, row, col)
            
            if safe:
                # Nodo válido - explorar
                board[row] = col
                label = f"R{row+1}→C{col+1}\\n✓ Válido"
                nodes.append({
                    'id': child_id,
                    'label': label,
                    'type': 'valid',
                    'row': row,
                    'col': col,
                    'pruned': False
                })
                if parent_id:
                    edges.append({'from': parent_id, 'to': child_id, 'label': f'col {col+1}'})
                
                solve(row + 1, board, child_id, child_id)
                board[row] = -1
            else:
                # Nodo podado
                stats['pruned'] += 1
                label = f"R{row+1}→C{col+1}\\n✗ {reason}"
                nodes.append({
                    'id': child_id,
                    'label': label,
                    'type': 'pruned',
                    'row': row,
                    'col': col,
                    'reason': reason,
                    'pruned': True
                })
                if parent_id:
                    edges.append({'from': parent_id, 'to': child_id, 'label': ''})
    
    # Nodo raíz
    root_id = "root"
    nodes.append({
        'id': root_id,
        'label': f"N-Reinas (n={n})\\nInicio",
        'type': 'root',
        'pruned': False
    })
    
    board = [-1] * n
    
    # Generar primera fila desde la raíz
    for col in range(n):
        if len(nodes) >= max_nodes:
            break
        child_id = f"0_{col}"
        board[0] = col
        label = f"R1→C{col+1}\\n✓"
        nodes.append({
            'id': child_id,
            'label': label,
            'type': 'valid',
            'row': 0,
            'col': col,
            'pruned': False
        })
        edges.append({'from': root_id, 'to': child_id, 'label': f'col {col+1}'})
        stats['explored'] += 1
        
        solve(1, board, child_id, child_id)
        board[0] = -1
    
    return solutions, nodes, edges, stats


def generate_knapsack_tree(items: list, capacity: int, idx: int = 0, 
                           node_id: str = "0", memo: dict = None,
                           use_memoization: bool = False) -> tuple:
    """
    Genera el árbol de recursión de Mochila 0/1.
    
    Args:
        items: Lista de (peso, valor)
        capacity: Capacidad de la mochila
        idx: Índice del item actual
        node_id: ID del nodo
        memo: Diccionario de memoización
        use_memoization: Si mostrar podas
    
    Returns:
        (valor_optimo, lista_de_nodos, lista_de_aristas)
    """
    if memo is None:
        memo = {}
    
    nodes = []
    edges = []
    
    # Verificar poda
    key = (idx, capacity)
    is_pruned = use_memoization and key in memo
    
    # Caso base
    if idx >= len(items) or capacity <= 0:
        nodes.append({
            'id': node_id,
            'label': f'Base: 0',
            'type': 'base',
            'pruned': False
        })
        return 0, nodes, edges
    
    if is_pruned:
        nodes.append({
            'id': node_id,
            'label': f'Memo[{idx},{capacity}]={memo[key]}',
            'type': 'pruned',
            'pruned': True
        })
        return memo[key], nodes, edges
    
    peso, valor = items[idx]
    
    nodes.append({
        'id': node_id,
        'label': f'Item {idx+1}\nP={peso}, V={valor}\nCap={capacity}',
        'type': 'decision',
        'pruned': False
    })
    
    # Opción 1: No incluir el item
    skip_id = f"{node_id}S"
    skip_val, skip_nodes, skip_edges = generate_knapsack_tree(
        items, capacity, idx + 1, skip_id, memo, use_memoization
    )
    edges.append({'from': node_id, 'to': skip_id, 'label': 'Skip'})
    nodes.extend(skip_nodes)
    edges.extend(skip_edges)
    
    # Opción 2: Incluir el item (si cabe)
    if peso <= capacity:
        take_id = f"{node_id}T"
        take_val, take_nodes, take_edges = generate_knapsack_tree(
            items, capacity - peso, idx + 1, take_id, memo, use_memoization
        )
        take_val += valor
        edges.append({'from': node_id, 'to': take_id, 'label': f'Take (+{valor})'})
        nodes.extend(take_nodes)
        edges.extend(take_edges)
    else:
        take_val = 0
    
    result = max(skip_val, take_val)
    
    if use_memoization:
        memo[key] = result
    
    return result, nodes, edges


def tree_to_dot(nodes: list, edges: list, title: str = "Árbol de Recursión",
                show_pruned: bool = True) -> str:
    """
    Convierte listas de nodos y aristas a código DOT con colores.
    
    Colores:
    - Verde (#10b981): Caso base
    - Azul (#3b82f6): Nodo interno/recursivo
    - Rojo (#ef4444): Nodo podado (memoizado)
    - Naranja (#f59e0b): Nodo de decisión
    - Púrpura (#8b5cf6): Nodo de división (divide y conquista)
    """
    dot_lines = [
        'digraph RecursionTree {',
        '    rankdir=TB;',
        '    node [shape=box, style="rounded,filled", fontname="Arial"];',
        '    edge [fontname="Arial", fontsize=10];',
        f'    labelloc="t";',
        f'    label="{title}";',
        '    fontsize=16;',
        ''
    ]
    
    # Definir estilos por tipo
    type_styles = {
        'base': 'fillcolor="#d1fae5", color="#10b981", fontcolor="#065f46"',
        'internal': 'fillcolor="#dbeafe", color="#3b82f6", fontcolor="#1e40af"',
        'recursive': 'fillcolor="#dbeafe", color="#3b82f6", fontcolor="#1e40af"',
        'pruned': 'fillcolor="#fee2e2", color="#ef4444", fontcolor="#991b1b", style="rounded,filled,dashed"',
        'decision': 'fillcolor="#fef3c7", color="#f59e0b", fontcolor="#92400e"',
        'divide': 'fillcolor="#ede9fe", color="#8b5cf6", fontcolor="#5b21b6"',
        'move': 'fillcolor="#cffafe", color="#06b6d4", fontcolor="#155e75"',
        # Nuevos estilos para N-Reinas
        'root': 'fillcolor="#e0e7ff", color="#6366f1", fontcolor="#3730a3"',
        'valid': 'fillcolor="#dbeafe", color="#3b82f6", fontcolor="#1e40af"',
        'solution': 'fillcolor="#d1fae5", color="#10b981", fontcolor="#065f46", penwidth=3',
    }
    
    # Añadir nodos
    for node in nodes:
        if node.get('pruned', False) and not show_pruned:
            continue
        
        node_type = node.get('type', 'internal')
        style = type_styles.get(node_type, type_styles['internal'])
        label = node['label'].replace('\n', '\\n')
        
        dot_lines.append(f'    "{node["id"]}" [label="{label}", {style}];')
    
    dot_lines.append('')
    
    # Añadir aristas
    for edge in edges:
        label = edge.get('label', '')
        
        # Verificar si el destino es un nodo podado
        dest_node = next((n for n in nodes if n['id'] == edge['to']), None)
        is_pruned = dest_node and dest_node.get('pruned', False)
        
        if label and is_pruned:
            dot_lines.append(f'    "{edge["from"]}" -> "{edge["to"]}" [label="{label}", style=dashed, color="#ef4444"];')
        elif label:
            dot_lines.append(f'    "{edge["from"]}" -> "{edge["to"]}" [label="{label}"];')
        elif is_pruned:
            dot_lines.append(f'    "{edge["from"]}" -> "{edge["to"]}" [style=dashed, color="#ef4444"];')
        else:
            dot_lines.append(f'    "{edge["from"]}" -> "{edge["to"]}";')
    
    dot_lines.append('}')
    
    return '\n'.join(dot_lines)


def generate_recursion_tree_visualization(algorithm_type: str, params: dict,
                                          use_memoization: bool = False) -> dict:
    """
    Genera visualización de árbol de recursión para diferentes algoritmos.
    
    Args:
        algorithm_type: 'fibonacci', 'mergesort', 'hanoi', 'knapsack'
        params: Parámetros específicos del algoritmo
        use_memoization: Si mostrar podas por memoización
    
    Returns:
        {
            'dot_code': Código DOT para Graphviz,
            'stats': Estadísticas del árbol,
            'nodes': Lista de nodos,
            'edges': Lista de aristas
        }
    """
    nodes = []
    edges = []
    stats = {}
    title = ""
    
    if algorithm_type == 'fibonacci':
        n = params.get('n', 5)
        result, nodes, edges = generate_fibonacci_tree(n, use_memoization=use_memoization)
        title = f"Árbol de Fibonacci({n})"
        if use_memoization:
            title += " con Memoización"
        
        total_nodes = len(nodes)
        pruned_nodes = sum(1 for n in nodes if n.get('pruned', False))
        base_nodes = sum(1 for n in nodes if n.get('type') == 'base')
        
        stats = {
            'resultado': result,
            'total_nodos': total_nodes,
            'nodos_podados': pruned_nodes,
            'nodos_base': base_nodes,
            'llamadas_evitadas': pruned_nodes,
            'complejidad_sin_memo': f'O(2^{n}) ≈ {2**n}',
            'complejidad_con_memo': f'O({n})'
        }
    
    elif algorithm_type == 'mergesort':
        if 'array' in params and params['array']:
            arr = params['array']
            nodes, edges = generate_mergesort_tree_from_array(arr)
            n = len(arr)
            title = f"Árbol de Merge Sort (n={n}) — desde arreglo"
        else:
            n = params.get('n', 8)
            nodes, edges = generate_mergesort_tree(n)
            title = f"Árbol de Merge Sort (n={n})"
        
        total_work = sum(n.get('work', 0) for n in nodes)
        depth = max(n.get('depth', 0) for n in nodes) + 1
        
        stats = {
            'tamaño_arreglo': n,
            'profundidad': depth,
            'total_nodos': len(nodes),
            'trabajo_total': total_work,
            'complejidad': 'O(n log n)'
        }

    elif algorithm_type == 'quicksort':
        # Soporta dos modos: balanceado (por n) o desde arreglo real
        if 'array' in params and params['array']:
            arr = params['array']
            nodes, edges = generate_quicksort_tree_from_array(arr, pivot=params.get('pivot','last'))
            n = len(arr)
            pv_name = {'last':'Último','first':'Primero','median3':'Mediana-3'}.get(params.get('pivot','last'), 'Último')
            title = f"Árbol de QuickSort (n={n}) — desde arreglo, pivote: {pv_name}"
        else:
            # Aproximación balanceada: dividir a la mitad como visual promedio
            n = params.get('n', 8)
            nodes, edges = generate_mergesort_tree(n)
            pv_name = {'last':'Último','first':'Primero','median3':'Mediana-3'}.get(params.get('pivot','last'), 'Último')
            title = f"Árbol de QuickSort (n={n}) — caso balanceado, pivote: {pv_name}"

        depth = max((n.get('depth', 0) for n in nodes), default=0) + 1
        stats = {
            'tamaño_arreglo': n,
            'profundidad': depth,
            'total_nodos': len(nodes),
            'complejidad': 'O(n log n)'
        }
    
    elif algorithm_type == 'hanoi':
        n = params.get('n', 3)
        nodes, edges = generate_hanoi_tree(n)
        title = f"Torres de Hanoi ({n} discos)"
        
        move_nodes = sum(1 for n in nodes if n.get('type') == 'move')
        
        stats = {
            'discos': n,
            'total_nodos': len(nodes),
            'movimientos': move_nodes,
            'formula': f'2^{n} - 1 = {2**n - 1}',
            'complejidad': f'O(2^n)'
        }
    
    elif algorithm_type == 'knapsack':
        items = params.get('items', [(2, 3), (3, 4), (4, 5), (5, 6)])
        capacity = params.get('capacity', 8)
        result, nodes, edges = generate_knapsack_tree(
            items, capacity, use_memoization=use_memoization
        )
        title = f"Mochila 0/1 (Cap={capacity})"
        if use_memoization:
            title += " con Memoización"
        
        pruned_nodes = sum(1 for n in nodes if n.get('pruned', False))
        
        stats = {
            'valor_optimo': result,
            'items': len(items),
            'capacidad': capacity,
            'total_nodos': len(nodes),
            'nodos_podados': pruned_nodes,
            'complejidad_sin_memo': f'O(2^{len(items)})',
            'complejidad_con_memo': f'O(n×W) = O({len(items)}×{capacity})'
        }
    
    elif algorithm_type == 'nqueens':
        n = params.get('n', 4)
        max_nodes = params.get('max_nodes', 50)
        solutions, nodes, edges, tree_stats = generate_nqueens_tree(n, max_nodes)
        title = f"N-Reinas (n={n}) - Backtracking"
        
        stats = {
            'n': n,
            'soluciones': len(solutions),
            'total_nodos': len(nodes),
            'nodos_explorados': tree_stats['explored'],
            'nodos_podados': tree_stats['pruned'],
            'eficiencia_poda': f"{(tree_stats['pruned'] / max(tree_stats['explored'] + tree_stats['pruned'], 1)) * 100:.1f}%",
            'complejidad': 'O(N!)',
            'soluciones_lista': solutions
        }
    
    else:
        return {
            'error': f'Algoritmo no soportado: {algorithm_type}',
            'dot_code': '',
            'stats': {},
            'nodes': [],
            'edges': []
        }
    
    dot_code = tree_to_dot(nodes, edges, title)
    
    return {
        'dot_code': dot_code,
        'stats': stats,
        'nodes': nodes,
        'edges': edges,
        'title': title
    }


def generate_recursion_tree_with_pruning(pseudocode: str, n: int = 5, 
                                          use_memo: bool = True) -> dict:
    """
    Genera un árbol de recursión con indicadores de poda basándose en el pseudocódigo.
    
    Detecta automáticamente el tipo de algoritmo y genera el árbol apropiado.
    
    Args:
        pseudocode: Código del algoritmo en pseudocódigo
        n: Parámetro principal (tamaño del problema)
        use_memo: Si mostrar podas por memoización
    
    Returns:
        {
            'dot_code': Código DOT para Graphviz,
            'stats': Estadísticas del árbol,
            'algorithm': Tipo de algoritmo detectado,
            'error': Mensaje de error (si hay)
        }
    """
    pseudo_upper = pseudocode.upper()
    
    # Detectar tipo de algoritmo (orden de prioridad importante)
    algorithm_type = None
    params = {}
    
    # N-Reinas primero (patrón específico)
    if 'REINA' in pseudo_upper or 'NQUEENS' in pseudo_upper or 'N-REINAS' in pseudo_upper or 'ESSEGURO' in pseudo_upper:
        algorithm_type = 'nqueens'
        params = {'n': min(n, 5), 'max_nodes': 60}  # Limitar para visualización
    elif 'HANOI' in pseudo_upper or 'TORRES' in pseudo_upper:
        algorithm_type = 'hanoi'
        params = {'n': min(n, 5)}
    elif 'MOCHILA' in pseudo_upper or 'KNAPSACK' in pseudo_upper:
        algorithm_type = 'knapsack'
        params = {
            'items': [(i+1, i*2+1) for i in range(min(n, 5))],
            'capacity': n * 2
        }
    elif 'MERGE' in pseudo_upper or 'MERGESORT' in pseudo_upper:
        algorithm_type = 'mergesort'
        params = {'n': n}
    elif 'FIBONACCI' in pseudo_upper or 'FIB(' in pseudo_upper:
        algorithm_type = 'fibonacci'
        params = {'n': n}
    elif 'FACTORIAL' in pseudo_upper:
        algorithm_type = 'factorial'
        params = {'n': n}
    else:
        # Algoritmo genérico - usar Fibonacci como ejemplo
        algorithm_type = 'fibonacci'
        params = {'n': n}
    
    # Generar el árbol
    if algorithm_type == 'factorial':
        return _generate_factorial_tree(n)
    else:
        return generate_recursion_tree_visualization(algorithm_type, params, use_memo)


def _generate_factorial_tree(n: int) -> dict:
    """
    Genera un árbol de recursión lineal para factorial.
    """
    nodes = []
    edges = []
    
    for i in range(n, 0, -1):
        node_id = f"n{i}"
        if i == 1:
            nodes.append({
                'id': node_id,
                'label': f'fact(1) = 1',
                'type': 'base'
            })
        else:
            nodes.append({
                'id': node_id,
                'label': f'fact({i}) = {i} × fact({i-1})',
                'type': 'recursive'
            })
            edges.append({
                'from': node_id,
                'to': f'n{i-1}',
                'label': ''
            })
    
    # Calcular factorial
    result = 1
    for i in range(1, n+1):
        result *= i
    
    dot_code = tree_to_dot(nodes, edges, f"Árbol de Factorial({n})")
    
    return {
        'dot_code': dot_code,
        'stats': {
            'n': n,
            'resultado': result,
            'total_nodos': n,
            'complejidad': 'O(n)'
        },
        'nodes': nodes,
        'edges': edges,
        'algorithm': 'factorial'
    }


class RecursionTreeGenerator:
    """
    Clase para generar árboles de recursión con visualización de podas.
    Soporta múltiples algoritmos y técnicas de optimización.
    """
    
    def __init__(self, max_depth: int = 10, show_pruning: bool = True,
                 func_name: str = "f"):
        self.max_depth = max_depth
        self.show_pruning = show_pruning
        self.func_name = func_name
        self.memo = {}
        self.call_count = 0
        self.pruned_count = 0
    
    def generate_tree(self, pseudocode: str, n: int) -> dict:
        """
        Genera árbol basándose en el pseudocódigo detectado.
        """
        return generate_recursion_tree_with_pruning(
            pseudocode, n, self.show_pruning
        )
    
    def get_stats(self) -> dict:
        """
        Retorna estadísticas del árbol generado.
        """
        return {
            'total_calls': self.call_count,
            'pruned_nodes': self.pruned_count,
            'memo_entries': len(self.memo),
            'efficiency': f'{(self.pruned_count / max(self.call_count, 1)) * 100:.1f}%'
        }
