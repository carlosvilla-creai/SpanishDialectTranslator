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
            <button onclick="showAvailableVoices()" style="
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 12px;
                border-radius: 5px;
                cursor: pointer;
                font-size: 12px;
                margin-left: 8px;
            ">
                🎤 Ver voces
            </button>
            <span id="tts-status" style="margin-left: 10px; font-size: 12px; color: #666;"></span>
        </div>
        <div id="voice-info" style="
            font-size: 12px; 
            color: #333; 
            margin-top: 10px; 
            padding: 8px; 
            background-color: #f8f9fa; 
            border-radius: 4px; 
            border: 1px solid #e9ecef;
            min-height: 20px;
            line-height: 1.4;
        "></div>
        
        <script>
        let availableVoices = [];
        
        function loadVoices() {{
            availableVoices = window.speechSynthesis.getVoices();
        }}
        
        // Load voices when they become available
        if (speechSynthesis.onvoiceschanged !== undefined) {{
            speechSynthesis.onvoiceschanged = loadVoices;
        }}
        loadVoices();
        
        function findBestVoice(targetLang) {{
            // First try to find exact match
            let exactMatch = availableVoices.find(voice => voice.lang === targetLang);
            if (exactMatch) return exactMatch;
            
            // Then try to find language match (e.g., es-MX -> es)
            let langCode = targetLang.split('-')[0];
            let langMatch = availableVoices.find(voice => voice.lang.startsWith(langCode));
            if (langMatch) return langMatch;
            
            // Finally, try to find any Spanish voice
            let spanishVoice = availableVoices.find(voice => voice.lang.startsWith('es'));
            return spanishVoice || availableVoices[0];
        }}
        
        function playAudio() {{
            const statusElement = document.getElementById('tts-status');
            const voiceInfoElement = document.getElementById('voice-info');
            
            if ('speechSynthesis' in window) {{
                // Stop any ongoing speech
                window.speechSynthesis.cancel();
                
                // Find best available voice
                const bestVoice = findBestVoice("{voice_code}");
                
                const utterance = new SpeechSynthesisUtterance("{clean_text}");
                if (bestVoice) {{
                    utterance.voice = bestVoice;
                    voiceInfoElement.textContent = `Usando: ${{bestVoice.name}} (${{bestVoice.lang}})`;
                }} else {{
                    utterance.lang = "{voice_code}";
                    voiceInfoElement.textContent = `Usando código de idioma: {voice_code}`;
                }}
                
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
        
        function showAvailableVoices() {{
            const voiceInfoElement = document.getElementById('voice-info');
            loadVoices(); // Refresh voices
            
            const spanishVoices = availableVoices.filter(voice => voice.lang.startsWith('es'));
            
            if (spanishVoices.length > 0) {{
                let voiceList = spanishVoices.map(voice => 
                    `• ${{voice.name}} (${{voice.lang}})`
                ).join('<br>');
                voiceInfoElement.innerHTML = `
                    <strong>📢 Voces españolas disponibles en tu navegador:</strong><br><br>
                    ${{voiceList}}
                    <br><br>
                    <em>Total: ${{spanishVoices.length}} voces encontradas</em>
                `;
            }} else {{
                voiceInfoElement.innerHTML = `
                    <strong>⚠️ No se encontraron voces específicas en español</strong><br>
                    Se usará la voz predeterminada del navegador.
                `;
            }}
            
            // Show all voices for debugging if needed
            if (availableVoices.length > spanishVoices.length) {{
                voiceInfoElement.innerHTML += `<br><br><small><strong>Otras voces disponibles:</strong> ${{availableVoices.length - spanishVoices.length}} voces adicionales</small>`;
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