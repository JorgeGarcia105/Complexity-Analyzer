"""
Cliente para la API de Google Gemini.
Copiado exactamente desde app.py para mantener consistencia.
"""

import os
from typing import Dict

# Verificar disponibilidad de la librería
GEMINI_AVAILABLE = False
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    genai = None


class GeminiClient:
    """Cliente para la API de Google Gemini.
    
    Documentación oficial: https://ai.google.dev/gemini-api/docs/quickstart
    """
    def __init__(self, api_key: str = None):
        if not GEMINI_AVAILABLE:
            raise RuntimeError("google-generativeai no está instalado. Ejecuta: pip install google-generativeai")
        
        # Si no se pasa api_key, intentar leer de variable de entorno GEMINI_API_KEY
        # Según docs oficiales: https://ai.google.dev/gemini-api/docs/quickstart
        if api_key:
            genai.configure(api_key=api_key)
        else:
            # El SDK detecta automáticamente GEMINI_API_KEY del entorno
            env_key = os.getenv("GEMINI_API_KEY")
            if env_key:
                genai.configure(api_key=env_key)
            else:
                raise RuntimeError("No se encontró API key. Configura GEMINI_API_KEY en .env o pásala como parámetro.")
        
        # Modelo recomendado según docs oficiales (nov 2025)
        # Opciones: gemini-2.0-flash, gemini-1.5-pro, gemini-1.5-flash
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    def chat(self, message: str, history: list = None) -> str:
        """Envía un mensaje al modelo con historial de conversación opcional.
        
        Args:
            message: Mensaje del usuario
            history: Lista de tuplas (role, text) con el historial
        Returns:
            Respuesta del modelo
        """
        # Construir prompt con historial (máximo últimos 10 mensajes para no exceder tokens)
        prompt = ""
        if history:
            # Truncar a últimos 10 mensajes
            recent = history[-10:] if len(history) > 10 else history
            for role, text in recent:
                prefix = "Usuario" if role == "user" else "Asistente"
                prompt += f"{prefix}: {text}\n"
        prompt += f"Usuario: {message}\nAsistente:"
        
        try:
            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            return f"Error: {str(e)}"
    
    def translate_to_pseudocode(self, text: str) -> str:
        prompt = f"""Convierte a pseudocódigo usando: ALGORITMO, INICIO, FIN, SI...ENTONCES...FIN_SI, PARA...HASTA...HACER...FIN_PARA, MIENTRAS...HACER...FIN_MIENTRAS, LLAMAR, RETORNAR, <-
Texto: {text}
Responde SOLO el pseudocódigo:"""
        try:
            return self.model.generate_content(prompt).text.strip()
        except Exception as e:
            raise RuntimeError(f"Error: {str(e)}")
    
    def validate_analysis(self, pseudocode: str, analysis: Dict) -> str:
        prompt = f"""Valida este análisis de complejidad:
Pseudocódigo: {pseudocode}
Análisis: O={analysis.get('O')}, Θ={analysis.get('Theta')}, Ω={analysis.get('Omega')}
¿Es correcto? Explica brevemente."""
        try:
            return self.model.generate_content(prompt).text.strip()
        except Exception as e:
            return f"Error: {str(e)}"
