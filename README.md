# 🔎 Analizador Automático de Complejidad Algorítmica con IA

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-API-green?logo=google&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-10%2F10_Passing-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)

**Universidad de Caldas** · Ingeniería de Sistemas y Computación  
**Asignatura:** Análisis y Diseño de Algoritmos  
**Versión:** 2.5 · Noviembre 2025

[🚀 Demo Rápida](#-demostración-rápida) · [📦 Instalación](#-instalación-paso-a-paso) · [📖 Documentación](#-cómo-funciona-el-análisis) · [🧪 Tests](#-ejecutar-tests)

</div>

---

## 📋 Descripción General

**Analizador de Complejidades** es una herramienta educativa que determina automáticamente la complejidad computacional de algoritmos escritos en pseudocódigo. Combina técnicas clásicas de análisis (Teorema Maestro, conteo de operaciones, análisis de recurrencias) con validación opcional mediante **Google Gemini AI** para proporcionar explicaciones detalladas y verificación de resultados.

### ¿Qué problema resuelve?

Calcular la complejidad de un algoritmo manualmente requiere experiencia y es propenso a errores. Esta herramienta:


---

## 🎯 Objetivo del Sistema
### 🌳 Árboles de Recursión
 QuickSort: visualización balanceada por `n` o basada en tu arreglo, con selector de pivote.
 Merge Sort:
         - Modo: `Balanceado (n)` o `Desde arreglo` (muestra valores en hojas).
     - N-Reinas:
         - Control de `Máx. nodos` (20–200) para limitar la visualización.
     - Mochila 0/1:
         - Modo: `Automático (n items)` o `Desde items` (formato `peso:valor, ...`) y capacidad.
4) Opciones por algoritmo:
     - QuickSort:
         - Modo: `Balanceado (n)` o `Desde arreglo` (usa el campo "Arreglo" de la pestaña Traza).
         - Pivote: `Último` (por defecto), `Primero`, `Mediana de tres`.
     - Merge Sort:
         - Modo: `Balanceado (n)` o `Desde arreglo` (muestra valores en hojas).
     - N-Reinas:
         - Control de `Máx. nodos` (20–200) para limitar la visualización.
     - Mochila 0/1:
         - Modo: `Automático (n items)` o `Desde items` (formato `peso:valor, ...`) y capacidad.
1) Selecciona el algoritmo cargando un ejemplo o pegando tu pseudocódigo.
2) Ajusta el tamaño `n` con el slider.
3) Activa/Desactiva podas (memo o conflictos) según aplique.
2. **Detección de Patrones**: Compara contra **25+ templates** de algoritmos conocidos (QuickSort, Fibonacci, BFS, Mochila, etc.) usando coincidencia de tokens y estructura.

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

**Pestañas disponibles:**

| Pestaña | Función |
|---------|---------|
| 📊 **Análisis** | Resultado principal con O, Ω, Θ |
| 🔄 **Traza** | Ejecución paso a paso del algoritmo |
| 🌳 **Árboles** | Visualización de recursión con podas |
| 📐 **Diagramas** | Código DOT para Graphviz |
| 🤖 **IA** | Validación automática con Gemini |
| 💬 **Chat** | Chat interactivo con Gemini sobre el algoritmo |

El chat incluye:
- 🤖 Asistente especializado en algoritmos (contexto del código analizado)
- 💡 Preguntas sugeridas (explica, optimiza, complejidad, ejemplos)
- 🔄 Historial con truncado automático (controla tokens)
- 🗑️ Botón para limpiar conversación

### Biblioteca de Ejemplos

La barra lateral incluye **30+ algoritmos** organizados por tema de clase:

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

## 📁 Estructura del Proyecto

```text
AnalizadorComplejidades/
├── 📂 src/                      # Código fuente principal
│   ├── __init__.py
│   ├── parser.py               # Parser de pseudocódigo
│   ├── complexity.py           # Motor de análisis de complejidad
│   ├── validator.py            # Validación con Gemini
│   └── 📂 utils/
│       ├── diagram.py          # Generación de árboles y diagramas
│       ├── tracer.py           # Traza de ejecución
│       └── text.py             # Utilidades de texto
│
├── 📂 webapp/                   # Aplicación Streamlit
│   └── app.py                  # Interfaz web principal
│
├── 📂 tests/                    # Tests unitarios
│   ├── test_algorithms.py      # Tests del analizador
│   └── 📂 ejemplos/            # 30+ archivos de ejemplo
│       ├── merge_sort.txt
│       ├── n_reinas.txt
│       ├── fibonacci_dp.txt
│       └── ...
│
├── 📂 docs/                     # Documentación
│   ├── informe_tecnico.md
│   ├── gramática.md
│   └── 📂 diagramas/
│
├── requirements.txt            # Dependencias Python
├── README.md                   # Este archivo
└── .gitignore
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

**Desarrollado por:** Jorge García  
**Profesor:** [Nombre del Profesor]  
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
