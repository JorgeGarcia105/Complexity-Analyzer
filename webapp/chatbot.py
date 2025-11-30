"""
Chatbot con Google Gemini - Analizador de Complejidades
Universidad de Caldas - Análisis y Diseño de Algoritmos

Ejecutar con: streamlit run webapp/chatbot.py
"""

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
from dotenv import load_dotenv

# Cargar .env
load_dotenv()

# Verificar disponibilidad de Gemini
GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    pass

# Configuración de página
st.set_page_config(
    page_title="💬 Chat con Gemini",
    page_icon="🤖",
    layout="wide"
)

# Estilos CSS
st.markdown("""
<style>
    .stApp { background-color: #0E1117; }
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
    }
    .user-message {
        background-color: #1E3A5F;
        border-left: 4px solid #00D4AA;
    }
    .assistant-message {
        background-color: #1E1E2E;
        border-left: 4px solid #7C3AED;
    }
    .chat-container {
        max-height: 500px;
        overflow-y: auto;
        padding: 1rem;
        border: 1px solid #334155;
        border-radius: 8px;
        background: #0E1117;
    }
</style>
""", unsafe_allow_html=True)

# Título
st.title("💬 Chat con Google Gemini")
st.caption("Asistente de IA para análisis de algoritmos y complejidad computacional")

# Sidebar - Configuración
with st.sidebar:
    st.header("⚙️ Configuración")
    
    if not GEMINI_AVAILABLE:
        st.error("❌ `google-generativeai` no está instalado.\n\nEjecuta: `pip install google-generativeai`")
        st.stop()
    
    # API Key - Solo desde .env (no mostrar input por seguridad)
    api_key = os.getenv("GEMINI_API_KEY", "")
    
    if api_key:
        st.success("✅ API Key configurada desde `.env`")
    else:
        st.error("❌ Configura `GEMINI_API_KEY` en tu archivo `.env`")
        st.markdown("[🔗 Obtener API Key gratis](https://aistudio.google.com/app/apikey)")
        st.code("# En .env:\nGEMINI_API_KEY=tu_api_key_aqui", language="bash")
        st.stop()
    
    st.markdown("---")
    
    # Configuración del chat
    st.subheader("🎛️ Opciones")
    max_history = st.slider("Historial máximo (mensajes)", 4, 20, 10, 
                            help="Limita el contexto enviado al modelo para evitar exceder tokens")
    
    system_prompt = st.text_area(
        "📝 Prompt de sistema",
        value="Eres un asistente experto en análisis de algoritmos y complejidad computacional. "
              "Ayudas a estudiantes a entender Big-O, Teorema Maestro, recursión, y técnicas de diseño algorítmico. "
              "Responde de forma clara, concisa y didáctica.",
        height=120,
        help="Define el comportamiento del asistente"
    )
    
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()
    
    st.markdown("---")
    st.caption("💡 Tip: Pregunta sobre complejidad de algoritmos, análisis de recurrencias, o pide ejemplos de código.")

# Inicializar historial
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Función para enviar mensaje
def send_message(user_text: str):
    """Envía mensaje y obtiene respuesta de Gemini."""
    # Agregar mensaje del usuario
    st.session_state.chat_history.append(("user", user_text))
    
    try:
        # Configurar Gemini según docs oficiales: https://ai.google.dev/gemini-api/docs/quickstart
        genai.configure(api_key=api_key)
        # Modelo recomendado (nov 2025): gemini-2.0-flash
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        # Construir prompt con sistema + historial truncado
        prompt = f"Sistema: {system_prompt}\n\n"
        
        # Truncar historial a los últimos N mensajes
        history = st.session_state.chat_history
        recent = history[-max_history:] if len(history) > max_history else history
        
        for role, text in recent:
            prefix = "Usuario" if role == "user" else "Asistente"
            prompt += f"{prefix}: {text}\n"
        
        prompt += "Asistente:"
        
        # Llamar a Gemini
        response = model.generate_content(prompt)
        answer = response.text.strip()
        
    except Exception as e:
        answer = f"❌ Error: {str(e)}"
    
    # Agregar respuesta
    st.session_state.chat_history.append(("assistant", answer))

# Mostrar historial de chat
st.markdown("### 💭 Conversación")

chat_container = st.container()
with chat_container:
    if not st.session_state.chat_history:
        st.info("👋 ¡Hola! Soy tu asistente de algoritmos. Pregúntame sobre complejidad, Big-O, recursión, o cualquier tema de análisis algorítmico.")
    else:
        for role, text in st.session_state.chat_history:
            if role == "user":
                st.markdown(f"""
                <div class="chat-message user-message">
                    <strong>🧑 Tú:</strong><br>{text}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="chat-message assistant-message">
                    <strong>🤖 Gemini:</strong><br>{text}
                </div>
                """, unsafe_allow_html=True)

# Input de usuario
st.markdown("---")
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_area(
        "Tu mensaje",
        placeholder="Escribe tu pregunta sobre algoritmos...",
        height=80,
        label_visibility="collapsed",
        key="user_input"
    )

with col2:
    st.write("")  # Espaciado
    send_button = st.button("📤 Enviar", use_container_width=True, type="primary")

# Enviar mensaje
if send_button and user_input.strip():
    send_message(user_input.strip())
    st.rerun()

# Sugerencias rápidas
st.markdown("#### 💡 Preguntas sugeridas")
col1, col2, col3 = st.columns(3)

suggestions = [
    "¿Cuál es la complejidad de QuickSort?",
    "Explícame el Teorema Maestro",
    "¿Cómo analizo un algoritmo recursivo?",
    "Diferencia entre O, Θ y Ω",
    "¿Qué es programación dinámica?",
    "Ejemplo de algoritmo O(n log n)"
]

for i, suggestion in enumerate(suggestions):
    col = [col1, col2, col3][i % 3]
    with col:
        if st.button(suggestion, key=f"sug_{i}", use_container_width=True):
            send_message(suggestion)
            st.rerun()

# Footer
st.markdown("---")
st.caption("🎓 Universidad de Caldas | Análisis y Diseño de Algoritmos | 2025")
