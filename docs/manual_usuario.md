# Manual de Usuario

## Portada

- Sistema: Analizador Inteligente de Complejidad Algorítmica con LLMs
- Universidad de Caldas — 2025-1
- Fecha: 27 de noviembre de 2025

## Índice

<!-- Tabla de contenidos generada automáticamente -->

## 1. Requisitos del sistema

- Windows 10/11.
- Python 3.11 (recomendado; compatible 3.10+).
- Conexión a internet (opcional para validación con LLMs).

## 2. Instalación

### 2.1 Crear entorno virtual e instalar dependencias

```bash
cd "c:/Users/garci/OneDrive/Desktop/Uni/8 semestre/Analisis_y_diseño_de_algoritmos/Proyecto/AnalizadorComplejidades"
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

### 2.2 Configurar claves de API (opcional)

Crea un archivo `.env` en la raíz del proyecto con las variables correspondientes al proveedor:

```bash
echo "CLAUDE_API_KEY=tu_key" > .env
echo "GEMINI_API_KEY=tu_key" >> .env
echo "GROK_API_KEY=tu_key" >> .env
```
Si no deseas usar LLMs, puedes ejecutar el analizador en modo local con `--llm none`.

## 3. Ejecución

### 3.1 Modo CLI

Analiza un algoritmo desde un archivo de ejemplo y valida con un LLM:

```bash
python src/main.py --input tests/ejemplos/merge_sort.txt --llm claude
```
Modo local (sin LLM):

```bash
python src/main.py --input tests/ejemplos/busqueda_binaria.txt --llm none
```

### 3.2 Modo Web (Streamlit)

Inicia la aplicación web y abre el navegador:

```bash
streamlit run webapp/app.py
# O alternativamente:
python -m streamlit run webapp/app.py
# Se abrirá automáticamente en http://localhost:8501
```

## 4. Uso y ejemplos

- Cargar `tests/ejemplos/*.txt` para analizar algoritmos clásicos (merge sort, búsqueda binaria, fibonacci DP, N-Reinas, etc.).
- Visualizar la complejidad estimada ($O$, $\Omega$, $\Theta$) y las explicaciones.
- Consultar diagramas Mermaid generados y trazas en `docs/`.

## 5. Solución de problemas

- Dependencias faltantes: ejecutar `pip install -r requirements.txt` nuevamente.
- Claves LLM inválidas: verifica `.env` y la conectividad; usa `--llm none` para análisis local.
- Puerto ocupado en Streamlit: usar `streamlit run webapp/app.py --server.port 8502` para cambiar puerto.
- Entorno virtual no activo: asegúrate de ver `(.venv)` en el prompt; si no, ejecuta `source .venv/Scripts/activate`.

## 6. Exportación de informes (opcional)

Para exportar el informe técnico a DOCX con Pandoc (si instalado):

```bash
"/c/Program Files/Pandoc/pandoc.exe" "docs/informe_tecnico.md" -o "docs/informe_tecnico.docx" --from markdown+tex_math_dollars --toc
```
Si `pandoc` no está en PATH, agrégalo y reinicia Git Bash:

```bash
cmd.exe /c setx PATH "%PATH%;C:\Program Files\Pandoc"
```

## 7. Créditos y soporte

- Proyecto académico para la asignatura Análisis y Diseño de Algoritmos, Universidad de Caldas (2025).
- Para soporte y mejoras, revisar `README.md` y abrir issues en el repositorio.
