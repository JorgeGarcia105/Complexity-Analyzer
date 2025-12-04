"""
Ejecutor Real de Algoritmos - Mide tiempos REALES de ejecución.

Este módulo ejecuta algoritmos en Python real y mide el tiempo
que toma cada operación, generando trazas con tiempos verdaderos.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Callable, Optional
import time
import sys


@dataclass
class RealExecutionStep:
    """Representa un paso real de ejecución con tiempos medidos."""
    paso: int
    operacion: str
    variables: Dict[str, Any]
    tiempo_paso: float  # Tiempo real en microsegundos
    tiempo_acumulado: float  # Tiempo acumulado en microsegundos
    tipo: str = "OPERACION"
    profundidad: int = 0
    explicacion: str = ""


class RealAlgorithmExecutor:
    """
    Ejecuta algoritmos reales en Python y mide tiempos verdaderos.
    
    Incluye implementaciones de algoritmos clásicos que pueden
    ejecutarse y medirse en tiempo real.
    """
    
    def __init__(self):
        self.pasos: List[RealExecutionStep] = []
        self.tiempo_total: float = 0.0
        self.paso_num: int = 0
        self.profundidad: int = 0
        self.tiempo_inicio: float = 0.0
        self.max_pasos: int = 10000  # Límite para evitar memoria excesiva
        
    def _registrar_paso(self, operacion: str, variables: Dict[str, Any], 
                        tipo: str, tiempo_paso: float, explicacion: str = ""):
        """Registra un paso de ejecución real."""
        if self.paso_num >= self.max_pasos:
            return  # Evitar demasiados pasos
            
        self.paso_num += 1
        self.tiempo_total += tiempo_paso
        
        paso = RealExecutionStep(
            paso=self.paso_num,
            operacion=operacion[:60],
            variables=variables.copy() if len(str(variables)) < 200 else {"...": "datos grandes"},
            tiempo_paso=tiempo_paso,
            tiempo_acumulado=self.tiempo_total,
            tipo=tipo,
            profundidad=self.profundidad,
            explicacion=explicacion
        )
        self.pasos.append(paso)
    
    def ejecutar_fibonacci_recursivo(self, n: int) -> Dict[str, Any]:
        """
        Ejecuta Fibonacci recursivo con medición de tiempos reales.
        
        Complejidad: O(2^n) - Exponencial
        Para n=35, toma varios segundos reales.
        """
        self.pasos = []
        self.tiempo_total = 0.0
        self.paso_num = 0
        self.tiempo_inicio = time.perf_counter()
        
        def fib(k: int, depth: int = 0) -> int:
            self.profundidad = depth
            
            # Medir tiempo del condicional
            t1 = time.perf_counter()
            es_base = k <= 1
            t2 = time.perf_counter()
            self._registrar_paso(
                f"SI n={k} <= 1",
                {"n": k, "resultado": "base" if es_base else "recursivo"},
                "CONDICIONAL",
                (t2 - t1) * 1_000_000,
                f"Caso {'base' if es_base else 'recursivo'}"
            )
            
            if es_base:
                t1 = time.perf_counter()
                resultado = k
                t2 = time.perf_counter()
                self._registrar_paso(
                    f"RETORNAR {k}",
                    {"n": k, "retorno": resultado},
                    "RETORNO",
                    (t2 - t1) * 1_000_000,
                    f"Caso base: fib({k}) = {k}"
                )
                return resultado
            
            # Llamada recursiva 1
            t1 = time.perf_counter()
            self._registrar_paso(
                f"LLAMAR fib({k-1})",
                {"n": k, "llamando": k-1},
                "LLAMADA",
                0,  # El tiempo se cuenta en la llamada
                f"Primera recursión"
            )
            a = fib(k - 1, depth + 1)
            t2 = time.perf_counter()
            
            # Llamada recursiva 2
            t1 = time.perf_counter()
            self._registrar_paso(
                f"LLAMAR fib({k-2})",
                {"n": k, "llamando": k-2, "a": a},
                "LLAMADA",
                0,
                f"Segunda recursión"
            )
            b = fib(k - 2, depth + 1)
            t2 = time.perf_counter()
            
            # Suma y retorno
            t1 = time.perf_counter()
            resultado = a + b
            t2 = time.perf_counter()
            self._registrar_paso(
                f"resultado <- {a} + {b} = {resultado}",
                {"n": k, "a": a, "b": b, "resultado": resultado},
                "ASIGNACION",
                (t2 - t1) * 1_000_000,
                f"Suma de resultados"
            )
            
            t1 = time.perf_counter()
            t2 = time.perf_counter()
            self._registrar_paso(
                f"RETORNAR {resultado}",
                {"n": k, "retorno": resultado},
                "RETORNO",
                (t2 - t1) * 1_000_000,
                f"fib({k}) = {resultado}"
            )
            
            return resultado
        
        resultado_final = fib(n)
        tiempo_total_real = (time.perf_counter() - self.tiempo_inicio) * 1_000_000
        
        return {
            "resultado": resultado_final,
            "pasos": self.pasos,
            "tiempo_total_us": tiempo_total_real,
            "tiempo_total_ms": tiempo_total_real / 1000,
            "tiempo_total_s": tiempo_total_real / 1_000_000,
            "num_pasos": len(self.pasos),
            "algoritmo": "Fibonacci Recursivo",
            "complejidad": "O(2^n)",
            "n": n
        }
    
    def ejecutar_quicksort(self, arr: List[int]) -> Dict[str, Any]:
        """
        Ejecuta QuickSort con medición de tiempos reales.
        
        Complejidad: O(n log n) promedio, O(n²) peor caso
        """
        self.pasos = []
        self.tiempo_total = 0.0
        self.paso_num = 0
        self.tiempo_inicio = time.perf_counter()
        datos = arr.copy()
        
        def partition(low: int, high: int, depth: int) -> int:
            self.profundidad = depth
            
            t1 = time.perf_counter()
            pivot = datos[high]
            t2 = time.perf_counter()
            self._registrar_paso(
                f"pivot <- datos[{high}] = {pivot}",
                {"low": low, "high": high, "pivot": pivot},
                "ASIGNACION",
                (t2 - t1) * 1_000_000,
                "Selección de pivote"
            )
            
            i = low - 1
            
            for j in range(low, high):
                t1 = time.perf_counter()
                comparacion = datos[j] <= pivot
                t2 = time.perf_counter()
                self._registrar_paso(
                    f"SI datos[{j}]={datos[j]} <= {pivot}",
                    {"i": i, "j": j, "datos[j]": datos[j], "pivot": pivot},
                    "CONDICIONAL",
                    (t2 - t1) * 1_000_000,
                    f"Comparación: {datos[j]} {'<=' if comparacion else '>'} {pivot}"
                )
                
                if comparacion:
                    i += 1
                    t1 = time.perf_counter()
                    datos[i], datos[j] = datos[j], datos[i]
                    t2 = time.perf_counter()
                    self._registrar_paso(
                        f"INTERCAMBIAR datos[{i}] <-> datos[{j}]",
                        {"i": i, "j": j, "datos": datos[:10]},
                        "ASIGNACION",
                        (t2 - t1) * 1_000_000,
                        "Intercambio"
                    )
            
            t1 = time.perf_counter()
            datos[i + 1], datos[high] = datos[high], datos[i + 1]
            t2 = time.perf_counter()
            self._registrar_paso(
                f"INTERCAMBIAR pivot a posición {i+1}",
                {"posicion_pivot": i + 1, "datos": datos[:10]},
                "ASIGNACION",
                (t2 - t1) * 1_000_000,
                "Colocar pivote en posición final"
            )
            
            return i + 1
        
        def quicksort(low: int, high: int, depth: int = 0):
            self.profundidad = depth
            
            t1 = time.perf_counter()
            condicion = low < high
            t2 = time.perf_counter()
            self._registrar_paso(
                f"SI {low} < {high}",
                {"low": low, "high": high},
                "CONDICIONAL",
                (t2 - t1) * 1_000_000,
                f"{'Continuar' if condicion else 'Caso base'}"
            )
            
            if condicion:
                self._registrar_paso(
                    f"LLAMAR partition({low}, {high})",
                    {"low": low, "high": high},
                    "LLAMADA",
                    0,
                    "Particionar arreglo"
                )
                pi = partition(low, high, depth + 1)
                
                self._registrar_paso(
                    f"LLAMAR quicksort({low}, {pi-1})",
                    {"low": low, "pi": pi},
                    "LLAMADA",
                    0,
                    "Ordenar izquierda"
                )
                quicksort(low, pi - 1, depth + 1)
                
                self._registrar_paso(
                    f"LLAMAR quicksort({pi+1}, {high})",
                    {"pi": pi, "high": high},
                    "LLAMADA",
                    0,
                    "Ordenar derecha"
                )
                quicksort(pi + 1, high, depth + 1)
        
        quicksort(0, len(datos) - 1)
        tiempo_total_real = (time.perf_counter() - self.tiempo_inicio) * 1_000_000
        
        return {
            "resultado": datos,
            "pasos": self.pasos,
            "tiempo_total_us": tiempo_total_real,
            "tiempo_total_ms": tiempo_total_real / 1000,
            "tiempo_total_s": tiempo_total_real / 1_000_000,
            "num_pasos": len(self.pasos),
            "algoritmo": "QuickSort",
            "complejidad": "O(n log n)",
            "n": len(arr)
        }
    
    def ejecutar_busqueda_lineal(self, arr: List[int], objetivo: int) -> Dict[str, Any]:
        """
        Ejecuta búsqueda lineal con medición de tiempos reales.
        
        Complejidad: O(n)
        """
        self.pasos = []
        self.tiempo_total = 0.0
        self.paso_num = 0
        self.tiempo_inicio = time.perf_counter()
        
        encontrado = -1
        
        for i, valor in enumerate(arr):
            t1 = time.perf_counter()
            comparacion = valor == objetivo
            t2 = time.perf_counter()
            
            self._registrar_paso(
                f"SI arr[{i}]={valor} == {objetivo}",
                {"i": i, "valor": valor, "objetivo": objetivo},
                "CONDICIONAL",
                (t2 - t1) * 1_000_000,
                f"{'¡Encontrado!' if comparacion else 'Continuar búsqueda'}"
            )
            
            if comparacion:
                encontrado = i
                t1 = time.perf_counter()
                t2 = time.perf_counter()
                self._registrar_paso(
                    f"RETORNAR {i}",
                    {"posicion": i, "valor": valor},
                    "RETORNO",
                    (t2 - t1) * 1_000_000,
                    f"Elemento encontrado en posición {i}"
                )
                break
        
        tiempo_total_real = (time.perf_counter() - self.tiempo_inicio) * 1_000_000
        
        return {
            "resultado": encontrado,
            "pasos": self.pasos,
            "tiempo_total_us": tiempo_total_real,
            "tiempo_total_ms": tiempo_total_real / 1000,
            "tiempo_total_s": tiempo_total_real / 1_000_000,
            "num_pasos": len(self.pasos),
            "algoritmo": "Búsqueda Lineal",
            "complejidad": "O(n)",
            "n": len(arr)
        }
    
    def ejecutar_burbuja(self, arr: List[int]) -> Dict[str, Any]:
        """
        Ejecuta ordenamiento burbuja con medición de tiempos reales.
        
        Complejidad: O(n²) - Lento para arreglos grandes
        """
        self.pasos = []
        self.tiempo_total = 0.0
        self.paso_num = 0
        self.tiempo_inicio = time.perf_counter()
        datos = arr.copy()
        n = len(datos)
        
        for i in range(n):
            t1 = time.perf_counter()
            t2 = time.perf_counter()
            self._registrar_paso(
                f"PARA i <- {i} (pasada {i+1}/{n})",
                {"i": i, "pasada": i+1},
                "CICLO",
                (t2 - t1) * 1_000_000,
                f"Pasada {i+1} de {n}"
            )
            
            for j in range(0, n - i - 1):
                t1 = time.perf_counter()
                comparacion = datos[j] > datos[j + 1]
                t2 = time.perf_counter()
                
                self._registrar_paso(
                    f"SI datos[{j}]={datos[j]} > datos[{j+1}]={datos[j+1]}",
                    {"j": j, "datos[j]": datos[j], "datos[j+1]": datos[j+1]},
                    "CONDICIONAL",
                    (t2 - t1) * 1_000_000,
                    f"{'Intercambiar' if comparacion else 'No intercambiar'}"
                )
                
                if comparacion:
                    t1 = time.perf_counter()
                    datos[j], datos[j + 1] = datos[j + 1], datos[j]
                    t2 = time.perf_counter()
                    self._registrar_paso(
                        f"INTERCAMBIAR datos[{j}] <-> datos[{j+1}]",
                        {"datos": datos[:min(10, len(datos))]},
                        "ASIGNACION",
                        (t2 - t1) * 1_000_000,
                        "Intercambio realizado"
                    )
        
        tiempo_total_real = (time.perf_counter() - self.tiempo_inicio) * 1_000_000
        
        return {
            "resultado": datos,
            "pasos": self.pasos,
            "tiempo_total_us": tiempo_total_real,
            "tiempo_total_ms": tiempo_total_real / 1000,
            "tiempo_total_s": tiempo_total_real / 1_000_000,
            "num_pasos": len(self.pasos),
            "algoritmo": "Ordenamiento Burbuja",
            "complejidad": "O(n²)",
            "n": len(arr)
        }


# Función auxiliar para obtener algoritmos disponibles
def get_algoritmos_disponibles() -> Dict[str, Dict[str, Any]]:
    """Retorna información sobre los algoritmos disponibles para ejecución real."""
    return {
        "fibonacci": {
            "nombre": "Fibonacci Recursivo",
            "complejidad": "O(2^n)",
            "descripcion": "Calcula el n-ésimo número de Fibonacci recursivamente",
            "parametros": {"n": "Número a calcular (recomendado: 20-35 para tiempos largos)"},
            "tiempo_estimado": "n=30: ~1s, n=35: ~10s, n=40: ~1min"
        },
        "quicksort": {
            "nombre": "QuickSort",
            "complejidad": "O(n log n)",
            "descripcion": "Ordena un arreglo usando el algoritmo QuickSort",
            "parametros": {"arr": "Arreglo de números a ordenar"},
            "tiempo_estimado": "n=10000: ~0.5s, n=100000: ~5s"
        },
        "burbuja": {
            "nombre": "Ordenamiento Burbuja",
            "complejidad": "O(n²)",
            "descripcion": "Ordena un arreglo usando el algoritmo de burbuja",
            "parametros": {"arr": "Arreglo de números a ordenar"},
            "tiempo_estimado": "n=1000: ~2s, n=5000: ~50s"
        },
        "busqueda_lineal": {
            "nombre": "Búsqueda Lineal",
            "complejidad": "O(n)",
            "descripcion": "Busca un elemento en un arreglo secuencialmente",
            "parametros": {"arr": "Arreglo", "objetivo": "Elemento a buscar"},
            "tiempo_estimado": "n=1000000: ~1s"
        }
    }
