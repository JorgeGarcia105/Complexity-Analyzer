import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import requests
from src.parser import NaturalLanguageParser
from src.complexity import ComplexityAnalyzer
from src.validator import AlgorithmValidator
from src.utils.diagram import pseudocode_to_flowchart_dot, pseudocode_to_recursion_tree_dot
from src.utils.tracer import ExecutionTracer

st.set_page_config(page_title="Analizador de Complejidades", layout="wide")
st.markdown("""
<style>
    .main {background-color: #f4f6fa;}
    .stTextArea, .stCode, .stJson, .stTextInput, .stSelectbox {font-size: 16px;}
    .stButton>button {background-color: #2b7cff; color: white; font-weight: bold; border-radius: 6px;}
    .stSidebar {background-color: #eaf0fb;}
</style>
""", unsafe_allow_html=True)

st.title("🔎 Analizador de Complejidades Algorítmicas")
st.markdown("""
Este sistema analiza algoritmos escritos en pseudocódigo o lenguaje natural, estimando su complejidad computacional y mostrando diagramas de ejecución. Puedes usar un modelo LLM (GPT, Gemini, etc.) para asistencia avanzada.
""")

col1, col2 = st.columns([2,1])
with col1:
    st.header("Entrada de algoritmo")
    ejemplos = {
        "Búsqueda Lineal": "tests/ejemplos/busqueda_lineal.txt",
        "Búsqueda Binaria": "tests/ejemplos/busqueda_binaria.txt",
        "Merge Sort": "tests/ejemplos/merge_sort.txt",
        "Factorial Recursivo": "tests/ejemplos/factorial.txt",
        "QuickSort": "tests/ejemplos/quicksort.txt",
        "Fibonacci Recursivo": "tests/ejemplos/fibonacci_recursivo.txt",
        "Fibonacci DP": "tests/ejemplos/fibonacci_dp.txt",
        "Torres de Hanoi": "tests/ejemplos/torres_hanoi.txt",
        "BFS (Búsqueda en Anchura)": "tests/ejemplos/bfs.txt",
        "DFS (Búsqueda en Profundidad)": "tests/ejemplos/dfs.txt",
        "Mochila 0/1 (DP)": "tests/ejemplos/mochila_01.txt"
    }
    
    ejemplo = st.selectbox("Ejemplo rápido (10 algoritmos disponibles):", list(ejemplos.keys()))
    
    # Load example from file
    try:
        archivo_ejemplo = os.path.join(os.path.dirname(__file__), '..', ejemplos[ejemplo])
        with open(archivo_ejemplo, 'r', encoding='utf-8') as f:
            contenido_ejemplo = f.read()
    except:
        contenido_ejemplo = "ALGORITMO ejemplo\nINICIO\n// Escribe tu pseudocódigo aquí\nFIN"
    
    entrada = st.text_area("Pega tu pseudocódigo o descripción en lenguaje natural:", value=contenido_ejemplo, height=200)

with col2:
    st.header("Configuración LLM")
    llm_api_key = st.text_input("API Key del LLM (opcional)", type="password")
    llm_model = st.selectbox("Modelo LLM", ["OpenAI GPT-3.5", "Gemini", "Anthropic", "Simulado"])
    st.markdown("""
    <small>Obtén una API Key gratuita en <a href='https://platform.openai.com/signup' target='_blank'>OpenAI</a>.</small>
    """, unsafe_allow_html=True)
    analizar = st.button("Analizar algoritmo")

if analizar:
    with st.spinner("Analizando..."):
        # Paso 1: Traducción con LLM (si hay API Key)
        if llm_api_key and llm_model != "Simulado":
            headers = {"Authorization": f"Bearer {llm_api_key}"}
            data = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": f"Convierte esto a pseudocódigo estructurado:\n{entrada}"}],
                "temperature": 0.2
            }
            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data
            )
            if response.status_code == 200:
                pseudo = response.json()["choices"][0]["message"]["content"]
                st.success("Traducción LLM exitosa.")
            else:
                st.error("Error en la API LLM. Usando parser local.")
                parser = NaturalLanguageParser()
                pseudo = parser.to_pseudocode(entrada)
        else:
            parser = NaturalLanguageParser()
            pseudo = parser.to_pseudocode(entrada)
        st.subheader("Pseudocódigo generado")
        st.code(pseudo, language="text")

        # Paso 2: Análisis de complejidad
        analyzer = ComplexityAnalyzer()
        complexity = analyzer.analyze(pseudo)
        
        st.subheader("⚡ Complejidad Computacional")
        
        # Display complexity bounds
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("O (Cota superior)", complexity["O"])
        with col2:
            st.metric("Θ (Cota ajustada)", complexity["Theta"])
        with col3:
            st.metric("Ω (Cota inferior)", complexity["Omega"])
        
        st.info(f"**Interpretación**: {complexity['Cota_Fuerte']}")
        
        # Display detailed reasoning
        if complexity.get("Razonamiento"):
            st.subheader("📊 Razonamiento Paso a Paso")
            for paso in complexity["Razonamiento"]:
                st.write(paso)
        
        # Display recurrence relation
        if complexity.get("Relacion_Recurrencia"):
            st.subheader("🔢 Relación de Recurrencia")
            st.latex(complexity["Relacion_Recurrencia"])
            st.caption(f"**Técnica aplicada**: {complexity.get('Tecnica_Aplicada', 'N/A')}")
        
        # Display cost table
        if complexity.get("Tabla_Costos"):
            st.subheader("💰 Tabla de Costos por Instrucción")
            import pandas as pd
            df = pd.DataFrame(complexity["Tabla_Costos"])
            st.dataframe(df, use_container_width=True, hide_index=True)

        # Paso 3: Clasificación de patrón
        validator = AlgorithmValidator()
        template = validator.match_template(pseudo)
        st.subheader("🎯 Patrón Algorítmico Detectado")
        st.write(template if template else "Ningún patrón conocido detectado")
        
        # Paso 3.5: Traza de Ejecución
        st.subheader("🔍 Traza de Ejecución Paso a Paso")
        
        # Solicitar valores de entrada (opcional)
        n_value = 5
        array_value = "1,2,3,4,5"
        
        with st.expander("⚙️ Configurar valores de entrada (opcional)", expanded=False):
            st.write("Define valores para simular la ejecución:")
            col_a, col_b = st.columns(2)
            with col_a:
                n_value = st.number_input("Valor de n:", min_value=1, max_value=100, value=5)
            with col_b:
                array_value = st.text_input("Arreglo (separado por comas):", value="1,2,3,4,5")
        
        # Preparar valores de entrada
        input_values = {"n": n_value}
        if array_value:
            try:
                input_values["arreglo"] = [int(x.strip()) for x in array_value.split(",")]
            except:
                pass
        
        # Generar traza
        tracer = ExecutionTracer()
        pasos = tracer.trace(pseudo, input_values)
        
        if pasos:
            # Convertir a DataFrame para mejor visualización
            import pandas as pd
            datos_tabla = []
            for paso in pasos:
                vars_str = ", ".join([f"{k}={v}" for k, v in paso.variables.items()]) if paso.variables else "—"
                datos_tabla.append({
                    "Paso": paso.paso,
                    "Línea": paso.linea,
                    "Operación": paso.operacion[:60],
                    "Variables": vars_str[:80],
                    "Costo (μs)": f"{paso.costo_acumulado:.2f}",
                    "Explicación": paso.explicacion
                })
            
            df_traza = pd.DataFrame(datos_tabla)
            st.dataframe(df_traza, use_container_width=True, hide_index=True)
            
            # Resumen de la traza
            st.caption(f"**Total de pasos**: {len(pasos)} | **Costo total estimado**: {pasos[-1].costo_acumulado:.2f} μs")
        else:
            st.warning("No se pudo generar traza de ejecución para este pseudocódigo.")
        
        # Pila de llamadas (para recursión)
        if "LLAMAR" in pseudo.upper():
            st.subheader("📚 Pila de Llamadas (Recursión)")
            pila = tracer.generar_pila_llamadas(pseudo)
            st.code(pila, language="text")

        # Paso 4: Diagramas
        st.subheader("Diagramas de seguimiento")
        dot_code = pseudocode_to_flowchart_dot(pseudo)
        st.text_area("Código DOT (diagrama de flujo)", dot_code, height=120)
        if "LLAMAR" in pseudo.upper() or "RETORNAR" in pseudo.upper():
            dot_tree = pseudocode_to_recursion_tree_dot(pseudo)
            st.text_area("Código DOT (árbol de recursión)", dot_tree, height=120)
        st.markdown("Puedes copiar el código DOT y visualizarlo en [Graphviz Online](https://dreampuf.github.io/GraphvizOnline/)")

        # Paso 5: Documentación y coste
        st.subheader("Explicación y coste por instrucción")
        st.write("(Simulado) Cada instrucción se analiza y se estima el coste en microsegundos y tokens. Puedes personalizar esta sección.")

        # Paso 6: Validación con LLM (si hay API Key)
        if llm_api_key and llm_model != "Simulado":
            data2 = {
                "model": "gpt-3.5-turbo",
                "messages": [{"role": "user", "content": f"¿Cuál es la complejidad computacional de este pseudocódigo?\n{pseudo}"}],
                "temperature": 0.2
            }
            response2 = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers=headers,
                json=data2
            )
            if response2.status_code == 200:
                llm_analysis = response2.json()["choices"][0]["message"]["content"]
                st.subheader("Validación LLM")
                st.write(llm_analysis)
            else:
                st.error("Error en la validación LLM.")

st.markdown("---")
st.markdown("**Ayuda rápida:**\n- Selecciona un ejemplo o pega tu propio pseudocódigo.\n- Opcional: ingresa tu API Key de OpenAI para traducción y validación con LLM.\n- Haz clic en 'Analizar algoritmo'.\n- Copia el código DOT para visualizar diagramas en Graphviz Online.\n- Consulta la documentación y resultados en cada sección.")
