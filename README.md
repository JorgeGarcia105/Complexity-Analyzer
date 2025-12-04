# 🔎 Analizador Automático de Complejidad Algorítmica con IA

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-API-green?logo=google&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-10%2F10_Passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Code Style](https://img.shields.io/badge/Code_Style-PEP8-blue)

**Universidad de Caldas** · Ingeniería de Sistemas y Computación  
**Asignatura:** Análisis y Diseño de Algoritmos  
**Versión:** 3.0 · Diciembre 2025

[🚀 Demo Rápida](#-demostración-rápida) · [📦 Instalación](#-instalación-paso-a-paso) · [📖 Documentación](#-cómo-funciona-el-análisis) · [🧪 Tests](#-ejecutar-tests) · [✅ Buenas Prácticas](#-buenas-prácticas-de-programación)

</div>

---

## 📋 Descripción General

**Analizador de Complejidades** es una herramienta educativa que determina automáticamente la complejidad computacional de algoritmos escritos en pseudocódigo. Combina técnicas clásicas de análisis (Teorema Maestro, conteo de operaciones, análisis de recurrencias) con validación opcional mediante **Google Gemini AI** para proporcionar explicaciones detalladas y verificación de resultados.

### ¿Qué problema resuelve?

Calcular la complejidad de un algoritmo manualmente requiere experiencia y es propenso a errores. Esta herramienta:

- ✅ **Automatiza el análisis** de complejidad temporal y espacial
- ✅ **Explica paso a paso** el razonamiento matemático
- ✅ **Visualiza** árboles de recursión y diagramas de flujo
- ✅ **Mide tiempos reales** de ejecución en microsegundos (μs)
- ✅ **Valida** resultados con IA (opcional, usando Google Gemini)
- ✅ **Educa** mostrando las técnicas aplicadas (Teorema Maestro, conteo, etc.)

---

## 🎯 Características Principales

### 📊 Análisis de Complejidad
- Calcula **O (cota superior)**, **Θ (cota ajustada)** y **Ω (cota inferior)**
- Genera relaciones de recurrencia automáticamente: `T(n) = 2T(n/2) + O(n)`
- Aplica 6 técnicas de análisis: Teorema Maestro, Sustitución, Árbol de Recursión, Conteo, DP, Grafos

### 🌳 Árboles de Recursión Interactivos
- **QuickSort**: Visualización con selector de pivote (último, primero, mediana de tres)
- **Merge Sort**: Modo balanceado o desde arreglo personalizado
- **N-Reinas**: Control de nodos máximos (20–200) con podas visuales
- **Mochila 0/1**: Modo automático o desde items personalizados
- **Fibonacci**: Con/sin memoización para ver podas

### 📈 Pipeline de Análisis
El sistema procesa el pseudocódigo en 4 pasos:

1. **Parsing**: Tokeniza y normaliza el pseudocódigo de entrada
2. **Detección de Patrones**: Compara contra **40+ templates** de algoritmos conocidos

3. **Análisis Matemático**: Aplica la técnica más apropiada:
   - **Teorema Maestro** para recurrencias tipo T(n) = aT(n/b) + f(n)
   - **Conteo de operaciones** para ciclos anidados
   - **Análisis de grafos** para algoritmos O(V+E)
   - **Programación Dinámica** para subestructura óptima

4. **Validación con LLM** (opcional): Google Gemini verifica el resultado y genera explicaciones didácticas adicionales.

---

## 📖 Cómo Funciona el Análisis

### El Algoritmo Principal: Pipeline de Análisis

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐    ┌──────────────────┐
│   ENTRADA       │───▶│   PARSER         │───▶│   ANALIZADOR    │───▶│   SALIDA         │
│                 │    │                  │    │                 │    │                  │
│ • Pseudocódigo  │    │ • Tokenización   │    │ • Template      │    │ • O(·), Ω(·), Θ  │
│ • Texto natural │    │ • Normalización  │    │ • Teorema M.    │    │ • Justificación  │
│ • Descripción   │    │ • Extracción     │    │ • Conteo ops    │    │ • Visualización  │
└─────────────────┘    └──────────────────┘    └─────────────────┘    └──────────────────┘
```

### Paso 1: Detección de Estructuras de Control

El parser identifica **3 tipos de estructuras** que determinan la complejidad:

| Estructura | Patrón Detectado | Contribución |
|------------|------------------|--------------|
| **Ciclos simples** | `PARA i ← 0 HASTA n` | × n |
| **Ciclos anidados** | `PARA i... PARA j...` | × n² |
| **Recursión** | `LLAMAR función(n-1)` | Recurrencia |
| **División** | `LLAMAR función(n/2)` | log n |

**Ejemplo de análisis paso a paso:**

```
ENTRADA: "PARA i ← 1 HASTA n HACER
            PARA j ← 1 HASTA n HACER
                suma ← suma + A[i][j]"

DETECCIÓN:
  → Ciclo externo: i de 1 a n → O(n)
  → Ciclo interno: j de 1 a n → O(n)  
  → Operación interna: suma → O(1)

CÁLCULO: O(n) × O(n) × O(1) = O(n²)
```

### Paso 2: Reconocimiento de Templates

El sistema mantiene una **base de conocimiento** con 25+ algoritmos conocidos:

```python
TEMPLATES = {
    "merge_sort": {
        "keywords": ["MERGE", "DIVIDIR", "FUSIONAR", "MITAD"],
        "complexity": "O(n log n)",
        "recurrence": "T(n) = 2T(n/2) + O(n)"
    },
    "binary_search": {
        "keywords": ["BÚSQUEDA", "BINARIA", "MITAD", "MEDIO"],
        "complexity": "O(log n)",
        "recurrence": "T(n) = T(n/2) + O(1)"
    },
    # ... 23 más
}
```

**Proceso de matching:**
1. Tokenizar el pseudocódigo (eliminar stopwords, normalizar)
2. Calcular score de coincidencia con cada template
3. Si score > 0.7 → usar complejidad conocida
4. Si no → analizar estructura matemáticamente

### Paso 3: Teorema Maestro

Para recurrencias de la forma **T(n) = aT(n/b) + f(n)**:

```
                    ┌─ Caso 1: f(n) = O(n^(log_b(a)-ε))  →  T(n) = Θ(n^log_b(a))
                    │
T(n) = aT(n/b) + f(n) ─┼─ Caso 2: f(n) = Θ(n^log_b(a))     →  T(n) = Θ(n^log_b(a) · log n)
                    │
                    └─ Caso 3: f(n) = Ω(n^(log_b(a)+ε))  →  T(n) = Θ(f(n))
```

**Ejemplo con Merge Sort:**
- Recurrencia: T(n) = 2T(n/2) + n
- a=2, b=2, f(n)=n
- log₂(2) = 1, entonces n^log_b(a) = n¹ = n
- f(n) = n = Θ(n^log_b(a)) → **Caso 2**
- **Resultado: T(n) = Θ(n log n)** ✓

### Paso 4: Validación con Google Gemini (Opcional)

```python
prompt = f"""
Eres experto en análisis de algoritmos. Analiza:
{pseudocodigo}

Mi sistema calculó: {complejidad_calculada}
Verifica si es correcto y explica por qué.
"""

respuesta = gemini.generate_content(prompt)
```

El LLM:
- ✅ Confirma o corrige el análisis
- ✅ Proporciona explicación didáctica
- ✅ Sugiere optimizaciones posibles

---

## 🚀 Demostración Rápida

### Interfaz Web Principal

```
┌─────────────────────────────────────────────────────────────────┐
│  🔎 Analizador de Complejidades                                 │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  📝 Pseudocódigo:                    📊 Resultado:              │
│  ┌─────────────────────────┐        ┌────────────────────────┐  │
│  │ ALGORITMO BusquedaBin   │        │ Complejidad: O(log n)  │  │
│  │   MIENTRAS bajo ≤ alto  │  ───▶  │ Tipo: Divide y Vence   │  │
│  │     medio ← (bajo+alto) │        │ Técnica: Teorema M.    │  │
│  │     SI A[medio] = x     │        └────────────────────────┘  │
│  │       RETORNAR medio    │                                    │
│  └─────────────────────────┘        📈 Gráfica de Crecimiento   │
│                                     [Plotly Interactive Chart]  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Visualización de Árboles (N-Reinas)

```
                    🌳 Árbol de Backtracking N=4
                    
                         [Inicio]
                        /   |   \   \
                    [R1,C1] [R1,C2] [R1,C3] [R1,C4]
                      /|\     |        |       |\
                   ❌❌✓✓   ...    ...      ...
                        \
                      [R2,C4] ──▶ [R3,C1] ──▶ [R4,C3] 🎉 SOLUCIÓN
                      
    ✅ Verde = Válido     ❌ Rojo = Podado (conflicto)
```

---

## 📦 Instalación Paso a Paso

### Requisitos Previos

| Requisito | Versión | Notas |
|-----------|---------|-------|
| Python | 3.10+ | Recomendado 3.11 o 3.12 |
| pip | 21.0+ | Viene con Python |
| Git | 2.0+ | Para clonar |
| Navegador | Moderno | Chrome, Firefox, Edge |

### Opción A: Instalación Rápida (Recomendada)

```bash
# 1. Clonar el repositorio
git clone https://github.com/JorgeGarcia105/Complexity-Analyzer.git
cd Complexity-Analyzer/AnalizadorComplejidades

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno
# Windows (CMD):
venv\Scripts\activate
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (Git Bash):
source venv/Scripts/activate
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Ejecutar la aplicación
cd webapp
python -m streamlit run app.py
```

### Opción B: Instalación con Conda

```bash
# 1. Crear entorno
conda create -n analizador python=3.11 -y
conda activate analizador

# 2. Clonar e instalar
git clone https://github.com/JorgeGarcia105/Complexity-Analyzer.git
cd Complexity-Analyzer/AnalizadorComplejidades
pip install -r requirements.txt

# 3. Ejecutar
python -m streamlit run webapp/app.py
```

### Configuración de Google Gemini (Opcional pero Recomendado)

La validación con IA es **opcional**. Sin ella, el análisis funciona perfectamente usando las técnicas matemáticas.

**Para habilitar Gemini:**

1. Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Inicia sesión con tu cuenta de Google
3. Crea una nueva API Key (es **GRATIS**)
4. Configura la key usando **una** de estas opciones:

#### Opción A: Archivo `.env` (Recomendado para desarrollo)

```bash
# Desde la raíz del proyecto
cp .env.example .env
# Edita .env y agrega tu key:
# GEMINI_API_KEY=AIzaSyTU_KEY_AQUI
```

> ⚠️ **Importante:** No subas `.env` a git (ya está en `.gitignore`)

#### Opción B: Ingresar manualmente en la UI

En la aplicación web, pega la key en el campo de configuración de la barra lateral.

```
┌─────────────────────────────────────┐
│ 🔑 Configuración LLM               │
│                                     │
│ Modelo: [✨ Google Gemini]          │
│ API Key: [••••••••••••••]           │
│ ✓ Configurada en .env               │
└─────────────────────────────────────┘
```

---

## 🖥️ Uso de la Aplicación

### Interfaz Web (Principal)

```bash
cd AnalizadorComplejidades
streamlit run webapp/app.py
# Abre automáticamente: http://localhost:8501
```

**Pestañas disponibles (6 tabs optimizadas):**

| Pestaña | Función |
|---------|---------|
| 🎯 **Patrón** | Patrón algorítmico detectado (Divide y Vencerás, DP, etc.) |
| 📍 **Traza** | Ejecución paso a paso con tiempos reales en μs |
| ⏱️ **Benchmark** | Ejecución real de Python con tiempos por n |
| 🌳 **Árboles** | Visualización interactiva de recursión con podas |
| 🔀 **Diagramas** | Diagramas de flujo y árboles en código DOT |
| 🤖 **IA & Chat** | Validación con Gemini + chat interactivo integrado |

**Barra lateral reorganizada (UX mejorada):**
- 📚 **Ejemplos al inicio** - Acceso rápido a 40+ algoritmos por tema
- ⚙️ **Configuración colapsable** - IA, visualización en expanders
- 🎨 **Botón Analizar destacado** - Color primario, visible

El chat incluye:
- 🤖 Asistente especializado en algoritmos (contexto del código analizado)
- 💡 Preguntas sugeridas (explica, optimiza, complejidad, ejemplos)
- 🔄 Historial con truncado automático (controla tokens)
- 🗑️ Botón para limpiar conversación

### Biblioteca de Ejemplos

La barra lateral incluye **40+ algoritmos** organizados por tema de clase:

```
📚 Temas de Clase
├── 📐 Notaciones Asintóticas
│   ├── Búsqueda Lineal - O(n)
│   ├── Búsqueda Binaria - O(log n)
│   └── Factorial - O(n)
├── ⚔️ Divide y Vencerás
│   ├── Merge Sort - O(n log n)
│   ├── QuickSort - O(n log n)
│   └── Potencia Rápida - O(log n)
├── 💾 Programación Dinámica
│   ├── Fibonacci DP - O(n)
│   ├── Mochila 0/1 - O(n×W)
│   └── LCS - O(n×m)
├── 🔙 Backtracking
│   ├── N-Reinas - O(n!)
│   └── Suma Subconjuntos - O(2ⁿ)
└── 🌳 Branch & Bound
    ├── TSP - B&B
    └── Asignación Trabajos
```

---

## 🧪 Ejecutar Tests

Esta sección resume cómo correr y analizar las pruebas con `pytest`, ver cobertura y usar la vista de Testing de VS Code.

### En VS Code (Testing)

- La configuración ya está incluida en `.vscode/settings.json`:
    - `python.testing.pytestEnabled: true`
    - `python.testing.cwd: ${workspaceFolder}/AnalizadorComplejidades`
    - `python.testing.pytestArgs: ["tests"]`

- Abre la vista “Testing” y usa:
    - Run All Tests: ejecuta todo el suite
    - Run/Debug en cada archivo o caso individual
    - Abre el detalle de cada test para ver logs y saltar al código

### En Terminal (recomendado)

Ejecuta los comandos desde `AnalizadorComplejidades/` para que los imports `from src...` funcionen correctamente.

```bash
# 1) Ir a la carpeta del proyecto con tests
cd "AnalizadorComplejidades"

# 2) Ejecutar todos los tests (salida resumida)
python -m pytest -q

# 3) Modo verboso y medir los 10 más lentos
python -m pytest -v --durations=10

# 4) Filtrar por nombre (ej.: quicksort)
python -m pytest -k quicksort -v

# 5) Parar en el primer fallo
python -m pytest -x
```

### Cobertura de Código (pytest-cov)

Si no lo tienes instalado:

```bash
python -m pip install pytest-cov
```

Ejecutar cobertura solo sobre `src/` (evita contar webapp/Streamlit):

```bash
cd "AnalizadorComplejidades"
python -m pytest --cov=src --cov-report=term-missing -q
```

Reportes alternativos:

```bash
# HTML navegable (abre htmlcov/index.html)
python -m pytest --cov=src --cov-report=html -q

# XML (útil para extensiones de VS Code como Coverage Gutters)
python -m pytest --cov=src --cov-report=xml --cov-report=term-missing -q
```

### Resultado esperado (ejemplo)

```text
tests/test_algorithms.py::test_binary_search_pattern PASSED
tests/test_algorithms.py::test_conditional_detection PASSED
tests/test_algorithms.py::test_loop_detects_linear PASSED
tests/test_algorithms.py::test_merge_sort_recognition PASSED
tests/test_algorithms.py::test_recursion_detects_quasilinear PASSED
...
===== 10 passed in 0.15s =====
```

### Solución de Problemas (Testing)

- «No module named 'src'»: ejecuta los tests desde `AnalizadorComplejidades/` o usa la vista Testing de VS Code (ya configurada con ese CWD).
- Coverage falla o incluye la webapp: limita la cobertura a `--cov=src`.
- No aparecen tests en VS Code: paleta (Ctrl+Shift+P) → “Python: Discover Tests”.
- Ver más detalle en fallos: usa `-v` o `-vv`.

---

## ✅ Buenas Practicas de Programacion

Este proyecto implementa las siguientes buenas practicas de desarrollo de software:

### 🏗️ Arquitectura y Diseno

| Practica | Implementacion |
|----------|---------------|
| **Separacion de Responsabilidades (SoC)** | Modulos separados: `parser.py`, `complexity.py`, `validator.py`, `tracer.py` |
| **Principio de Responsabilidad Unica (SRP)** | Cada clase tiene una unica funcion (ej: `ExecutionTracer` solo traza ejecucion) |
| **Modularizacion** | Componentes reutilizables en `webapp/components/` (styles, charts, algorithms) |
| **Bajo Acoplamiento** | Los modulos pueden usarse independientemente |

### 📝 Calidad de Codigo

| Practica | Implementacion |
|----------|---------------|
| **Type Hints (PEP 484)** | Tipado estatico en funciones: `def analyze(self, pseudocode: str) -> Dict[str, Any]` |
| **Docstrings (PEP 257)** | Documentacion en todos los modulos, clases y funciones publicas |
| **Dataclasses (PEP 557)** | Uso de `@dataclass` para estructuras: `ExecutionStep`, `ComplexityResult` |
| **Constantes Nombradas** | Diccionarios de configuracion: `COLORS`, `COMPLEXITY_STYLES` |
| **Nombres Descriptivos** | Variables y funciones con nombres claros en espanol/ingles |

### 🧪 Testing y Calidad

| Practica | Implementacion |
|----------|---------------|
| **Tests Unitarios** | 10 tests automatizados con `pytest` (100% passing) |
| **Cobertura de Codigo** | Configurado con `pytest-cov` sobre `src/` |
| **Manejo de Errores** | Try/except con mensajes descriptivos y tolerancia a fallos |
| **Validacion de Entrada** | Verificacion de pseudocodigo vacio o invalido |

### 🔒 Seguridad y Configuracion

| Practica | Implementacion |
|----------|---------------|
| **Variables de Entorno** | API keys en `.env` (no versionado) con `python-dotenv` |
| **Gitignore Completo** | Excluye `.env`, `__pycache__/`, `.pytest_cache/`, `.coverage` |
| **Dependencias Fijadas** | `requirements.txt` con versiones minimas especificadas |

### 📊 Medicion y Rendimiento

| Practica | Implementacion |
|----------|---------------|
| **Tiempos Reales** | Uso de `time.perf_counter()` para medicion precisa en microsegundos |
| **Lazy Loading** | Imports dinamicos para modulos opcionales (Google Gemini) |
| **Memoizacion** | Cache en arboles de recursion (Fibonacci con/sin memo) |

### 🎯 Principios SOLID Aplicados

- **S - Single Responsibility**: Cada modulo tiene una unica responsabilidad
- **O - Open/Closed**: Extensible mediante templates sin modificar codigo base
- **L - Liskov Substitution**: Interfaces consistentes entre componentes
- **I - Interface Segregation**: Modulos pequenos y enfocados
- **D - Dependency Inversion**: Inyeccion de configuracion via parametros

---

## 📁 Estructura del Proyecto

```text
AnalizadorComplejidades/
├── 📂 src/                      # Código fuente principal (lógica de negocio)
│   ├── __init__.py
│   ├── parser.py               # Parser de pseudocódigo (PEP 484 tipado)
│   ├── complexity.py           # Motor de análisis (~900 líneas, dataclasses)
│   ├── validator.py            # Validación de patrones (40+ templates)
│   └── 📂 utils/
│       ├── diagram.py          # Generación de árboles (Graphviz)
│       ├── tracer.py           # Traza con tiempos reales (time.perf_counter)
│       └── text.py             # Utilidades de texto
│
├── 📂 webapp/                   # Aplicación Streamlit (capa presentación)
│   ├── app.py                  # Interfaz web principal (~2500 líneas, UX optimizada)
│   └── 📂 components/          # Componentes modulares reutilizables
│       ├── styles.py           # Constantes de estilos
│       ├── charts.py           # Gráficos Plotly
│       ├── algorithms.py       # Detección de algoritmos
│       ├── advanced_tracing.py # Seguimiento paso a paso
│       └── gemini_client.py    # Cliente API Gemini
│
├── 📂 tests/                    # Tests unitarios (pytest)
│   ├── test_algorithms.py      # 10 tests del pipeline (100% passing)
│   └── 📂 ejemplos/            # 40+ archivos de ejemplo
│       ├── quicksort.txt
│       ├── merge_sort.txt
│       ├── dijkstra.txt
│       └── ...
│
├── 📂 docs/                     # Documentación técnica
│   ├── informe_tecnico.md
│   ├── manual_usuario.md
│   ├── manual_tecnico.md
│   └── gramática.md
│
├── requirements.txt            # Dependencias (versiones fijadas)
├── README.md                   # Documentación principal
├── .env                        # Variables de entorno (NO versionado)
└── .gitignore                  # Exclusiones de Git
```

---

## 🔧 Solución de Problemas

### Error: "No module named 'streamlit'"

```bash
pip install streamlit>=1.28.0
```

### Error: "Graphviz not found"

El paquete Python está instalado, pero necesitas el binario:

```bash
# Windows (con Chocolatey):
choco install graphviz

# Windows (manual):
# Descargar de https://graphviz.org/download/
# Agregar a PATH: C:\Program Files\Graphviz\bin

# Linux:
sudo apt-get install graphviz

# Mac:
brew install graphviz
```

### Error: "API Key inválida" (Gemini)

1. Verifica que la key empiece con `AIzaSy`
2. Genera una nueva en [AI Studio](https://aistudio.google.com/app/apikey)
3. Asegúrate de no tener espacios extra al copiar

### La webapp no abre automáticamente

```bash
# Abre manualmente en el navegador:
http://localhost:8501
```

### Puerto 8501 ocupado

```bash
python -m streamlit run app.py --server.port 8502
```

---

## 📊 Técnicas de Análisis Implementadas

| Técnica | Cuándo se usa | Ejemplo |
|---------|---------------|---------|
| **Teorema Maestro** | Recurrencias T(n)=aT(n/b)+f(n) | Merge Sort, QuickSort |
| **Conteo de Operaciones** | Ciclos anidados explícitos | Burbuja, Selección |
| **Análisis de Grafos** | Algoritmos con V vértices, E aristas | BFS, DFS, Dijkstra |
| **Programación Dinámica** | Subestructura óptima | Fibonacci, Mochila |
| **Árbol de Recursión** | Recurrencias no estándar | Fibonacci recursivo |
| **Método de Sustitución** | Verificación de hipótesis | Cualquier recurrencia |

---

## 🎓 Contexto Académico

Este proyecto fue desarrollado como **proyecto final** de la asignatura **Análisis y Diseño de Algoritmos** de la Universidad de Caldas, con el objetivo de:

1. **Aplicar** los conceptos teóricos de complejidad algorítmica en una herramienta práctica
2. **Integrar** técnicas de IA (LLMs) para validación y explicación
3. **Visualizar** el comportamiento de algoritmos mediante árboles de recursión
4. **Facilitar** el aprendizaje de análisis de complejidad a futuros estudiantes

### Temas del curso implementados

- ✅ Notaciones asintóticas (O, Ω, Θ)
- ✅ Análisis de algoritmos iterativos
- ✅ Recurrencias y Teorema Maestro
- ✅ Divide y Vencerás
- ✅ Programación Dinámica
- ✅ Algoritmos Voraces
- ✅ Backtracking
- ✅ Branch & Bound

---

## 👥 Créditos

**Desarrollado por:** Jorge García - Camilo Botero.

**Profesor:** Luz 

**Universidad de Caldas** - Ingeniería de Sistemas y Computación  
**2025-2**

---

## 📄 Licencia

Este proyecto es de código abierto bajo la licencia MIT. Puedes usarlo, modificarlo y distribuirlo libremente con atribución.

```text
MIT License - 2025 Universidad de Caldas
```

---

<div align="center">

**¿Encontraste un bug?** [Abre un issue](https://github.com/JorgeGarcia105/Complexity-Analyzer/issues)

**¿Quieres contribuir?** ¡Los PRs son bienvenidos!

⭐ **Si te fue útil, deja una estrella en GitHub** ⭐

</div>
