"""Execution tracer for step-by-step algorithm analysis."""

from dataclasses import dataclass
from typing import List, Dict, Any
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


class ExecutionTracer:
    """Genera trazas de ejecución paso a paso."""
    
    def __init__(self):
        self.pasos: List[ExecutionStep] = []
        self.variables: Dict[str, Any] = {}
        self.costo_total: float = 0.0
    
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
        
        lineas = pseudocode.splitlines()
        paso_num = 1
        
        for idx, linea in enumerate(lineas, 1):
            linea_limpia = linea.strip()
            if not linea_limpia or linea_limpia.startswith('//'):
                continue
            
            # Simular ejecución de cada tipo de instrucción
            paso = self._simular_linea(paso_num, idx, linea_limpia)
            if paso:
                self.pasos.append(paso)
                paso_num += 1
        
        return self.pasos
    
    def _simular_linea(self, paso: int, linea: int, codigo: str) -> ExecutionStep:
        """Simula la ejecución de una línea de código."""
        firma = codigo.upper()
        
        # ALGORITMO / INICIO / FIN
        if any(kw in firma for kw in ["ALGORITMO", "INICIO", "FIN"]):
            if "ALGORITMO" in firma:
                self.costo_total += 0.1
                return ExecutionStep(
                    paso=paso,
                    linea=linea,
                    operacion=codigo[:60],
                    variables=self.variables.copy(),
                    costo_acumulado=self.costo_total,
                    explicacion="Declaración del algoritmo"
                )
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
                explicacion="Inicialización de ciclo FOR"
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
                explicacion="Evaluación de condición de ciclo WHILE"
            )
        
        # SI ... ENTONCES
        if "SI" in firma and "ENTONCES" in firma:
            self.costo_total += 0.3
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Evaluación de condición IF"
            )
        
        # Asignación
        if "<-" in codigo or "=" in codigo:
            # Extraer variable y valor
            match = re.search(r'(\w+)\s*(<-|=)\s*(.+)', codigo)
            if match:
                var, _, expresion = match.groups()
                # Evaluar expresión simple
                try:
                    # Si es un número
                    if expresion.strip().isdigit():
                        self.variables[var] = int(expresion.strip())
                    # Si es una operación simple
                    elif '+' in expresion or '-' in expresion or '*' in expresion:
                        # Evaluar de forma segura (simulada)
                        self.variables[var] = f"resultado de {expresion}"
                    else:
                        self.variables[var] = expresion.strip()
                except:
                    self.variables[var] = expresion.strip()
            
            self.costo_total += 0.2
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Asignación de variable"
            )
        
        # LLAMAR (recursión)
        if "LLAMAR" in firma:
            self.costo_total += 2.0
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Llamada recursiva (push stack)"
            )
        
        # RETORNAR
        if "RETORNAR" in firma:
            self.costo_total += 0.1
            return ExecutionStep(
                paso=paso,
                linea=linea,
                operacion=codigo[:60],
                variables=self.variables.copy(),
                costo_acumulado=self.costo_total,
                explicacion="Retorno de función (pop stack)"
            )
        
        # Operación genérica
        self.costo_total += 0.5
        return ExecutionStep(
            paso=paso,
            linea=linea,
            operacion=codigo[:60],
            variables=self.variables.copy(),
            costo_acumulado=self.costo_total,
            explicacion="Operación aritmética/lógica"
        )
    
    def generar_tabla_html(self, pasos: List[ExecutionStep]) -> str:
        """Genera tabla HTML de la traza de ejecución."""
        html = """
        <table style="width:100%; border-collapse: collapse; font-size: 14px;">
        <thead style="background-color: #2b7cff; color: white;">
            <tr>
                <th style="padding: 8px; border: 1px solid #ddd;">Paso</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Línea</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Operación</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Variables</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Costo (μs)</th>
                <th style="padding: 8px; border: 1px solid #ddd;">Explicación</th>
            </tr>
        </thead>
        <tbody>
        """
        
        for paso in pasos:
            vars_str = ", ".join([f"{k}={v}" for k, v in paso.variables.items()]) if paso.variables else "—"
            html += f"""
            <tr style="background-color: {'#f9f9f9' if paso.paso % 2 == 0 else 'white'};">
                <td style="padding: 6px; border: 1px solid #ddd; text-align: center;">{paso.paso}</td>
                <td style="padding: 6px; border: 1px solid #ddd; text-align: center;">{paso.linea}</td>
                <td style="padding: 6px; border: 1px solid #ddd;"><code>{paso.operacion}</code></td>
                <td style="padding: 6px; border: 1px solid #ddd; font-size: 12px;">{vars_str}</td>
                <td style="padding: 6px; border: 1px solid #ddd; text-align: right;">{paso.costo_acumulado:.2f}</td>
                <td style="padding: 6px; border: 1px solid #ddd; font-size: 12px;">{paso.explicacion}</td>
            </tr>
            """
        
        html += """
        </tbody>
        </table>
        """
        return html
    
    def generar_pila_llamadas(self, pseudocode: str) -> str:
        """Genera visualización de pila de llamadas para funciones recursivas."""
        lineas = pseudocode.splitlines()
        llamadas = []
        
        for linea in lineas:
            if "LLAMAR" in linea.upper():
                # Extraer nombre de función
                match = re.search(r'LLAMAR\s+(\w+)', linea, re.IGNORECASE)
                if match:
                    llamadas.append(match.group(1))
        
        if not llamadas:
            return "No se detectaron llamadas recursivas."
        
        # Generar representación visual
        pila = []
        nivel = 0
        for llamada in llamadas:
            pila.append("  " * nivel + f"└─ {llamada}(n)")
            nivel += 1
        
        return "\n".join(pila)
