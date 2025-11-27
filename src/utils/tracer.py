"""Execution tracer for step-by-step algorithm analysis."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
import re


@dataclass
class ExecutionStep:
    """Representa un paso en la ejecución del algoritmo."""
    paso: int
    linea: int
    operacion: str
    variables: Dict[str, Any]
    costo_acumulado: float
    explicacion: str
    profundidad: int = 0  # Nivel de anidamiento/recursión
    tipo: str = "OPERACION"  # CICLO, CONDICIONAL, LLAMADA, RETORNO, etc.


@dataclass
class CallStackFrame:
    """Representa un marco en la pila de llamadas."""
    nombre_funcion: str
    parametros: Dict[str, Any]
    profundidad: int
    linea_llamada: int
    variables_locales: Dict[str, Any] = field(default_factory=dict)
    estado: str = "ACTIVO"  # ACTIVO, RETORNADO, ESPERANDO


class ExecutionTracer:
    """Genera trazas de ejecución paso a paso con pila de llamadas detallada."""
    
    def __init__(self):
        self.pasos: List[ExecutionStep] = []
        self.variables: Dict[str, Any] = {}
        self.costo_total: float = 0.0
        self.profundidad_actual: int = 0
        self.pila_llamadas: List[CallStackFrame] = []
        self.historial_pila: List[List[CallStackFrame]] = []
    
    def trace(self, pseudocode: str, input_values: Dict[str, Any] = None) -> List[ExecutionStep]:
        """
        Genera una traza de ejecución simulada del pseudocódigo.
        
        Args:
            pseudocode: Pseudocódigo a ejecutar
            input_values: Valores de entrada (e.g., {"n": 5, "arreglo": [1,2,3,4,5]})
        
        Returns:
            Lista de pasos de ejecución
        """
        self.pasos = []
        self.variables = input_values.copy() if input_values else {}
        self.costo_total = 0.0
        self.profundidad_actual = 0
        self.pila_llamadas = []
        self.historial_pila = []
        
        lineas = pseudocode.splitlines()
        paso_num = 1
        
        for idx, linea in enumerate(lineas, 1):
            linea_limpia = linea.strip()
            if not linea_limpia or linea_limpia.startswith('//'):
                continue
            
            # Calcular indentación como indicador de profundidad
            indentacion = len(linea) - len(linea.lstrip())
            self.profundidad_actual = indentacion // 4
            
            # Simular ejecución de cada tipo de instrucción
            paso = self._simular_linea(paso_num, idx, linea_limpia)
            if paso:
                self.pasos.append(paso)
                paso_num += 1
        
        return self.pasos
    
    def _simular_linea(self, paso: int, linea: int, codigo: str) -> Optional[ExecutionStep]:
        """Simula la ejecución de una línea de código."""
        firma = codigo.upper()
        
        # ALGORITMO / INICIO / FIN
        if "ALGORITMO" in firma:
            # Extraer nombre del algoritmo
            match = re.search(r'ALGORITMO\s+(\w+)', firma)
            nombre = match.group(1) if match else "main"
            self.pila_llamadas.append(CallStackFrame(
                nombre_funcion=nombre,
                parametros=self.variables.copy(),
                profundidad=0,
                linea_llamada=linea
            ))
            self._guardar_estado_pila()
            self.costo_total += 0.1
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion=f"Declaración del algoritmo '{nombre}'",
                profundidad=0,
                tipo="DECLARACION"
            )
        
        if "INICIO" in firma and "FIN" not in firma:
            return None  # No generar paso para INICIO
        
        if firma.strip() == "FIN" or firma.startswith("FIN_"):
            if "FIN_PARA" in firma or "FIN_MIENTRAS" in firma:
                self.costo_total += 0.1
                return ExecutionStep(
                    paso=paso,
                    linea=linea,
                    operacion=codigo[:60],
                    variables=self.variables.copy(),
                    costo_acumulado=self.costo_total,
                    explicacion="Fin de ciclo - verificar condición",
                    profundidad=self.profundidad_actual,
                    tipo="FIN_CICLO"
                )
            elif "FIN_SI" in firma:
                return None  # No generar paso para FIN_SI
            return None
        
        # PARA
        if "PARA" in firma:
            # Extraer variable e inicialización
            match = re.search(r'PARA\s+(\w+)\s*<-\s*(\d+)', firma)
            if match:
                var, valor = match.groups()
                self.variables[var.lower()] = int(valor)
            self.costo_total += 0.5
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Inicialización de ciclo FOR",
                profundidad=self.profundidad_actual,
                tipo="CICLO"
            )
        
        # MIENTRAS
        if "MIENTRAS" in firma:
            self.costo_total += 0.5
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Evaluación de condición de ciclo WHILE",
                profundidad=self.profundidad_actual,
                tipo="CICLO"
            )
        
        # SI ... ENTONCES
        if "SI" in firma and ("ENTONCES" in firma or ":" in codigo):
            self.costo_total += 0.3
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Evaluación de condición IF",
                profundidad=self.profundidad_actual,
                tipo="CONDICIONAL"
            )
        
        # SINO
        if "SINO" in firma:
            self.costo_total += 0.1
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Rama ELSE del condicional",
                profundidad=self.profundidad_actual,
                tipo="CONDICIONAL"
            )
        
        # LLAMAR (recursión)
        if "LLAMAR" in firma:
            # Extraer nombre de función y parámetros
            match = re.search(r'LLAMAR\s+(\w+)\s*\(([^)]*)\)', codigo, re.IGNORECASE)
            if match:
                nombre_func = match.group(1)
                params_str = match.group(2)
                params = {}
                if params_str:
                    for param in params_str.split(','):
                        param = param.strip()
                        if param:
                            params[param] = self.variables.get(param, param)
                
                # Push a la pila de llamadas
                nuevo_frame = CallStackFrame(
                    nombre_funcion=nombre_func,
                    parametros=params,
                    profundidad=len(self.pila_llamadas),
                    linea_llamada=linea
                )
                self.pila_llamadas.append(nuevo_frame)
                self._guardar_estado_pila()
            
            self.costo_total += 2.0
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion=f"Llamada recursiva - Push stack (nivel {len(self.pila_llamadas)})",
                profundidad=len(self.pila_llamadas) - 1,
                tipo="LLAMADA"
            )
        
        # RETORNAR
        if "RETORNAR" in firma:
            # Pop de la pila de llamadas
            valor_retorno = "?"
            match = re.search(r'RETORNAR\s+(.+)', codigo, re.IGNORECASE)
            if match:
                valor_retorno = match.group(1).strip()
            
            if self.pila_llamadas:
                frame = self.pila_llamadas.pop()
                frame.estado = "RETORNADO"
                self._guardar_estado_pila()
            
            self.costo_total += 0.1
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion=f"Retorno = {valor_retorno} - Pop stack (nivel {len(self.pila_llamadas)})",
                profundidad=len(self.pila_llamadas),
                tipo="RETORNO"
            )
        
        # Estructuras de datos (Cola, Pila)
        if any(kw in firma for kw in ["ENCOLAR", "DESENCOLAR", "APILAR", "DESAPILAR"]):
            self.costo_total += 0.3
            op_tipo = "Cola" if "COLA" in firma or "ENCOLAR" in firma or "DESENCOLAR" in firma else "Pila"
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion=f"Operación sobre {op_tipo}",
                profundidad=self.profundidad_actual,
                tipo="ESTRUCTURA"
            )
        
        # Asignación
        if "<-" in codigo or ("=" in codigo and "==" not in codigo and "<=" not in codigo and ">=" not in codigo):
            # Extraer variable y valor
            match = re.search(r'(\w+)\s*(<-|=)\s*(.+)', codigo)
            if match:
                var, _, expresion = match.groups()
                # Evaluar expresión simple
                try:
                    expr_limpia = expresion.strip()
                    if expr_limpia.isdigit():
                        self.variables[var] = int(expr_limpia)
                    elif re.match(r'^[\d\s+\-*/()]+$', expr_limpia):
                        # Expresión aritmética simple
                        try:
                            self.variables[var] = eval(expr_limpia)
                        except:
                            self.variables[var] = f"expr({expr_limpia})"
                    else:
                        self.variables[var] = expr_limpia
                except:
                    self.variables[var] = expresion.strip()
            
            self.costo_total += 0.2
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Asignación de variable",
                profundidad=self.profundidad_actual,
                tipo="ASIGNACION"
            )
        
        # Operación genérica
        self.costo_total += 0.5
        return ExecutionStep(
            paso=paso,
            linea=linea,
            operacion=codigo[:60],
            variables=self.variables.copy(),
            costo_acumulado=self.costo_total,
            explicacion="Operación aritmética/lógica",
            profundidad=self.profundidad_actual,
            tipo="OPERACION"
        )
    
    def _guardar_estado_pila(self):
        """Guarda el estado actual de la pila para historial."""
        estado = []
        for frame in self.pila_llamadas:
            estado.append(CallStackFrame(
                nombre_funcion=frame.nombre_funcion,
                parametros=frame.parametros.copy(),
                profundidad=frame.profundidad,
                linea_llamada=frame.linea_llamada,
                variables_locales=frame.variables_locales.copy(),
                estado=frame.estado
            ))
        self.historial_pila.append(estado)
    
    def generar_tabla_html(self, pasos: List[ExecutionStep]) -> str:
        """Genera tabla HTML de la traza de ejecución."""
        html = """
        <table style="width:100%; border-collapse: collapse; font-size: 14px;">
        <thead style="background-color: #2b7cff; color: white;">
            <tr>
                <th style="padding: 8px; border: 1px solid #ddd;">Paso</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Línea</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Prof.</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Tipo</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Operación</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Variables</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Costo (μs)</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Explicación</th>
            </tr>
        </thead>
        <tbody>
        """
        
        tipo_colores = {
            "LLAMADA": "#ffcccc",
            "RETORNO": "#ccffcc",
            "CICLO": "#cce5ff",
            "CONDICIONAL": "#fff0cc",
            "ASIGNACION": "#ffffff",
            "OPERACION": "#f5f5f5"
        }
        
        for paso in pasos:
            vars_str = ", ".join([f"{k}={v}" for k, v in paso.variables.items()]) if paso.variables else "—"
            color = tipo_colores.get(paso.tipo, "#ffffff")
            indent = "│ " * paso.profundidad
            html += f"""
            <tr style="background-color: {color};">
                <td style="padding: 6px; border: 1px solid #ddd; text-align: center;">{paso.paso}</td>
                <td style="padding: 6px; border: 1px solid #ddd; text-align: center;">{paso.linea}</td>
                <td style="padding: 6px; border: 1px solid #ddd; text-align: center;">{paso.profundidad}</td>
                <td style="padding: 6px; border: 1px solid #ddd; font-size: 11px;">{paso.tipo}</td>
                <td style="padding: 6px; border: 1px solid #ddd;"><code>{indent}{paso.operacion}</code></td>
                <td style="padding: 6px; border: 1px solid #ddd; font-size: 12px;">{vars_str[:80]}</td>
                <td style="padding: 6px; border: 1px solid #ddd; text-align: right;">{paso.costo_acumulado:.2f}</td>
                <td style="padding: 6px; border: 1px solid #ddd; font-size: 12px;">{paso.explicacion}</td>
            </tr>
            """
        
        html += """
        </tbody>
        </table>
        """
        return html
    
    def generar_pila_llamadas(self, pseudocode: str, n: int = 5) -> str:
        """
        Genera visualización detallada de la pila de llamadas para funciones recursivas.
        
        Args:
            pseudocode: Pseudocódigo a analizar
            n: Valor de n para simular la recursión
        
        Returns:
            Representación textual de la pila de llamadas
        """
        lineas = pseudocode.splitlines()
        
        # Detectar nombre del algoritmo y tipo de recursión
        nombre_algo = "funcion"
        es_recursion_doble = False
        
        for linea in lineas:
            if "ALGORITMO" in linea.upper():
                match = re.search(r'ALGORITMO\s+(\w+)', linea, re.IGNORECASE)
                if match:
                    nombre_algo = match.group(1)
            if linea.upper().count("LLAMAR") >= 2:
                es_recursion_doble = True
        
        llamadas_count = sum(1 for l in lineas if "LLAMAR" in l.upper())
        
        if llamadas_count == 0:
            return "No se detectaron llamadas recursivas."
        
        # Generar visualización según el tipo de recursión
        resultado = []
        resultado.append("╔════════════════════════════════════════════════════════════╗")
        resultado.append("║              PILA DE LLAMADAS RECURSIVAS                    ║")
        resultado.append("╠════════════════════════════════════════════════════════════╣")
        
        if es_recursion_doble or "FIBONACCI" in pseudocode.upper() or llamadas_count >= 2:
            # Recursión tipo Fibonacci (doble)
            resultado.append(f"║  Tipo: Recursión Múltiple (2 llamadas por nivel)          ║")
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            resultado.append(f"║  {nombre_algo}({n})                                           ║")
            resultado.append(f"║  ├── {nombre_algo}({n-1})                                     ║")
            resultado.append(f"║  │   ├── {nombre_algo}({n-2})                                 ║")
            resultado.append(f"║  │   │   ├── {nombre_algo}({n-3}) → caso base               ║")
            resultado.append(f"║  │   │   └── {nombre_algo}({n-4}) → caso base               ║")
            resultado.append(f"║  │   └── {nombre_algo}({n-3}) → caso base                   ║")
            resultado.append(f"║  └── {nombre_algo}({n-2})                                     ║")
            resultado.append(f"║      ├── {nombre_algo}({n-3}) → caso base                   ║")
            resultado.append(f"║      └── {nombre_algo}({n-4}) → caso base                   ║")
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            resultado.append(f"║  Complejidad: O(2^n) = O(2^{n}) ≈ {2**n} llamadas           ║")
        
        elif "HANOI" in pseudocode.upper():
            # Torres de Hanoi
            resultado.append(f"║  Tipo: Recursión Triple (Torres de Hanoi)                 ║")
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            resultado.append(f"║  Hanoi({n}, A, B, C)                                        ║")
            resultado.append(f"║  ├── Hanoi({n-1}, A, C, B)    [mover n-1 discos a auxiliar]║")
            resultado.append(f"║  ├── Mover disco {n} de A a C [mover disco grande]         ║")
            resultado.append(f"║  └── Hanoi({n-1}, B, A, C)    [mover n-1 discos a destino] ║")
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            resultado.append(f"║  Total movimientos: 2^{n} - 1 = {2**n - 1}                  ║")
        
        else:
            # Recursión lineal simple (factorial, suma, etc.)
            resultado.append(f"║  Tipo: Recursión Lineal                                   ║")
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            
            # Mostrar pila creciendo
            resultado.append("║  FASE 1: Crecimiento de la pila (PUSH)                    ║")
            for i in range(min(n, 5), 0, -1):
                nivel = min(n, 5) - i
                indent = "  " * nivel
                resultado.append(f"║  {indent}└── {nombre_algo}({i}) [esperando resultado]      ║")
            resultado.append(f"║  {'  ' * min(n, 5)}└── {nombre_algo}(0) = caso base           ║")
            
            resultado.append("║                                                            ║")
            resultado.append("║  FASE 2: Desenrollado de la pila (POP)                    ║")
            
            for i in range(1, min(n, 5) + 1):
                nivel = min(n, 5) - i
                indent = "  " * nivel
                resultado.append(f"║  {indent}← {nombre_algo}({i}) retorna resultado           ║")
            
            resultado.append("╠════════════════════════════════════════════════════════════╣")
            resultado.append(f"║  Profundidad máxima de pila: {n} niveles                   ║")
            resultado.append(f"║  Complejidad: O(n) = O({n})                                 ║")
        
        resultado.append("╚════════════════════════════════════════════════════════════╝")
        
        return "\n".join(resultado)
    
    def obtener_resumen(self) -> Dict[str, Any]:
        """Retorna un resumen de la ejecución."""
        return {
            "total_pasos": len(self.pasos),
            "costo_total_microsegundos": self.costo_total,
            "profundidad_maxima": max((p.profundidad for p in self.pasos), default=0),
            "llamadas_recursivas": sum(1 for p in self.pasos if p.tipo == "LLAMADA"),
            "retornos": sum(1 for p in self.pasos if p.tipo == "RETORNO"),
            "ciclos": sum(1 for p in self.pasos if p.tipo == "CICLO"),
            "condicionales": sum(1 for p in self.pasos if p.tipo == "CONDICIONAL"),
            "variables_finales": self.variables.copy()
        }
