from typing import Dict, Any
import streamlit as st

class TTSClient:
    """
    Client for text-to-speech functionality using browser-based Web Speech API
    Provides audio output for translated Spanish text with dialect-specific voices
    """
    
    def __init__(self):
        """
        Initialize the TTS client
        Uses browser Web Speech API for reliable cross-platform TTS
        """
        # Voice mapping for different Spanish dialects
        self.dialect_voices = {
            "Mexican Spanish": "es-MX",
            "Argentinian Spanish": "es-AR", 
            "Costa Rican Spanish": "es-CR",
            "Chilean Spanish": "es-CL",
            "Colombian Spanish": "es-CO",
            "Miami Spanish": "es-US",
            "Nicaraguan Spanish": "es-NI",
            "Venezuelan Spanish": "es-VE",
            "Ecuadorian Spanish": "es-EC",
            "Peruvian Spanish": "es-PE",
            "Uruguayan Spanish": "es-UY"
        }
    
    def get_voice_for_dialect(self, dialect: str) -> str:
        """
        Get the appropriate voice code for a given dialect
        
        Args:
            dialect (str): The Spanish dialect name
            
        Returns:
            str: Voice code for TTS engine
        """
        return self.dialect_voices.get(dialect, "es-ES")  # Default to Spain Spanish
    
    def get_speech_rate(self, tone: str) -> float:
        """
        Get speech rate based on tone
        
        Args:
            tone (str): Tone of voice (Informal, Neutral, Formal)
            
        Returns:
            float: Speech rate multiplier
        """
        rate_mapping = {
            "Informal": 1.1,  # Slightly faster for casual speech
            "Neutral": 1.0,   # Normal rate
            "Formal": 0.9     # Slightly slower for formal speech
        }
        return rate_mapping.get(tone, 1.0)
    
    def generate_tts_html(self, text: str, dialect: str, tone: str) -> str:
        """
        Generate HTML with JavaScript for Web Speech API TTS
        
        Args:
            text (str): Text to convert to speech
            dialect (str): Target Spanish dialect
            tone (str): Tone of voice
            
        Returns:
            str: HTML code with embedded TTS functionality
        """
        voice_code = self.get_voice_for_dialect(dialect)
        speech_rate = self.get_speech_rate(tone)
        
        # Clean text for JavaScript
        clean_text = text.replace('"', '\\"').replace("'", "\\'")
        
        html_code = f"""
        <div style="margin: 10px 0;">
            <button onclick="playAudio()" style="
                background-color: #ff6b6b;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 14px;
                display: inline-flex;
                align-items: center;
                gap: 5px;
            ">
                🔊 Escuchar traducción
            </button>
            <span id="tts-status" style="margin-left: 10px; font-size: 12px; color: #666;"></span>
        </div>
        
        <script>
        function playAudio() {{
            const statusElement = document.getElementById('tts-status');
            
            if ('speechSynthesis' in window) {{
                // Stop any ongoing speech
                window.speechSynthesis.cancel();
                
                const utterance = new SpeechSynthesisUtterance("{clean_text}");
                utterance.lang = "{voice_code}";
                utterance.rate = {speech_rate};
                utterance.pitch = 1.0;
                utterance.volume = 0.8;
                
                utterance.onstart = function() {{
                    statusElement.textContent = "Reproduciendo...";
                    statusElement.style.color = "#4CAF50";
                }};
                
                utterance.onend = function() {{
                    statusElement.textContent = "Terminado";
                    statusElement.style.color = "#666";
                    setTimeout(() => {{
                        statusElement.textContent = "";
                    }}, 2000);
                }};
                
                utterance.onerror = function(event) {{
                    statusElement.textContent = "Error de audio";
                    statusElement.style.color = "#f44336";
                }};
                
                window.speechSynthesis.speak(utterance);
            }} else {{
                statusElement.textContent = "TTS no disponible en este navegador";
                statusElement.style.color = "#f44336";
            }}
        }}
        </script>
        """
        return html_code
    
    def is_available(self) -> bool:
        """
        Check if TTS is available (always true for Web Speech API)
        
        Returns:
            bool: Always True for browser-based TTS
        """
        return True