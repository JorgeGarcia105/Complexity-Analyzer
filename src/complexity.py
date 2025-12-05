"""Compute asymptotic bounds for pseudocode snippets with detailed analysis."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Any, Optional
import re
import math


@dataclass
class InstructionCost:
    """Coste de una instrucción individual."""
    linea: int
    instruccion: str
    tipo: str
    costo_operaciones: int
    costo_microsegundos: float
    explicacion: str


@dataclass
class RecurrenceInfo:
    """Información sobre la relación de recurrencia detectada."""
    a: int  # Número de subproblemas
    b: int  # Factor de reducción
    f_n: str  # Trabajo por nivel
    tipo: str  # "divide_conquista", "lineal", "multiple", "logaritmica"


@dataclass
class ComplexityResult:
    """Container for asymptotic bound estimates with detailed reasoning."""

    big_o: str
    theta: str
    omega: str
    tight_bound: str
    razonamiento: List[str] = field(default_factory=list)
    relacion_recurrencia: str = ""
    tecnica_aplicada: str = ""
    tabla_costos: List[InstructionCost] = field(default_factory=list)
    caso_mejor: str = ""
    caso_promedio: str = ""
    caso_peor: str = ""
    espacio: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        # =====================================================
        # OPD: Conteo total de Operaciones Básicas Detectadas
        # Autor: Jorge Iván García Torres
        # Fecha: Diciembre 2025
        # Descripción: Suma todas las operaciones básicas 
        # identificadas en la tabla de costos del pseudocódigo
        # =====================================================
        total_opd = sum(c.costo_operaciones for c in self.tabla_costos)
        
        # Desglose de operaciones por tipo
        opd_por_tipo = {}
        for c in self.tabla_costos:
            opd_por_tipo[c.tipo] = opd_por_tipo.get(c.tipo, 0) + c.costo_operaciones
        
        return {
            "O": self.big_o,
            "Theta": self.theta,
            "Omega": self.omega,
            "Cota_Fuerte": self.tight_bound,
            "Razonamiento": self.razonamiento,
            "Relacion_Recurrencia": self.relacion_recurrencia,
            "Tecnica_Aplicada": self.tecnica_aplicada,
            "Caso_Mejor": self.caso_mejor or self.omega,
            "Caso_Promedio": self.caso_promedio or self.theta,
            "Caso_Peor": self.caso_peor or self.big_o,
            "Complejidad_Espacial": self.espacio or "O(1)",
            # Campo OPD agregado - Jorge García
            "OPD": total_opd,
            "OPD_Desglose": opd_por_tipo,
            "Tabla_Costos": [
                {
                    "linea": c.linea,
                    "instruccion": c.instruccion,
                    "tipo": c.tipo,
                    "operaciones": c.costo_operaciones,
                    "microsegundos": f"{c.costo_microsegundos:.2f}",
                    "explicacion": c.explicacion
                } for c in self.tabla_costos
            ]
        }


class ComplexityAnalyzer:
    """Advanced analyzer with step-by-step reasoning and cost tables."""

    def analyze(self, pseudocode: str, tecnica_forzada: str = None) -> Dict[str, Any]:
        """
        Analiza el pseudocódigo y retorna la complejidad estimada.
        
        Args:
            pseudocode: El pseudocódigo a analizar
            tecnica_forzada: Técnica de análisis a forzar (opcional):
                - "teorema_maestro": Aplica Teorema Maestro
                - "sustitucion": Método de Sustitución
                - "arbol_recursion": Árbol de Recursión
                - "conteo": Conteo de Operaciones
                - "grafos": Análisis de Grafos
                - "programacion_dinamica": Programación Dinámica
        """
        if not pseudocode or not pseudocode.strip():
            return ComplexityResult(
                big_o="O(1)",
                theta="Θ(1)",
                omega="Ω(1)",
                tight_bound="Θ(1) - Entrada vacía",
                razonamiento=["Pseudocódigo vacío o no proporcionado"],
                tecnica_aplicada="N/A"
            ).to_dict()
        
        lineas = pseudocode.splitlines()
        tabla_costos = self._generar_tabla_costos(lineas)
        estructura = self._analizar_estructura(lineas)
        
        # Forzar técnica si se especifica
        if tecnica_forzada:
            estructura["tecnica_forzada"] = tecnica_forzada
        
        estimacion = self._estimar_complejidad_avanzada(estructura, tabla_costos, pseudocode)
        return estimacion.to_dict()
    
    def _generar_tabla_costos(self, lineas: List[str]) -> List[InstructionCost]:
        """
        Genera tabla de costos por cada instrucción.
        
        Soporta sintaxis Pascal obligatoria del proyecto:
        - FOR variableContadora ← valorInicial TO limite DO
        - WHILE (condicion) DO
        - REPEAT ... UNTIL (condicion)
        - IF (condicion) THEN ... ELSE
        - BEGIN / END para bloques
        - ► para comentarios
        - ← para asignaciones
        """
        tabla = []
        for idx, linea in enumerate(lineas, 1):
            linea_limpia = linea.strip()
            # Ignorar líneas vacías y comentarios (// o ►)
            if not linea_limpia or linea_limpia.startswith('//') or linea_limpia.startswith('►'):
                continue
            
            codigo_upper = linea_limpia.upper()
            
            # =====================================================
            # CICLOS - Sintaxis Pascal: FOR, WHILE, REPEAT
            # También soporta sintaxis español: PARA, MIENTRAS
            # =====================================================
            if any(kw in codigo_upper for kw in ["FOR ", "WHILE ", "WHILE(", "PARA ", "MIENTRAS ", "MIENTRAS("]):
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CICLO",
                    costo_operaciones=1,
                    costo_microsegundos=0.5,
                    explicacion="Control de iteración (comparación + incremento)"
                ))
            elif codigo_upper.startswith("REPEAT") or codigo_upper.startswith("REPETIR"):
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CICLO",
                    costo_operaciones=1,
                    costo_microsegundos=0.5,
                    explicacion="Ciclo REPEAT/UNTIL (do-while)"
                ))
            # =====================================================
            # CONDICIONALES - Sintaxis Pascal: IF/THEN/ELSE
            # También soporta sintaxis español: SI/ENTONCES/SINO
            # =====================================================
            elif ("IF " in codigo_upper or "IF(" in codigo_upper) and "THEN" in codigo_upper:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CONDICIONAL",
                    costo_operaciones=1,
                    costo_microsegundos=0.3,
                    explicacion="Evaluación de condición IF-THEN"
                ))
            elif "SI " in codigo_upper and ("ENTONCES" in codigo_upper or ":" in linea_limpia):
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CONDICIONAL",
                    costo_operaciones=1,
                    costo_microsegundos=0.3,
                    explicacion="Evaluación de condición SI-ENTONCES"
                ))
            # =====================================================
            # LLAMADAS - CALL o llamadas a funciones
            # =====================================================
            elif "CALL " in codigo_upper or "LLAMAR" in codigo_upper:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="LLAMADA",
                    costo_operaciones=1,
                    costo_microsegundos=2.0,
                    explicacion="Llamada a subrutina (CALL)"
                ))
            elif re.search(r'\w+\s*\(', linea_limpia) and not any(kw in codigo_upper for kw in ["ALGORITMO", "IF", "WHILE", "FOR", "SI", "PARA", "MIENTRAS"]):
                # Detectar llamadas a funciones como print(), length(), etc.
                if any(fn in codigo_upper for fn in ["PRINT", "LENGTH", "IMPRIMIR", "ESCRIBIR", "LEER"]):
                    tabla.append(InstructionCost(
                        linea=idx,
                        instruccion=linea_limpia[:50],
                        tipo="E/S",
                        costo_operaciones=1,
                        costo_microsegundos=1.0,
                        explicacion="Operación de entrada/salida"
                    ))
                else:
                    tabla.append(InstructionCost(
                        linea=idx,
                        instruccion=linea_limpia[:50],
                        tipo="RECURSION",
                        costo_operaciones=1,
                        costo_microsegundos=2.0,
                        explicacion="Llamada recursiva (push/pop stack + parámetros)"
                    ))
            # =====================================================
            # ASIGNACIONES - Símbolo ← o <-
            # =====================================================
            elif "←" in linea_limpia or "<-" in linea_limpia:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="ASIGNACION",
                    costo_operaciones=1,
                    costo_microsegundos=0.2,
                    explicacion="Asignación de variable"
                ))
            # =====================================================
            # RETORNOS
            # =====================================================
            elif "RETURN" in codigo_upper or "RETORNAR" in codigo_upper:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="RETORNO",
                    costo_operaciones=1,
                    costo_microsegundos=0.1,
                    explicacion="Retorno de función"
                ))
            # =====================================================
            # UNTIL (cierre de REPEAT)
            # =====================================================
            elif "UNTIL" in codigo_upper or "HASTA_QUE" in codigo_upper:
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="CONDICION_CICLO",
                    costo_operaciones=1,
                    costo_microsegundos=0.3,
                    explicacion="Condición de salida UNTIL"
                ))
            # =====================================================
            # ESTRUCTURAS DE DATOS
            # =====================================================
            elif any(kw in codigo_upper for kw in ["ENCOLAR", "DESENCOLAR", "APILAR", "DESAPILAR", "PUSH", "POP", "ENQUEUE", "DEQUEUE"]):
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="ESTRUCTURA",
                    costo_operaciones=1,
                    costo_microsegundos=0.3,
                    explicacion="Operación sobre estructura de datos"
                ))
            # =====================================================
            # Ignorar palabras clave estructurales
            # BEGIN, END, ALGORITMO, INICIO, FIN, ELSE, SINO
            # =====================================================
            elif not any(kw in codigo_upper for kw in ["ALGORITMO", "INICIO", "FIN", "FIN_", "BEGIN", "END", "ELSE", "SINO", "THEN", "DO"]):
                # Cualquier otra línea es una operación
                tabla.append(InstructionCost(
                    linea=idx,
                    instruccion=linea_limpia[:50],
                    tipo="OPERACION",
                    costo_operaciones=1,
                    costo_microsegundos=0.5,
                    explicacion="Operación aritmética/lógica"
                ))
        return tabla
    
    def _analizar_estructura(self, lineas: List[str]) -> Dict[str, Any]:
        """Analiza la estructura algorítmica del pseudocódigo."""
        estructura = {
            "ciclos_anidados": 0,
            "profundidad_maxima": 0,
            "tiene_recursion": False,
            "llamadas_recursivas": 0,
            "tipo_recursion": None,
            "divide_conquista": False,
            "programacion_dinamica": False,
            "algoritmo_grafos": False,
            "backtracking": False,
            "greedy": False,
            "bucles_simples": 0,
            "condicionales": 0,
            "tiene_busqueda_binaria": False,
            "tiene_ordenamiento": False,
            "variables_estructuras": [],
            "usa_matriz": False,
            "usa_cola": False,
            "usa_pila": False,
        }
        
        profundidad_actual = 0
        nivel_maximo = 0
        texto_completo = " ".join(lineas).upper()
        en_bloque_begin = 0  # Contador de bloques BEGIN/END abiertos
        
        for linea in lineas:
            codigo_upper = linea.upper().strip()
            
            # =====================================================
            # DETECTAR CICLOS - Sintaxis Pascal y Español
            # FOR var ← val TO limite DO | PARA var ← val HASTA limite HACER
            # WHILE (cond) DO | MIENTRAS (cond) HACER
            # REPEAT | REPETIR
            # =====================================================
            if any(kw in codigo_upper for kw in ["FOR ", "WHILE ", "WHILE(", "PARA ", "MIENTRAS ", "MIENTRAS("]):
                profundidad_actual += 1
                estructura["bucles_simples"] += 1
                nivel_maximo = max(nivel_maximo, profundidad_actual)
            elif codigo_upper.startswith("REPEAT") or codigo_upper.startswith("REPETIR"):
                profundidad_actual += 1
                estructura["bucles_simples"] += 1
                nivel_maximo = max(nivel_maximo, profundidad_actual)
            # Detectar cierre de ciclos
            elif any(kw in codigo_upper for kw in ["FIN_PARA", "FIN_MIENTRAS", "FIN PARA", "FIN MIENTRAS"]):
                profundidad_actual = max(0, profundidad_actual - 1)
            elif "UNTIL" in codigo_upper or "HASTA_QUE" in codigo_upper:
                # Cierre de REPEAT/UNTIL
                profundidad_actual = max(0, profundidad_actual - 1)
            
            # Manejo de BEGIN/END para bloques
            if codigo_upper == "BEGIN" or codigo_upper.startswith("BEGIN "):
                en_bloque_begin += 1
            elif codigo_upper == "END" or codigo_upper.startswith("END ") or codigo_upper.startswith("END;"):
                if en_bloque_begin > 0:
                    en_bloque_begin -= 1
                elif profundidad_actual > 0:
                    # END cierra un ciclo si no hay BEGIN abierto
                    profundidad_actual = max(0, profundidad_actual - 1)
            
            # =====================================================
            # DETECTAR RECURSIÓN - CALL o LLAMAR
            # =====================================================
            if "CALL " in codigo_upper or "LLAMAR" in codigo_upper:
                estructura["tiene_recursion"] = True
                estructura["llamadas_recursivas"] += 1
            
            # Detectar divide y conquista
            if any(kw in codigo_upper for kw in ["DIVIDIR", "MITAD", "MEDIO", "/2", "/ 2", "DIV 2"]):
                estructura["divide_conquista"] = True
            
            # Detectar programación dinámica
            if any(kw in codigo_upper for kw in ["MATRIZ", "TABLA", "DP", "MEMO"]):
                estructura["programacion_dinamica"] = True
                estructura["usa_matriz"] = True
            
            # Detectar algoritmos de grafos
            if any(kw in codigo_upper for kw in ["COLA", "ENCOLAR", "DESENCOLAR", "QUEUE", "ENQUEUE", "DEQUEUE"]):
                estructura["usa_cola"] = True
            if any(kw in codigo_upper for kw in ["PILA", "APILAR", "DESAPILAR", "STACK", "PUSH", "POP"]):
                estructura["usa_pila"] = True
            if any(kw in codigo_upper for kw in ["GRAFO", "VECINO", "ADYACENTE", "VISITADO", "ARISTA", "VERTICE", "GRAPH", "EDGE", "VERTEX"]):
                estructura["algoritmo_grafos"] = True
            
            # Detectar backtracking
            if any(kw in codigo_upper for kw in ["DESHACER", "BACKTRACK", "CANDIDATO"]):
                estructura["backtracking"] = True
            
            # Detectar greedy
            if any(kw in codigo_upper for kw in ["SELECCIONAR", "FACTIBLE", "VORAZ", "GREEDY"]):
                estructura["greedy"] = True
            
            # =====================================================
            # CONTAR CONDICIONALES - IF/THEN o SI/ENTONCES
            # =====================================================
            if ("IF " in codigo_upper or "IF(" in codigo_upper) and "THEN" in codigo_upper:
                estructura["condicionales"] += 1
            elif "SI " in codigo_upper and "ENTONCES" in codigo_upper:
                estructura["condicionales"] += 1
            
            # Detectar búsqueda binaria
            if "MEDIO" in codigo_upper and ("INICIO" in codigo_upper or "FIN" in codigo_upper):
                estructura["tiene_busqueda_binaria"] = True
            if "MID" in codigo_upper and ("LOW" in codigo_upper or "HIGH" in codigo_upper):
                estructura["tiene_busqueda_binaria"] = True
        
        estructura["profundidad_maxima"] = nivel_maximo
        estructura["ciclos_anidados"] = nivel_maximo
        
        # Detectar grafos por estructura BFS/DFS
        if estructura["usa_cola"] and any(kw in texto_completo for kw in ["WHILE", "MIENTRAS"]) and any(kw in texto_completo for kw in ["VECINO", "ADYACENTE", "VISITADO", "GRAFO"]):
            estructura["algoritmo_grafos"] = True
        if estructura["usa_pila"] and any(kw in texto_completo for kw in ["WHILE", "MIENTRAS"]) and any(kw in texto_completo for kw in ["VECINO", "ADYACENTE", "VISITADO", "GRAFO"]):
            estructura["algoritmo_grafos"] = True
        
        # Determinar tipo de recursión
        if estructura["tiene_recursion"]:
            if estructura["divide_conquista"]:
                estructura["tipo_recursion"] = "Divide y Conquista"
            elif estructura["llamadas_recursivas"] >= 2:
                estructura["tipo_recursion"] = "Múltiple"
            else:
                estructura["tipo_recursion"] = "Lineal"
        
        return estructura
    
    def _aplicar_teorema_maestro(self, a: int, b: int, f_n: str) -> Tuple[str, str, List[str]]:
        """
        Aplica el Teorema Maestro para resolver T(n) = aT(n/b) + f(n).
        
        Casos del Teorema Maestro:
        1. f(n) = O(n^c) donde c < log_b(a) → T(n) = Θ(n^(log_b(a)))
        2. f(n) = Θ(n^c * log^k(n)) donde c = log_b(a) → T(n) = Θ(n^c * log^(k+1)(n))
        3. f(n) = Ω(n^c) donde c > log_b(a) → T(n) = Θ(f(n))
        """
        razonamiento = []
        log_b_a = math.log(a) / math.log(b) if b > 1 else 0
        
        razonamiento.append(f"Aplicando Teorema Maestro a T(n) = {a}T(n/{b}) + {f_n}")
        razonamiento.append(f"Calculando: log_{b}({a}) = {log_b_a:.2f}")
        
        # Determinar caso según f(n)
        if f_n in ["O(1)", "1", "c"]:
            # f(n) = O(1), comparar con n^(log_b_a)
            if log_b_a > 0:
                razonamiento.append(f"Caso 1: f(n) = O(1) = O(n^0), y 0 < {log_b_a:.2f}")
                if log_b_a == 1:
                    return "O(n)", "Θ(n)", razonamiento
                else:
                    return f"O(n^{log_b_a:.2f})", f"Θ(n^{log_b_a:.2f})", razonamiento
            else:
                return "O(1)", "Θ(1)", razonamiento
        
        elif f_n in ["O(n)", "n", "cn"]:
            if abs(log_b_a - 1) < 0.01:  # c = log_b(a)
                razonamiento.append(f"Caso 2: f(n) = Θ(n), y log_{b}({a}) ≈ 1")
                return "O(n log n)", "Θ(n log n)", razonamiento
            elif log_b_a > 1:
                razonamiento.append(f"Caso 1: f(n) = O(n) = O(n^1), y 1 < {log_b_a:.2f}")
                return f"O(n^{log_b_a:.2f})", f"Θ(n^{log_b_a:.2f})", razonamiento
            else:
                razonamiento.append(f"Caso 3: f(n) = Ω(n), y 1 > {log_b_a:.2f}")
                return "O(n)", "Θ(n)", razonamiento
        
        elif f_n in ["O(n log n)", "n log n"]:
            razonamiento.append("f(n) = Θ(n log n)")
            return "O(n log n)", "Θ(n log n)", razonamiento
        
        elif f_n in ["O(log n)", "log n"]:
            if log_b_a > 0:
                razonamiento.append(f"Caso 1: f(n) = O(log n), dominado por n^{log_b_a:.2f}")
                return f"O(n^{log_b_a:.2f})", f"Θ(n^{log_b_a:.2f})", razonamiento
            else:
                return "O(log n)", "Θ(log n)", razonamiento
        
        # Caso por defecto para a=2, b=2 (muy común)
        if a == 2 and b == 2:
            razonamiento.append("Caso clásico: a=2, b=2 con trabajo lineal por nivel")
            return "O(n log n)", "Θ(n log n)", razonamiento
        
        return f"O(n^{log_b_a:.2f})", f"Θ(n^{log_b_a:.2f})", razonamiento
    
    def _estimar_complejidad_avanzada(
        self, 
        estructura: Dict[str, Any], 
        tabla_costos: List[InstructionCost],
        pseudocode: str
    ) -> ComplexityResult:
        """Estimación avanzada con razonamiento detallado."""
        razonamiento = []
        codigo_upper = pseudocode.upper()
        tecnica_forzada = estructura.get("tecnica_forzada")
        
        # Si hay técnica forzada, aplicarla directamente
        if tecnica_forzada:
            return self._aplicar_tecnica_forzada(
                tecnica_forzada, estructura, tabla_costos, pseudocode
            )
        
        # Caso 0: Algoritmos de Grafos (BFS/DFS) - O(V + E)
        if estructura["algoritmo_grafos"]:
            razonamiento.append("1. Se detectó un algoritmo de grafos.")
            
            if estructura["usa_cola"] or "BFS" in codigo_upper or "ANCHURA" in codigo_upper:
                razonamiento.append("2. Patrón identificado: BFS (Búsqueda en Anchura)")
                razonamiento.append("3. Cada vértice se visita exactamente una vez: O(V)")
                razonamiento.append("4. Cada arista se examina exactamente una vez: O(E)")
                razonamiento.append("5. Complejidad total: O(V + E)")
                return ComplexityResult(
                    big_o="O(V + E)",
                    theta="Θ(V + E)",
                    omega="Ω(V)",
                    tight_bound="Θ(V + E) - Algoritmo BFS",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T = V + E",
                    tecnica_aplicada="Análisis de Grafos - BFS",
                    tabla_costos=tabla_costos,
                    caso_mejor="Ω(1) si el objetivo está en el inicio",
                    caso_promedio="Θ(V + E)",
                    caso_peor="O(V + E)",
                    espacio="O(V) para la cola y visitados"
                )
            
            if estructura["usa_pila"] or "DFS" in codigo_upper or "PROFUNDIDAD" in codigo_upper:
                razonamiento.append("2. Patrón identificado: DFS (Búsqueda en Profundidad)")
                razonamiento.append("3. Cada vértice se visita exactamente una vez: O(V)")
                razonamiento.append("4. Cada arista se examina exactamente una vez: O(E)")
                razonamiento.append("5. Complejidad total: O(V + E)")
                return ComplexityResult(
                    big_o="O(V + E)",
                    theta="Θ(V + E)",
                    omega="Ω(V)",
                    tight_bound="Θ(V + E) - Algoritmo DFS",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T = V + E",
                    tecnica_aplicada="Análisis de Grafos - DFS",
                    tabla_costos=tabla_costos,
                    caso_mejor="Ω(1) si el objetivo está en el inicio",
                    caso_promedio="Θ(V + E)",
                    caso_peor="O(V + E)",
                    espacio="O(V) para la pila y visitados"
                )
            
            # Grafo genérico
            razonamiento.append("2. Algoritmo de recorrido de grafos detectado")
            razonamiento.append("3. Complejidad típica: O(V + E)")
            return ComplexityResult(
                big_o="O(V + E)",
                theta="Θ(V + E)",
                omega="Ω(V)",
                tight_bound="Θ(V + E) - Algoritmo de Grafos",
                razonamiento=razonamiento,
                tecnica_aplicada="Análisis de Grafos",
                tabla_costos=tabla_costos,
                espacio="O(V)"
            )
        
        # Caso 1: Programación Dinámica
        if estructura["programacion_dinamica"]:
            razonamiento.append("1. Se detectó un patrón de Programación Dinámica.")
            
            # Detectar Mochila 0/1 o similar con dos parámetros
            if any(kw in codigo_upper for kw in ["MOCHILA", "KNAPSACK", "CAPACIDAD", "PESO"]):
                razonamiento.append("2. Problema de la Mochila 0/1 detectado.")
                razonamiento.append("3. Tabla de tamaño n × W (items × capacidad)")
                razonamiento.append("4. Complejidad: O(nW) donde W es la capacidad")
                return ComplexityResult(
                    big_o="O(nW)",
                    theta="Θ(nW)",
                    omega="Ω(nW)",
                    tight_bound="Θ(nW) - Programación Dinámica (Mochila)",
                    razonamiento=razonamiento,
                    relacion_recurrencia="dp[i][w] = max(dp[i-1][w], v[i] + dp[i-1][w-p[i]])",
                    tecnica_aplicada="Programación Dinámica - Mochila 0/1",
                    tabla_costos=tabla_costos,
                    espacio="O(nW) para la tabla DP"
                )
            
            # Detectar LCS o Edit Distance
            if any(kw in codigo_upper for kw in ["SUBSECUENCIA", "LCS", "EDICION", "DISTANCIA"]):
                razonamiento.append("2. Problema de dos secuencias detectado (LCS/Edit Distance).")
                razonamiento.append("3. Tabla de tamaño n × m")
                razonamiento.append("4. Complejidad: O(nm)")
                return ComplexityResult(
                    big_o="O(nm)",
                    theta="Θ(nm)",
                    omega="Ω(nm)",
                    tight_bound="Θ(nm) - Programación Dinámica",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Programación Dinámica - Dos Secuencias",
                    tabla_costos=tabla_costos,
                    espacio="O(nm) para la tabla DP"
                )
            
            # DP genérico con dos ciclos anidados
            if estructura["ciclos_anidados"] >= 2:
                razonamiento.append("2. Tabla DP con dos dimensiones detectada.")
                razonamiento.append(f"3. {estructura['ciclos_anidados']} ciclos anidados encontrados.")
                razonamiento.append("4. Cada celda se calcula una vez: O(n²) o O(nW)")
                return ComplexityResult(
                    big_o="O(n²)",
                    theta="Θ(n²)",
                    omega="Ω(n²)",
                    tight_bound="Θ(n²) - Programación Dinámica Tabular",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Programación Dinámica Tabular",
                    tabla_costos=tabla_costos,
                    espacio="O(n²) para la tabla DP"
                )
            
            # DP con un ciclo (Fibonacci DP, etc.)
            razonamiento.append("2. DP con memoización/tabulación lineal.")
            razonamiento.append("3. Cada subproblema se resuelve una vez.")
            return ComplexityResult(
                big_o="O(n)",
                theta="Θ(n)",
                omega="Ω(n)",
                tight_bound="Θ(n) - Programación Dinámica Lineal",
                razonamiento=razonamiento,
                tecnica_aplicada="Programación Dinámica - Memoización",
                tabla_costos=tabla_costos,
                espacio="O(n) para la tabla DP"
            )
        
        # Caso 2: Búsqueda Binaria
        if estructura["tiene_busqueda_binaria"] or ("MIENTRAS" in codigo_upper and "MEDIO" in codigo_upper and "/" in codigo_upper):
            razonamiento.append("1. Se detectó un patrón de Búsqueda Binaria.")
            razonamiento.append("2. El espacio de búsqueda se reduce a la mitad en cada iteración.")
            razonamiento.append("3. Número de iteraciones: log₂(n)")
            razonamiento.append("4. Complejidad: O(log n)")
            return ComplexityResult(
                big_o="O(log n)",
                theta="Θ(log n)",
                omega="Ω(1)",
                tight_bound="Θ(log n) - Búsqueda Binaria",
                razonamiento=razonamiento,
                relacion_recurrencia="T(n) = T(n/2) + O(1)",
                tecnica_aplicada="Búsqueda Binaria - Divide y Conquista",
                tabla_costos=tabla_costos,
                caso_mejor="Ω(1) si el elemento está en el medio",
                caso_promedio="Θ(log n)",
                caso_peor="O(log n)",
                espacio="O(1)"
            )
        
        # Caso 3: Algoritmos recursivos
        if estructura["tiene_recursion"]:
            if estructura["divide_conquista"]:
                # Aplicar Teorema Maestro
                razonamiento.append("1. Se detectó un patrón de Divide y Conquista.")
                razonamiento.append("2. El problema se divide en subproblemas más pequeños.")
                
                # Determinar a y b basados en el código
                a = max(2, estructura["llamadas_recursivas"])  # Número de llamadas recursivas
                b = 2  # Típicamente se divide a la mitad
                
                big_o, theta, maestro_razonamiento = self._aplicar_teorema_maestro(a, b, "O(n)")
                razonamiento.extend(maestro_razonamiento)
                
                return ComplexityResult(
                    big_o=big_o,
                    theta=theta,
                    omega="Ω(n)",
                    tight_bound=f"{theta} - Divide y Conquista",
                    razonamiento=razonamiento,
                    relacion_recurrencia=f"T(n) = {a}T(n/{b}) + O(n)",
                    tecnica_aplicada="Divide y Conquista - Teorema Maestro",
                    tabla_costos=tabla_costos,
                    espacio="O(log n) para la pila de recursión"
                )
            
            elif estructura["tipo_recursion"] == "Lineal":
                razonamiento.append("1. Se detectó recursión lineal simple.")
                razonamiento.append("2. Cada llamada procesa un elemento y hace una llamada recursiva.")
                razonamiento.append("3. Relación de recurrencia: T(n) = T(n-1) + O(1)")
                razonamiento.append("4. Resolviendo por sustitución: T(n) = O(n)")
                return ComplexityResult(
                    big_o="O(n)",
                    theta="Θ(n)",
                    omega="Ω(1)",
                    tight_bound="Θ(n) - Recursión Lineal",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T(n) = T(n-1) + O(1)",
                    tecnica_aplicada="Recursión Lineal - Método de Sustitución",
                    tabla_costos=tabla_costos,
                    espacio="O(n) para la pila de recursión"
                )
            
            else:  # Recursión múltiple
                razonamiento.append("1. Se detectó recursión múltiple.")
                razonamiento.append(f"2. Cada llamada genera {estructura['llamadas_recursivas']} llamadas recursivas.")
                razonamiento.append("3. Análisis por Árbol de Recursión:")
                razonamiento.append("   - Altura del árbol: n")
                razonamiento.append("   - Nodos por nivel: 2^k")
                razonamiento.append("   - Total de nodos: 2^n - 1")
                razonamiento.append("4. Complejidad exponencial: T(n) = O(2^n)")
                return ComplexityResult(
                    big_o="O(2^n)",
                    theta="Θ(2^n)",
                    omega="Ω(2^n)",
                    tight_bound="Θ(2^n) - Recursión Exponencial",
                    razonamiento=razonamiento,
                    relacion_recurrencia="T(n) = 2T(n-1) + O(1)",
                    tecnica_aplicada="Árbol de Recursión - Análisis Exponencial",
                    tabla_costos=tabla_costos,
                    espacio="O(n) para la pila de recursión"
                )
        
        # Caso 4: Backtracking
        if estructura["backtracking"]:
            razonamiento.append("1. Se detectó un patrón de Backtracking.")
            razonamiento.append("2. Exploración exhaustiva con poda.")
            razonamiento.append("3. Complejidad típica: O(k^n) o O(n!)")
            return ComplexityResult(
                big_o="O(k^n)",
                theta="Θ(k^n)",
                omega="Ω(1)",
                tight_bound="O(k^n) - Backtracking",
                razonamiento=razonamiento,
                tecnica_aplicada="Backtracking",
                tabla_costos=tabla_costos,
                espacio="O(n) para el estado"
            )
        
        # Caso 5: Ciclos anidados
        if estructura["ciclos_anidados"] >= 2:
            k = estructura["ciclos_anidados"]
            razonamiento.append(f"1. Se detectaron {k} niveles de ciclos anidados.")
            razonamiento.append("2. Cada ciclo itera sobre n elementos.")
            razonamiento.append(f"3. Total de iteraciones: n × n × ... ({k} veces) = n^{k}")
            razonamiento.append(f"4. Complejidad total: O(n^{k})")
            return ComplexityResult(
                big_o=f"O(n^{k})",
                theta=f"Θ(n^{k})",
                omega="Ω(1)",
                tight_bound=f"Θ(n^{k}) - Ciclos Anidados",
                razonamiento=razonamiento,
                relacion_recurrencia="",
                tecnica_aplicada=f"Análisis de {k} Ciclos Anidados",
                tabla_costos=tabla_costos,
                espacio="O(1)"
            )
        
        # Caso 6: Un solo ciclo
        if estructura["bucles_simples"] >= 1:
            razonamiento.append("1. Se detectó un ciclo simple que itera sobre n elementos.")
            razonamiento.append("2. Cada iteración realiza operaciones de tiempo constante.")
            razonamiento.append("3. Complejidad total: O(n)")
            razonamiento.append("4. Mejor caso: Ω(1) si termina anticipadamente.")
            return ComplexityResult(
                big_o="O(n)",
                theta="Θ(n)",
                omega="Ω(1)",
                tight_bound="Θ(n) - Iteración Lineal",
                razonamiento=razonamiento,
                relacion_recurrencia="",
                tecnica_aplicada="Análisis Iterativo Simple",
                tabla_costos=tabla_costos,
                espacio="O(1)"
            )
        
        # Caso 7: Solo condicionales y operaciones constantes
        razonamiento.append("1. No se detectaron ciclos ni recursión.")
        razonamiento.append("2. Solo operaciones y condicionales de tiempo constante.")
        razonamiento.append("3. Complejidad total: O(1)")
        return ComplexityResult(
            big_o="O(1)",
            theta="Θ(1)",
            omega="Ω(1)",
            tight_bound="Θ(1) - Tiempo Constante",
            razonamiento=razonamiento,
            relacion_recurrencia="",
            tecnica_aplicada="Análisis de Tiempo Constante",
            tabla_costos=tabla_costos,
            espacio="O(1)"
        )
    
    def _aplicar_tecnica_forzada(
        self,
        tecnica: str,
        estructura: Dict[str, Any],
        tabla_costos: List[InstructionCost],
        pseudocode: str
    ) -> ComplexityResult:
        """Aplica una técnica de análisis específica forzada por el usuario."""
        codigo_upper = pseudocode.upper()
        razonamiento = []
        
        if tecnica == "teorema_maestro":
            razonamiento.append("📐 TÉCNICA FORZADA: Teorema Maestro")
            razonamiento.append("1. Buscando patrón T(n) = aT(n/b) + f(n)")
            
            # Detectar parámetros de recurrencia
            a = estructura.get("llamadas_recursivas", 2)
            b = 2  # División típica
            
            if "MITAD" in codigo_upper or "/2" in pseudocode or "// 2" in pseudocode:
                b = 2
            elif "/3" in pseudocode:
                b = 3
            
            log_b_a = math.log(a) / math.log(b) if b > 1 else 1
            
            razonamiento.append(f"2. Parámetros detectados: a={a}, b={b}")
            razonamiento.append(f"3. log_b(a) = log_{b}({a}) ≈ {log_b_a:.2f}")
            
            # Determinar caso del Teorema Maestro
            if estructura["ciclos_anidados"] == 0:
                razonamiento.append(f"4. f(n) = O(1), comparando con n^{log_b_a:.2f}")
                if log_b_a > 0:
                    razonamiento.append(f"5. Caso 1: f(n) = O(n^(log_b(a)-ε))")
                    razonamiento.append(f"6. Resultado: Θ(n^{log_b_a:.2f})")
                    return ComplexityResult(
                        big_o=f"O(n^{log_b_a:.1f})" if log_b_a != 1 else "O(n)",
                        theta=f"Θ(n^{log_b_a:.1f})" if log_b_a != 1 else "Θ(n)",
                        omega=f"Ω(n^{log_b_a:.1f})" if log_b_a != 1 else "Ω(n)",
                        tight_bound=f"Θ(n^{log_b_a:.1f}) - Teorema Maestro Caso 1",
                        razonamiento=razonamiento,
                        relacion_recurrencia=f"T(n) = {a}T(n/{b}) + O(1)",
                        tecnica_aplicada="Teorema Maestro - Caso 1",
                        tabla_costos=tabla_costos
                    )
            else:
                razonamiento.append("4. f(n) = O(n), trabajo lineal por nivel")
                razonamiento.append("5. Caso 2: f(n) = Θ(n^log_b(a))")
                razonamiento.append("6. Resultado: Θ(n log n)")
                return ComplexityResult(
                    big_o="O(n log n)",
                    theta="Θ(n log n)",
                    omega="Ω(n log n)",
                    tight_bound="Θ(n log n) - Teorema Maestro Caso 2",
                    razonamiento=razonamiento,
                    relacion_recurrencia=f"T(n) = {a}T(n/{b}) + O(n)",
                    tecnica_aplicada="Teorema Maestro - Caso 2",
                    tabla_costos=tabla_costos
                )
        
        elif tecnica == "sustitucion":
            razonamiento.append("🔄 TÉCNICA FORZADA: Método de Sustitución")
            razonamiento.append("1. Asumimos una forma de la solución y verificamos por inducción")
            
            if estructura["tiene_recursion"]:
                if estructura["divide_conquista"]:
                    razonamiento.append("2. Hipótesis: T(n) ≤ cn log n para alguna constante c")
                    razonamiento.append("3. Paso inductivo: T(n) = 2T(n/2) + n")
                    razonamiento.append("4. Sustituyendo: T(n) ≤ 2(c(n/2)log(n/2)) + n")
                    razonamiento.append("5. Verificación: T(n) ≤ cn log n - cn + n ≤ cn log n ✓")
                    return ComplexityResult(
                        big_o="O(n log n)",
                        theta="Θ(n log n)",
                        omega="Ω(n log n)",
                        tight_bound="Θ(n log n) - Verificado por Sustitución",
                        razonamiento=razonamiento,
                        tecnica_aplicada="Método de Sustitución",
                        tabla_costos=tabla_costos
                    )
                else:
                    razonamiento.append("2. Hipótesis: T(n) ≤ cn para alguna constante c")
                    razonamiento.append("3. Paso inductivo: T(n) = T(n-1) + O(1)")
                    razonamiento.append("4. Sustituyendo: T(n) ≤ c(n-1) + 1 ≤ cn ✓")
                    return ComplexityResult(
                        big_o="O(n)",
                        theta="Θ(n)",
                        omega="Ω(n)",
                        tight_bound="Θ(n) - Verificado por Sustitución",
                        razonamiento=razonamiento,
                        tecnica_aplicada="Método de Sustitución",
                        tabla_costos=tabla_costos
                    )
            else:
                razonamiento.append("2. Sin recursión, método no aplicable óptimamente")
                razonamiento.append("3. Usando conteo directo de operaciones")
        
        elif tecnica == "arbol_recursion":
            razonamiento.append("🌳 TÉCNICA FORZADA: Árbol de Recursión")
            
            if estructura["tiene_recursion"]:
                a = max(estructura.get("llamadas_recursivas", 2), 2)
                razonamiento.append(f"1. Cada nodo genera {a} subproblemas")
                razonamiento.append("2. Profundidad del árbol: log n niveles")
                razonamiento.append(f"3. Nodos en nivel i: {a}^i")
                
                if estructura["divide_conquista"]:
                    razonamiento.append("4. Trabajo por nodo: O(n/2^i)")
                    razonamiento.append(f"5. Trabajo total nivel i: {a}^i × n/{a}^i = n")
                    razonamiento.append("6. Sumando log n niveles: O(n log n)")
                    return ComplexityResult(
                        big_o="O(n log n)",
                        theta="Θ(n log n)",
                        omega="Ω(n log n)",
                        tight_bound="Θ(n log n) - Árbol de Recursión",
                        razonamiento=razonamiento,
                        tecnica_aplicada="Árbol de Recursión",
                        tabla_costos=tabla_costos
                    )
                else:
                    razonamiento.append("4. Trabajo por nodo: O(1)")
                    razonamiento.append(f"5. Total nodos: Σ {a}^i = O({a}^n)")
                    return ComplexityResult(
                        big_o=f"O({a}^n)",
                        theta=f"Θ({a}^n)",
                        omega=f"Ω({a}^n)",
                        tight_bound=f"Θ({a}^n) - Árbol de Recursión Exponencial",
                        razonamiento=razonamiento,
                        tecnica_aplicada="Árbol de Recursión",
                        tabla_costos=tabla_costos
                    )
            else:
                razonamiento.append("1. Sin recursión detectada")
                razonamiento.append("2. Técnica no aplicable, usando conteo")
        
        elif tecnica == "conteo":
            razonamiento.append("📊 TÉCNICA FORZADA: Conteo de Operaciones")
            razonamiento.append(f"1. Total de instrucciones analizadas: {len(tabla_costos)}")
            
            ciclos = estructura["ciclos_anidados"]
            simples = estructura["bucles_simples"]
            
            if ciclos >= 3:
                razonamiento.append(f"2. Ciclos anidados detectados: {ciclos}")
                razonamiento.append("3. Multiplicando iteraciones: n × n × n = n³")
                return ComplexityResult(
                    big_o="O(n³)",
                    theta="Θ(n³)",
                    omega="Ω(n³)",
                    tight_bound="Θ(n³) - Conteo de Operaciones",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Conteo de Operaciones",
                    tabla_costos=tabla_costos
                )
            elif ciclos >= 2:
                razonamiento.append(f"2. Ciclos anidados detectados: {ciclos}")
                razonamiento.append("3. Multiplicando iteraciones: n × n = n²")
                return ComplexityResult(
                    big_o="O(n²)",
                    theta="Θ(n²)",
                    omega="Ω(n²)",
                    tight_bound="Θ(n²) - Conteo de Operaciones",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Conteo de Operaciones",
                    tabla_costos=tabla_costos
                )
            elif simples >= 1:
                razonamiento.append(f"2. Ciclos simples detectados: {simples}")
                razonamiento.append("3. Iteraciones: n")
                return ComplexityResult(
                    big_o="O(n)",
                    theta="Θ(n)",
                    omega="Ω(n)",
                    tight_bound="Θ(n) - Conteo de Operaciones",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Conteo de Operaciones",
                    tabla_costos=tabla_costos
                )
            else:
                razonamiento.append("2. Sin ciclos, operaciones constantes")
                return ComplexityResult(
                    big_o="O(1)",
                    theta="Θ(1)",
                    omega="Ω(1)",
                    tight_bound="Θ(1) - Conteo de Operaciones",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Conteo de Operaciones",
                    tabla_costos=tabla_costos
                )
        
        elif tecnica == "grafos":
            razonamiento.append("🔗 TÉCNICA FORZADA: Análisis de Grafos")
            razonamiento.append("1. Analizando como algoritmo de grafos")
            razonamiento.append("2. V = número de vértices, E = número de aristas")
            
            if "BFS" in codigo_upper or estructura["usa_cola"]:
                razonamiento.append("3. Patrón BFS detectado")
            elif "DFS" in codigo_upper or estructura["usa_pila"]:
                razonamiento.append("3. Patrón DFS detectado")
            else:
                razonamiento.append("3. Recorrido genérico de grafos")
            
            razonamiento.append("4. Cada vértice visitado una vez: O(V)")
            razonamiento.append("5. Cada arista examinada una vez: O(E)")
            return ComplexityResult(
                big_o="O(V + E)",
                theta="Θ(V + E)",
                omega="Ω(V)",
                tight_bound="Θ(V + E) - Análisis de Grafos",
                razonamiento=razonamiento,
                tecnica_aplicada="Análisis de Grafos",
                tabla_costos=tabla_costos,
                espacio="O(V)"
            )
        
        elif tecnica == "programacion_dinamica":
            razonamiento.append("💾 TÉCNICA FORZADA: Programación Dinámica")
            razonamiento.append("1. Analizando como algoritmo de Programación Dinámica")
            
            # Detectar patrón de DP 2D explícito (dp[i][j], tabla[x][y])
            import re
            dp_2d_pattern = re.search(r'\[\s*\w+\s*\]\s*\[\s*\w+\s*\]', pseudocode)
            
            # Caso Mochila 0/1
            if any(kw in codigo_upper for kw in ["MOCHILA", "KNAPSACK", "PESO"]):
                razonamiento.append("2. Problema de Mochila 0/1 detectado")
                razonamiento.append("3. Tabla de n items × W capacidad")
                return ComplexityResult(
                    big_o="O(nW)",
                    theta="Θ(nW)",
                    omega="Ω(nW)",
                    tight_bound="Θ(nW) - Mochila 0/1",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Programación Dinámica - Mochila",
                    tabla_costos=tabla_costos,
                    espacio="O(nW)"
                )
            # Caso DP 2D explícito (doble índice en el código)
            elif dp_2d_pattern or estructura["ciclos_anidados"] >= 2:
                razonamiento.append("2. Tabla DP bidimensional detectada")
                razonamiento.append("3. Complejidad: O(n²) o O(nm)")
                return ComplexityResult(
                    big_o="O(n²)",
                    theta="Θ(n²)",
                    omega="Ω(n²)",
                    tight_bound="Θ(n²) - Programación Dinámica 2D",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Programación Dinámica",
                    tabla_costos=tabla_costos,
                    espacio="O(n²)"
                )
            # Caso DP 1D (Fibonacci, escaleras, etc.)
            else:
                razonamiento.append("2. Tabla DP unidimensional detectada")
                razonamiento.append("3. Un solo recorrido sobre n elementos")
                razonamiento.append("4. Complejidad: O(n)")
                return ComplexityResult(
                    big_o="O(n)",
                    theta="Θ(n)",
                    omega="Ω(n)",
                    tight_bound="Θ(n) - Programación Dinámica 1D",
                    razonamiento=razonamiento,
                    tecnica_aplicada="Programación Dinámica",
                    tabla_costos=tabla_costos,
                    espacio="O(n)"
                )
        
        # Fallback: análisis automático
        razonamiento.append("⚠️ Técnica no reconocida, usando análisis automático")
        return ComplexityResult(
            big_o="O(n)",
            theta="Θ(n)",
            omega="Ω(1)",
            tight_bound="Complejidad estimada",
            razonamiento=razonamiento,
            tecnica_aplicada="Análisis Automático",
            tabla_costos=tabla_costos
        )
