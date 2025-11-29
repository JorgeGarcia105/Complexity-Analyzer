# Manual Técnico del Sistema

## Portada

| Campo | Valor |
|-------|-------|
| **Sistema** | Analizador Inteligente de Complejidad Algorítmica con LLMs |
| **Versión** | 1.0.0 |
| **Universidad** | Universidad de Caldas |
| **Programa** | Ingeniería de Sistemas y Computación |
| **Asignatura** | Análisis y Diseño de Algoritmos |
| **Período** | 2025-1 |
| **Fecha** | Enero 2025 |

---

## Índice

1. [Visión General](#1-visión-general)
2. [Arquitectura del Sistema](#2-arquitectura-del-sistema)
3. [Estructura de Módulos](#3-estructura-de-módulos)
4. [Estructura del Proyecto](#4-estructura-del-proyecto)
5. [Diagrama de Clases y API](#5-diagrama-de-clases-y-api)
6. [Implementación Técnica](#6-implementación-técnica)
7. [Análisis de Complejidad del Sistema](#7-análisis-de-complejidad-del-sistema)
8. [Técnicas de Análisis Implementadas](#8-técnicas-de-análisis-implementadas)
9. [Algoritmos Cubiertos](#9-algoritmos-cubiertos)
10. [Pruebas Técnicas](#10-pruebas-técnicas)
11. [Dependencias y Configuración](#11-dependencias-y-configuración)
12. [Seguridad y Límites](#12-seguridad-y-límites)
13. [Mantenimiento y Extensibilidad](#13-mantenimiento-y-extensibilidad)
14. [Referencias](#14-referencias)

---

## 1. Visión General

### 1.1 Propósito

El **Analizador Inteligente de Complejidad Algorítmica** es un sistema que automatiza el análisis de complejidad de algoritmos expresados en pseudocódigo estructurado. Combina técnicas clásicas de análisis algorítmico con validación opcional mediante modelos de lenguaje grande (LLMs).

### 1.2 Características Principales

- **Análisis Multi-Notación**: Calcula complejidad en notación Big-O ($O$), Theta ($\Theta$) y Omega ($\Omega$)
- **6 Técnicas de Análisis**: Teorema Maestro, Sustitución, Árbol de Recursión, Conteo de Operaciones, Análisis de Grafos, Programación Dinámica
- **Visualización Interactiva**: Árboles de recursión, diagramas de flujo, gráficas comparativas
- **Traza Paso a Paso**: Seguimiento detallado de la ejecución con pila de llamadas
- **40+ Algoritmos**: Biblioteca extensa de ejemplos probados
- **Validación LLM**: Integración opcional con Google Gemini 1.5 Flash
- **100% Offline**: Funciona completamente sin conexión a internet

### 1.3 Tecnologías Utilizadas

| Componente | Tecnología | Versión |
|------------|------------|---------|
| Lenguaje | Python | 3.11+ |
| Framework Web | Streamlit | 1.28+ |
| Visualización | Plotly, Graphviz | Última |
| LLM (opcional) | Google Gemini | 1.5 Flash |
| Testing | pytest | 7.0+ |

---

## 2. Arquitectura del Sistema

### 2.1 Diagrama de Arquitectura General

```mermaid
flowchart TB
    subgraph "Capa de Presentación"
        WEB[Webapp Streamlit]
        CLI[CLI main.py]
    end
    
    subgraph "Capa de Procesamiento"
        PARSER[Parser<br>Tokenización]
        VALIDATOR[Validator<br>Patrones]
        COMPLEXITY[Complexity<br>Análisis]
    end
    
    subgraph "Capa de Utilidades"
        DIAGRAM[Diagram<br>Visualización]
        TRACER[Tracer<br>Seguimiento]
    end
    
    subgraph "Capa de Integración"
        LLM[Validador LLM<br>Gemini API]
    end
    
    subgraph "Almacenamiento"
        EXAMPLES[Ejemplos<br>40+ algoritmos]
        DOCS[Documentación]
    end
    
    WEB --> PARSER
    CLI --> PARSER
    PARSER --> VALIDATOR
    VALIDATOR --> COMPLEXITY
    COMPLEXITY --> DIAGRAM
    COMPLEXITY --> TRACER
    COMPLEXITY -.-> LLM
    EXAMPLES --> PARSER
```

### 2.2 Flujo de Procesamiento

```mermaid
sequenceDiagram
    actor U as Usuario
    participant W as Webapp
    participant P as Parser
    participant V as Validator
    participant C as Complexity
    participant D as Diagram
    participant L as LLM (Opcional)
    
    U->>W: Ingresa pseudocódigo
    W->>P: Normaliza entrada
    P->>V: Detecta patrones
    V->>C: Aplica técnicas análisis
    
    alt Teorema Maestro aplicable
        C->>C: Aplica Teorema Maestro
    else Recursión detectada
        C->>C: Analiza árbol recursión
    else Ciclos anidados
        C->>C: Cuenta iteraciones
    end
    
    C->>D: Genera visualizaciones
    
    opt Validación LLM activada
        C->>L: Solicita validación
        L-->>C: Confirma/corrige
    end
    
    C-->>W: Retorna resultados
    W-->>U: Muestra análisis completo
```

---

## 3. Estructura de Módulos

### 3.1 Módulo Parser (`src/parser.py`)

**Responsabilidad**: Tokenización y normalización de pseudocódigo.

```python
class NaturalLanguageParser:
    """Convierte lenguaje natural o pseudocódigo a formato normalizado."""
    
    def to_pseudocode(self, texto: str, mode: InputMode) -> str:
        """Normaliza entrada según el modo especificado."""
        
    def _parece_pseudocodigo(self, texto: str) -> bool:
        """Detecta si el texto ya es pseudocódigo estructurado."""
```

**Tokens reconocidos**:
- `ALGORITMO`, `INICIO`, `FIN`
- `PARA`, `MIENTRAS`, `SI`, `SINO`
- `LLAMAR`, `RETORNAR`
- Operadores: `<-`, `=`, `+`, `-`, `*`, `/`

### 3.2 Módulo Validator (`src/validator.py`)

**Responsabilidad**: Detección de patrones algorítmicos conocidos.

```python
@dataclass
class Template:
    nombre: str
    patrones: Iterable[str]
    complejidad_esperada: str
    tecnica: str

class AlgorithmValidator:
    """Compara pseudocódigo contra plantillas conocidas."""
    
    def match_template(self, pseudocode: str) -> Optional[str]:
        """Retorna nombre del patrón que coincide."""
        
    def match_template_detailed(self, pseudocode: str) -> Optional[PatternMatch]:
        """Retorna información detallada del patrón."""
```

**Plantillas implementadas** (24 total):
- Búsquedas: Lineal, Binaria
- Ordenamiento: Merge Sort, QuickSort, Bubble, Insertion, Selection, HeapSort
- Recursión: Factorial, Fibonacci, Hanoi
- DP: Fibonacci DP, Mochila, LCS, Edit Distance
- Grafos: BFS, DFS, Dijkstra
- Greedy: Huffman, Genérico
- Backtracking: N-Reinas, Genérico
- Branch & Bound, Minimax α-β

### 3.3 Módulo Complexity (`src/complexity.py`)

**Responsabilidad**: Análisis de complejidad con múltiples técnicas.

```python
@dataclass
class ComplexityResult:
    O: str           # Cota superior (peor caso)
    Theta: str       # Caso promedio
    Omega: str       # Cota inferior (mejor caso)
    metodo: str      # Técnica utilizada
    explicacion: str # Justificación del análisis
    pasos: List[str] # Pasos del razonamiento

class ComplexityAnalyzer:
    """Motor principal de análisis de complejidad."""
    
    def analyze(self, pseudocode: str) -> Dict[str, str]:
        """Analiza y retorna complejidades."""
        
    def _aplicar_teorema_maestro(self, a: int, b: int, f: str) -> str:
        """Aplica Teorema Maestro para recurrencias T(n) = aT(n/b) + f(n)."""
        
    def _analizar_ciclos_anidados(self, codigo: str) -> str:
        """Cuenta niveles de anidamiento de ciclos."""
```

### 3.4 Módulo Diagram (`src/utils/diagram.py`)

**Responsabilidad**: Generación de visualizaciones.

```python
def generate_recursion_tree_visualization(
    algorithm_type: str, 
    params: dict,
    use_memoization: bool = False
) -> dict:
    """Genera árbol de recursión para diferentes algoritmos."""

def tree_to_dot(nodes: list, edges: list, title: str) -> str:
    """Convierte estructura de árbol a código DOT de Graphviz."""
```

**Algoritmos con visualización de árbol**:
- Fibonacci (con/sin memoización)
- Merge Sort, QuickSort
- Torres de Hanoi
- N-Reinas (con podas)
- Mochila 0/1
- Minimax con α-β
- TSP Branch & Bound

### 3.5 Módulo Tracer (`src/utils/tracer.py`)

**Responsabilidad**: Seguimiento paso a paso de ejecución.

```python
@dataclass
class ExecutionStep:
    paso: int
    linea: int
    operacion: str
    variables: Dict[str, Any]
    costo_acumulado: float
    explicacion: str
    profundidad: int
    tipo: str  # CICLO, CONDICIONAL, LLAMADA, RETORNO

class ExecutionTracer:
    """Genera trazas de ejecución con pila de llamadas."""
    
    def trace(self, pseudocode: str, input_values: Dict) -> List[ExecutionStep]:
        """Genera traza completa de ejecución."""
        
    def generar_pila_llamadas(self, pseudocode: str, n: int) -> str:
        """Visualiza pila de llamadas recursivas."""
```

---

## 4. Estructura del Proyecto

```
AnalizadorComplejidades/
├── docs/                           # Documentación
│   ├── informe_tecnico.md         # Informe técnico completo
│   ├── manual_tecnico.md          # Este documento
│   ├── manual_usuario.md          # Guía de usuario
│   ├── gramática.md               # Especificación EBNF
│   ├── analisis_cumplimiento.md   # Análisis de rúbrica
│   ├── EVALUACION_PROFESOR.md     # Evaluación del proyecto
│   └── diagramas/                 # Diagramas generados
├── src/                           # Código fuente principal
│   ├── __init__.py
│   ├── parser.py                  # Tokenización
│   ├── validator.py               # Detección de patrones
│   ├── complexity.py              # Análisis de complejidad
│   ├── gui.py                     # Interfaz CLI
│   ├── main.py                    # Punto de entrada
│   └── utils/
│       ├── __init__.py
│       ├── diagram.py             # Generación de diagramas
│       ├── text.py                # Utilidades de texto
│       └── tracer.py              # Seguimiento de ejecución
├── tests/                         # Pruebas
│   ├── test_algorithms.py         # Tests unitarios
│   └── ejemplos/                  # 40+ algoritmos de ejemplo
│       ├── quicksort.txt
│       ├── merge_sort.txt
│       ├── fibonacci_dp.txt
│       ├── n_reinas.txt
│       ├── dijkstra.txt
│       └── ... (35+ más)
├── webapp/                        # Aplicación web
│   └── app.py                     # Streamlit app (3296 líneas)
├── build/                         # Artefactos de compilación
│   └── ejecutable/
├── requirements.txt               # Dependencias Python
├── README.md                      # Documentación principal
├── GUIA_ENTREGA.md               # Guía de despliegue
├── VERIFICACION_FINAL.md         # Checklist de verificación
└── RESUMEN_PROYECTO.md           # Resumen ejecutivo
```

---

## 5. Diagrama de Clases y API

### 5.1 Diagrama de Clases Principal

```mermaid
classDiagram
    class NaturalLanguageParser {
        -config: ParserConfig
        +to_pseudocode(texto, mode) str
        -_parece_pseudocodigo(texto) bool
        -_normalizar_pseudocodigo(texto) str
        -_simular_conversion(texto) str
    }
    
    class AlgorithmValidator {
        -templates: Dict~str, Template~
        +match_template(pseudocode) Optional~str~
        +match_template_detailed(pseudocode) Optional~PatternMatch~
        +get_all_matches(pseudocode, min_confianza) List~PatternMatch~
        +validate_complexity(pseudocode, claimed) Tuple~bool, str~
    }
    
    class ComplexityAnalyzer {
        +analyze(pseudocode) Dict~str, str~
        -_estimar_complejidad_avanzada(pseudocode) ComplexityResult
        -_aplicar_teorema_maestro(a, b, f) str
        -_analizar_ciclos_anidados(codigo) str
        -_detectar_recursion(codigo) RecurrenceInfo
    }
    
    class ExecutionTracer {
        -pasos: List~ExecutionStep~
        -variables: Dict~str, Any~
        -pila_llamadas: List~CallStackFrame~
        +trace(pseudocode, input_values) List~ExecutionStep~
        +generar_pila_llamadas(pseudocode, n) str
        +generar_tabla_html(pasos) str
    }
    
    class GeminiClient {
        -model: GenerativeModel
        +translate_to_pseudocode(text) str
        +validate_analysis(pseudocode, analysis) str
    }
    
    NaturalLanguageParser --> AlgorithmValidator : usa
    AlgorithmValidator --> ComplexityAnalyzer : informa
    ComplexityAnalyzer --> ExecutionTracer : genera
    ComplexityAnalyzer ..> GeminiClient : valida (opcional)
```

### 5.2 Dataclasses

```mermaid
classDiagram
    class ComplexityResult {
        <<dataclass>>
        +O: str
        +Theta: str
        +Omega: str
        +metodo: str
        +explicacion: str
        +pasos: List~str~
    }
    
    class Template {
        <<dataclass>>
        +nombre: str
        +patrones: Iterable~str~
        +complejidad_esperada: str
        +descripcion: str
        +tecnica: str
    }
    
    class PatternMatch {
        <<dataclass>>
        +nombre: str
        +confianza: float
        +complejidad_esperada: str
        +tecnica: str
        +patrones_encontrados: List~str~
    }
    
    class ExecutionStep {
        <<dataclass>>
        +paso: int
        +linea: int
        +operacion: str
        +variables: Dict
        +costo_acumulado: float
        +profundidad: int
        +tipo: str
    }
```

---

## 6. Implementación Técnica

### 6.1 Especificaciones Técnicas

| Aspecto | Especificación |
|---------|----------------|
| **Lenguaje** | Python 3.11+ (compatible 3.10+) |
| **Framework Web** | Streamlit 1.28+ |
| **Visualización** | Plotly (gráficas), Graphviz (DOT), Mermaid |
| **LLM** | Google Gemini 1.5 Flash (opcional) |
| **Testing** | pytest 7.0+ |
| **Líneas de código** | ~5,500 LOC |

### 6.2 Parsing y Tokenización

El parser utiliza expresiones regulares para detectar estructuras:

```python
# Detección de ciclos
LOOP_PATTERNS = [
    r'PARA\s+\w+\s*<-\s*\d+\s*HASTA\s*(\w+)',  # PARA i <- 1 HASTA n
    r'MIENTRAS\s+(.+)\s+HACER',                  # MIENTRAS condicion HACER
]

# Detección de recursión
RECURSION_PATTERNS = [
    r'LLAMAR\s+(\w+)\s*\(',    # LLAMAR funcion(...)
    r'(\w+)\s*\(\s*n\s*-\s*\d+\s*\)',  # f(n-1)
]
```

### 6.3 Teorema Maestro

Implementación del Teorema Maestro para recurrencias de la forma $T(n) = aT(n/b) + f(n)$:

```python
def _aplicar_teorema_maestro(self, a: int, b: int, f_complexity: str) -> str:
    """
    Aplica el Teorema Maestro:
    - Caso 1: f(n) = O(n^{log_b(a)-ε}) → T(n) = Θ(n^{log_b(a)})
    - Caso 2: f(n) = Θ(n^{log_b(a)}) → T(n) = Θ(n^{log_b(a)} log n)
    - Caso 3: f(n) = Ω(n^{log_b(a)+ε}) → T(n) = Θ(f(n))
    """
    log_b_a = math.log(a) / math.log(b)
    # ... implementación completa
```

**Ejemplo**: Para Merge Sort con $T(n) = 2T(n/2) + n$:
- $a = 2$, $b = 2$, $f(n) = n$
- $n^{\log_2 2} = n^1 = n$
- $f(n) = n = \Theta(n^{\log_2 2})$ → **Caso 2**
- **Resultado**: $T(n) = \Theta(n \log n)$

---

## 7. Análisis de Complejidad del Sistema

### 7.1 Complejidad por Componente

Sea $n$ el tamaño del pseudocódigo (caracteres) y $k$ el número de estructuras detectadas:

| Componente | Tiempo | Espacio |
|------------|--------|---------|
| Parsing | $O(n)$ | $O(n)$ |
| Detección de patrones | $O(k \cdot p)$ | $O(1)$ |
| Análisis de complejidad | $O(k)$ | $O(k)$ |
| Generación de árbol | $O(2^d)$ | $O(2^d)$ |
| Generación de traza | $O(m)$ | $O(m)$ |
| Validación LLM | $O(1)$ + latencia | $O(1)$ |

Donde:
- $p$ = número de plantillas (24)
- $d$ = profundidad del árbol
- $m$ = número de instrucciones

### 7.2 Complejidad Total

$$T(n, k) = c_1 \cdot n + c_2 \cdot k \cdot p + c_3 \cdot k + \tau_{LLM}$$

- **Mejor caso**: $\Omega(n)$ — entrada trivial sin estructuras
- **Caso promedio**: $\Theta(n + k)$ — estructuras típicas
- **Peor caso**: $O(n + k \cdot p)$ — todas las plantillas evaluadas

---

## 8. Técnicas de Análisis Implementadas

### 8.1 Teorema Maestro

**Aplicable a**: Recurrencias de divide y conquista

$$T(n) = aT\left(\frac{n}{b}\right) + f(n)$$

**Casos**:
1. Si $f(n) = O(n^{\log_b a - \varepsilon})$ → $T(n) = \Theta(n^{\log_b a})$
2. Si $f(n) = \Theta(n^{\log_b a})$ → $T(n) = \Theta(n^{\log_b a} \log n)$
3. Si $f(n) = \Omega(n^{\log_b a + \varepsilon})$ → $T(n) = \Theta(f(n))$

### 8.2 Método de Sustitución

**Aplicable a**: Verificación de conjeturas

1. Conjeturar forma de la solución
2. Sustituir en la recurrencia
3. Verificar por inducción matemática

### 8.3 Árbol de Recursión

**Aplicable a**: Visualización y cálculo de recurrencias

1. Expandir llamadas recursivas como nodos
2. Calcular trabajo en cada nivel
3. Sumar trabajo total: $\sum_{i=0}^{h} \text{trabajo}_i$

### 8.4 Conteo de Operaciones

**Aplicable a**: Ciclos iterativos

```
PARA i <- 1 HASTA n HACER           → O(n)
    PARA j <- 1 HASTA n HACER       → O(n²)
        PARA k <- 1 HASTA n HACER   → O(n³)
```

### 8.5 Análisis de Grafos

**Aplicable a**: BFS, DFS, Dijkstra, etc.

- Recorrido: $O(V + E)$
- Dijkstra con heap: $O((V + E) \log V)$
- Floyd-Warshall: $O(V^3)$

### 8.6 Programación Dinámica

**Aplicable a**: Mochila, LCS, matrices

- Tabla $n \times m$: $O(nm)$ tiempo y espacio
- Optimización de espacio: $O(\min(n, m))$

---

## 9. Algoritmos Cubiertos

### 9.1 Tabla Completa de Algoritmos (40+)

| # | Algoritmo | Técnica | O(peor) | Θ(promedio) | Ω(mejor) |
|---|-----------|---------|---------|-------------|----------|
| 1 | QuickSort | Divide y Conquista | $O(n^2)$ | $\Theta(n \log n)$ | $\Omega(n \log n)$ |
| 2 | Merge Sort | Divide y Conquista | $O(n \log n)$ | $\Theta(n \log n)$ | $\Omega(n \log n)$ |
| 3 | Búsqueda Binaria | Divide y Conquista | $O(\log n)$ | $\Theta(\log n)$ | $\Omega(1)$ |
| 4 | Bubble Sort | Fuerza Bruta | $O(n^2)$ | $\Theta(n^2)$ | $\Omega(n)$ |
| 5 | Insertion Sort | Incremental | $O(n^2)$ | $\Theta(n^2)$ | $\Omega(n)$ |
| 6 | Selection Sort | Fuerza Bruta | $O(n^2)$ | $\Theta(n^2)$ | $\Omega(n^2)$ |
| 7 | HeapSort | Divide y Conquista | $O(n \log n)$ | $\Theta(n \log n)$ | $\Omega(n \log n)$ |
| 8 | Fibonacci Recursivo | Recursión Múltiple | $O(2^n)$ | $\Theta(\phi^n)$ | $\Omega(2^n)$ |
| 9 | Fibonacci DP | Prog. Dinámica | $O(n)$ | $\Theta(n)$ | $\Omega(n)$ |
| 10 | Factorial | Recursión Lineal | $O(n)$ | $\Theta(n)$ | $\Omega(n)$ |
| 11 | Torres de Hanoi | Recursión Múltiple | $O(2^n)$ | $\Theta(2^n)$ | $\Omega(2^n)$ |
| 12 | N-Reinas | Backtracking | $O(n!)$ | — | — |
| 13 | BFS | Grafos | $O(V+E)$ | $\Theta(V+E)$ | $\Omega(V+E)$ |
| 14 | DFS | Grafos | $O(V+E)$ | $\Theta(V+E)$ | $\Omega(V+E)$ |
| 15 | Dijkstra | Grafos (Greedy) | $O((V+E)\log V)$ | — | — |
| 16 | A* | Grafos (Heurístico) | $O(b^d)$ | — | — |
| 17 | Mochila 0/1 | Prog. Dinámica | $O(nW)$ | $\Theta(nW)$ | $\Omega(nW)$ |
| 18 | LCS | Prog. Dinámica | $O(nm)$ | $\Theta(nm)$ | $\Omega(nm)$ |
| 19 | Matriz Encadenada | Prog. Dinámica | $O(n^3)$ | $\Theta(n^3)$ | $\Omega(n^3)$ |
| 20 | TSP Branch & Bound | Branch & Bound | $O(n!)$ | — | — |

---

## 10. Pruebas Técnicas

### 10.1 Suite de Tests

```python
# tests/test_algorithms.py

class AnalyzerPipelineTests(unittest.TestCase):
    def test_binary_search_pattern(self):
        """Verifica detección de búsqueda binaria."""
        
    def test_merge_sort_recognition(self):
        """Verifica reconocimiento de Merge Sort."""
        
    def test_recursion_detects_quasilinear(self):
        """Verifica O(n log n) para divide y conquista."""
```

### 10.2 Resultados de Validación

| Algoritmo | Esperada | Obtenida | Validada LLM | Estado |
|-----------|----------|----------|--------------|--------|
| Merge Sort | $O(n \log n)$ | $O(n \log n)$ | ✅ | PASS |
| QuickSort | $O(n \log n)$ | $O(n \log n)$ | ✅ | PASS |
| Búsqueda Binaria | $O(\log n)$ | $O(\log n)$ | ✅ | PASS |
| N-Reinas | $O(n!)$ | $O(n!)$ | ✅ | PASS |
| Fibonacci DP | $O(n)$ | $O(n)$ | ✅ | PASS |

### 10.3 Ejecutar Tests

```bash
# Ejecutar todos los tests
pytest tests/ -v

# Ejecutar con cobertura
pytest tests/ --cov=src --cov-report=html
```

---

## 11. Dependencias y Configuración

### 11.1 requirements.txt

```
streamlit>=1.28.0
graphviz>=0.20
google-generativeai>=0.3.0
pillow>=9.0.0
pytest>=7.0.0
plotly>=5.18.0
pandas>=2.0.0
```

### 11.2 Variables de Entorno

```bash
# .env (opcional para LLM)
GEMINI_API_KEY=tu_api_key_aqui
```

### 11.3 Instalación

```bash
# Crear entorno virtual
python -m venv .venv

# Activar (Windows)
.venv\Scripts\activate

# Activar (Linux/Mac)
source .venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

---

## 12. Seguridad y Límites

### 12.1 Consideraciones de Seguridad

- **Entrada sanitizada**: El parser valida entrada antes de procesar
- **Sin ejecución de código**: El sistema analiza, no ejecuta código real
- **LLM en modo validación**: Solo se envía pseudocódigo académico
- **API keys en .env**: No se incluyen en código fuente

### 12.2 Límites del Sistema

| Aspecto | Límite | Razón |
|---------|--------|-------|
| Tamaño de entrada | 10,000 caracteres | Rendimiento |
| Profundidad de árbol | 10 niveles | Visualización |
| Nodos de N-Reinas | 200 máx | Memoria |
| Ciudades TSP | 9 máx | Complejidad factorial |

---

## 13. Mantenimiento y Extensibilidad

### 13.1 Agregar Nuevo Algoritmo

1. Crear archivo en `tests/ejemplos/nuevo_algoritmo.txt`
2. Agregar plantilla en `validator.py`:

```python
"Nuevo Algoritmo": Template(
    nombre="Nuevo Algoritmo",
    patrones=("PATRON1", "PATRON2"),
    complejidad_esperada="O(n²)",
    tecnica="Técnica"
)
```

3. Si requiere visualización, implementar en `diagram.py`

### 13.2 Agregar Nueva Técnica de Análisis

1. Implementar método en `ComplexityAnalyzer`:

```python
def _nueva_tecnica(self, codigo: str) -> str:
    """Implementa nueva técnica de análisis."""
    pass
```

2. Integrar en `_estimar_complejidad_avanzada()`

---

## 14. Referencias

### 14.1 Bibliografía Principal

1. **Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C.** (2009). *Introduction to Algorithms* (3rd ed.). MIT Press.

2. **Sedgewick, R., & Wayne, K.** (2011). *Algorithms* (4th ed.). Addison-Wesley.

3. **Sipser, M.** (2012). *Introduction to the Theory of Computation* (3rd ed.). Cengage Learning.

4. **Kleinberg, J., & Tardos, É.** (2005). *Algorithm Design*. Addison-Wesley.

### 14.2 Documentación de APIs

- [Streamlit Documentation](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/)
- [Graphviz DOT Language](https://graphviz.org/doc/info/lang.html)
- [Google Gemini API](https://ai.google.dev/docs)

---

*Documento generado como parte del proyecto académico "Analizador Inteligente de Complejidad Algorítmica con LLMs" — Universidad de Caldas, 2025*
