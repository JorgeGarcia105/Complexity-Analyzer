"""
Funciones de seguimiento avanzadas para la UI de Streamlit.
Incluye visualización detallada paso a paso para algoritmos específicos.

NOTA: Este archivo contiene copias exactas de las funciones de seguimiento de app.py
para mantener compatibilidad. Las funciones con prefijo _ son las versiones originales.
"""

from typing import List, Tuple, Dict, Any, Optional


# ============================================================================
# CONSTANTES DE COMPLEJIDAD
# ============================================================================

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


# ============================================================================
# ALGORITMOS DE ORDENAMIENTO (Copia exacta de app.py)
# ============================================================================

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


# ============================================================================
# ALGORITMOS DE BÚSQUEDA (Copia exacta de app.py)
# ============================================================================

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


# ============================================================================
# PROGRAMACIÓN DINÁMICA (Copia exacta de app.py)
# ============================================================================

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


def _lcs_seguimiento(s1, s2):
    """
    Seguimiento del algoritmo LCS (Longest Common Subsequence).
    Retorna: tabla_dp, pasos, subsecuencia, camino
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


# ============================================================================
# GRAFOS (Copia exacta de app.py)
# ============================================================================

def _bfs_seguimiento(grafo_txt, inicio):
    """Seguimiento paso a paso de BFS."""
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


# ============================================================================
# LÍNEAS DE ENSAMBLAJE (Copia exacta de app.py)
# ============================================================================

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


# ============================================================================
# VISUALIZACIÓN DE GRAFOS (Copia exacta de app.py)
# ============================================================================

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


# ============================================================================
# ALIAS PARA COMPATIBILIDAD
# Estos alias permiten importar las funciones sin el prefijo _
# ============================================================================

# Algoritmos de ordenamiento
quicksort_seguimiento = _quicksort_seguimiento
mergesort_seguimiento = _mergesort_seguimiento
bubblesort_seguimiento = _bubblesort_seguimiento
insertionsort_seguimiento = _insertionsort_seguimiento
selectionsort_seguimiento = _selectionsort_seguimiento

# Búsqueda y DP
busqueda_binaria_seguimiento = _busqueda_binaria_seguimiento
fibonacci_dp_seguimiento = _fibonacci_dp_seguimiento
lcs_seguimiento = _lcs_seguimiento
matriz_encadenada_seguimiento = _matriz_encadenada_seguimiento
mochila_seguimiento = _mochila_seguimiento

# Grafos
bfs_seguimiento = _bfs_seguimiento
dfs_seguimiento = _dfs_seguimiento
dijkstra_seguimiento = _dijkstra_seguimiento

# Otros
lineas_ensamblaje_seguimiento = _lineas_ensamblaje_seguimiento
generar_grafo_bfs_dfs = _generar_grafo_bfs_dfs
