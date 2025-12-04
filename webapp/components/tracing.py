"""
Funciones de trazado/seguimiento de algoritmos de ordenamiento.
Visualizan paso a paso el funcionamiento de cada algoritmo.
"""

from typing import List, Tuple, Any, Callable
import random


def quicksort_seguimiento(arr: List[int], start: int = 0, end: int = None, nivel: int = 0) -> List[dict]:
    """Genera los pasos de seguimiento de QuickSort."""
    if end is None:
        end = len(arr) - 1
    
    pasos = []
    
    if start >= end:
        return pasos
    
    # Elegir pivote (último elemento)
    pivot = arr[end]
    pasos.append({
        "nivel": nivel,
        "accion": "seleccionar_pivote",
        "pivote_idx": end,
        "pivote_valor": pivot,
        "subarreglo": arr[start:end+1].copy(),
        "rango": (start, end),
        "descripcion": f"Pivote seleccionado: {pivot}"
    })
    
    # Partición
    i = start - 1
    for j in range(start, end):
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
            if i != j:
                pasos.append({
                    "nivel": nivel,
                    "accion": "intercambio",
                    "indices": (i, j),
                    "arreglo": arr.copy(),
                    "descripcion": f"Intercambiar {arr[j]} y {arr[i]}"
                })
    
    arr[i+1], arr[end] = arr[end], arr[i+1]
    pasos.append({
        "nivel": nivel,
        "accion": "colocar_pivote",
        "posicion_final": i+1,
        "arreglo": arr.copy(),
        "descripcion": f"Pivote {pivot} en posición final {i+1}"
    })
    
    # Recursión en subarreglos
    pasos.extend(quicksort_seguimiento(arr, start, i, nivel + 1))
    pasos.extend(quicksort_seguimiento(arr, i + 2, end, nivel + 1))
    
    return pasos


def mergesort_seguimiento(arr: List[int], nivel: int = 0) -> Tuple[List[int], List[dict]]:
    """Genera los pasos de seguimiento de Merge Sort."""
    pasos = []
    
    if len(arr) <= 1:
        return arr, pasos
    
    mid = len(arr) // 2
    pasos.append({
        "nivel": nivel,
        "accion": "dividir",
        "arreglo": arr.copy(),
        "izquierda": arr[:mid],
        "derecha": arr[mid:],
        "descripcion": f"Dividir en [{', '.join(map(str, arr[:mid]))}] y [{', '.join(map(str, arr[mid:]))}]"
    })
    
    izq, pasos_izq = mergesort_seguimiento(arr[:mid], nivel + 1)
    der, pasos_der = mergesort_seguimiento(arr[mid:], nivel + 1)
    pasos.extend(pasos_izq)
    pasos.extend(pasos_der)
    
    # Mezcla
    resultado = []
    i = j = 0
    while i < len(izq) and j < len(der):
        if izq[i] <= der[j]:
            resultado.append(izq[i])
            i += 1
        else:
            resultado.append(der[j])
            j += 1
    
    resultado.extend(izq[i:])
    resultado.extend(der[j:])
    
    pasos.append({
        "nivel": nivel,
        "accion": "mezclar",
        "izquierda": izq,
        "derecha": der,
        "resultado": resultado,
        "descripcion": f"Mezclar → [{', '.join(map(str, resultado))}]"
    })
    
    return resultado, pasos


def burbuja_seguimiento(arr: List[int]) -> List[dict]:
    """Genera los pasos de seguimiento de Bubble Sort."""
    pasos = []
    arr = arr.copy()
    n = len(arr)
    
    for i in range(n):
        intercambios = 0
        for j in range(0, n - i - 1):
            pasos.append({
                "accion": "comparar",
                "indices": (j, j + 1),
                "valores": (arr[j], arr[j + 1]),
                "arreglo": arr.copy(),
                "descripcion": f"Comparar {arr[j]} y {arr[j + 1]}"
            })
            
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                intercambios += 1
                pasos.append({
                    "accion": "intercambio",
                    "indices": (j, j + 1),
                    "arreglo": arr.copy(),
                    "descripcion": f"Intercambiar → [{', '.join(map(str, arr))}]"
                })
        
        pasos.append({
            "accion": "pasada_completa",
            "pasada": i + 1,
            "arreglo": arr.copy(),
            "intercambios": intercambios,
            "descripcion": f"Pasada {i + 1} completada. Intercambios: {intercambios}"
        })
        
        if intercambios == 0:
            pasos.append({
                "accion": "terminado",
                "arreglo": arr.copy(),
                "descripcion": "Arreglo ordenado (sin intercambios en última pasada)"
            })
            break
    
    return pasos


def insercion_seguimiento(arr: List[int]) -> List[dict]:
    """Genera los pasos de seguimiento de Insertion Sort."""
    pasos = []
    arr = arr.copy()
    n = len(arr)
    
    for i in range(1, n):
        clave = arr[i]
        j = i - 1
        
        pasos.append({
            "accion": "seleccionar_clave",
            "indice": i,
            "clave": clave,
            "arreglo": arr.copy(),
            "descripcion": f"Clave seleccionada: {clave} (posición {i})"
        })
        
        while j >= 0 and arr[j] > clave:
            arr[j + 1] = arr[j]
            pasos.append({
                "accion": "desplazar",
                "desde": j,
                "hacia": j + 1,
                "valor": arr[j],
                "arreglo": arr.copy(),
                "descripcion": f"Desplazar {arr[j]} a posición {j + 1}"
            })
            j -= 1
        
        arr[j + 1] = clave
        pasos.append({
            "accion": "insertar",
            "posicion": j + 1,
            "clave": clave,
            "arreglo": arr.copy(),
            "descripcion": f"Insertar {clave} en posición {j + 1}"
        })
    
    return pasos


def seleccion_seguimiento(arr: List[int]) -> List[dict]:
    """Genera los pasos de seguimiento de Selection Sort."""
    pasos = []
    arr = arr.copy()
    n = len(arr)
    
    for i in range(n - 1):
        min_idx = i
        
        for j in range(i + 1, n):
            pasos.append({
                "accion": "comparar",
                "indices": (min_idx, j),
                "valores": (arr[min_idx], arr[j]),
                "arreglo": arr.copy(),
                "descripcion": f"Comparar mínimo actual {arr[min_idx]} con {arr[j]}"
            })
            
            if arr[j] < arr[min_idx]:
                min_idx = j
                pasos.append({
                    "accion": "nuevo_minimo",
                    "indice": min_idx,
                    "valor": arr[min_idx],
                    "arreglo": arr.copy(),
                    "descripcion": f"Nuevo mínimo encontrado: {arr[min_idx]} en posición {min_idx}"
                })
        
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            pasos.append({
                "accion": "intercambio",
                "indices": (i, min_idx),
                "arreglo": arr.copy(),
                "descripcion": f"Intercambiar posiciones {i} y {min_idx}"
            })
        
        pasos.append({
            "accion": "iteracion_completa",
            "iteracion": i + 1,
            "elemento_ordenado": arr[i],
            "arreglo": arr.copy(),
            "descripcion": f"Iteración {i + 1}: {arr[i]} está en su posición final"
        })
    
    return pasos


def heapsort_seguimiento(arr: List[int]) -> List[dict]:
    """Genera los pasos de seguimiento de Heap Sort."""
    pasos = []
    arr = arr.copy()
    n = len(arr)
    
    def heapify(arr: List[int], n: int, i: int):
        largest = i
        l = 2 * i + 1
        r = 2 * i + 2
        
        if l < n and arr[l] > arr[largest]:
            largest = l
        
        if r < n and arr[r] > arr[largest]:
            largest = r
        
        if largest != i:
            arr[i], arr[largest] = arr[largest], arr[i]
            pasos.append({
                "accion": "heapify",
                "indices": (i, largest),
                "arreglo": arr.copy(),
                "descripcion": f"Heapify: intercambiar {arr[largest]} y {arr[i]}"
            })
            heapify(arr, n, largest)
    
    # Construir max-heap
    pasos.append({
        "accion": "inicio_construccion",
        "arreglo": arr.copy(),
        "descripcion": "Iniciando construcción del max-heap"
    })
    
    for i in range(n // 2 - 1, -1, -1):
        heapify(arr, n, i)
    
    pasos.append({
        "accion": "heap_construido",
        "arreglo": arr.copy(),
        "descripcion": f"Max-heap construido: [{', '.join(map(str, arr))}]"
    })
    
    # Extraer elementos
    for i in range(n - 1, 0, -1):
        arr[0], arr[i] = arr[i], arr[0]
        pasos.append({
            "accion": "extraer_maximo",
            "indices": (0, i),
            "maximo": arr[i],
            "arreglo": arr.copy(),
            "descripcion": f"Extraer máximo {arr[i]} a posición final {i}"
        })
        heapify(arr, i, 0)
    
    return pasos


def generar_arreglo_aleatorio(tamano: int = 10, minimo: int = 1, maximo: int = 100) -> List[int]:
    """Genera un arreglo aleatorio para pruebas de algoritmos."""
    return [random.randint(minimo, maximo) for _ in range(tamano)]


def parsear_arreglo(texto: str) -> List[int]:
    """Convierte un texto con números separados por comas/espacios a una lista."""
    import re
    numeros = re.findall(r'-?\d+', texto)
    return [int(n) for n in numeros]


# Mapeo de algoritmos a funciones de seguimiento
ALGORITMOS_SEGUIMIENTO = {
    "quicksort": quicksort_seguimiento,
    "mergesort": lambda arr: mergesort_seguimiento(arr)[1],
    "burbuja": burbuja_seguimiento,
    "insercion": insercion_seguimiento,
    "seleccion": seleccion_seguimiento,
    "heapsort": heapsort_seguimiento,
}
