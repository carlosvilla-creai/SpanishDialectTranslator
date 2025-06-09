import os
import tempfile
from typing import Dict, Any, Optional
import streamlit as st
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

class TTSClient:
    """
    Client for text-to-speech functionality using pyttsx3
    Provides audio output for translated Spanish text with dialect-specific voices
    """
    
    def __init__(self):
        """
        Initialize the TTS client
        Uses pyttsx3 for cross-platform TTS
        """
        self.tts_available = TTS_AVAILABLE
        if self.tts_available:
            try:
                self.engine = pyttsx3.init()
                self._configure_engine()
            except Exception:
                self.tts_available = False
        else:
            self.engine = None
        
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
    
    def text_to_speech(self, text: str, dialect: str, tone: str = "neutral") -> Dict[str, Any]:
        """
        Convert text to speech with dialect-specific voice
        
        Args:
            text (str): Text to convert to speech
            dialect (str): Target Spanish dialect
            tone (str): Tone of voice (informal, neutral, formal)
            
        Returns:
            Dict[str, Any]: Result with audio data or error message
        """
        try:
            # Get voice for dialect
            voice_code = self.get_voice_for_dialect(dialect)
            
            # Adjust speech rate based on tone
            rate_mapping = {
                "Informal": 1.1,  # Slightly faster for casual speech
                "Neutral": 1.0,   # Normal rate
                "Formal": 0.9     # Slightly slower for formal speech
            }
            speech_rate = rate_mapping.get(tone, 1.0)
            
            # Generate audio
            audio_data = self.tts.synthesize(
                text=text,
                voice=voice_code,
                rate=speech_rate,
                pitch=1.0,
                volume=0.8
            )
            
            if audio_data:
                return {
                    "success": True,
                    "audio_data": audio_data,
                    "voice_used": voice_code,
                    "error": None
                }
            else:
                return {
                    "success": False,
                    "audio_data": None,
                    "voice_used": voice_code,
                    "error": "Failed to generate audio"
                }
                
        except Exception as e:
            return {
                "success": False,
                "audio_data": None,
                "voice_used": None,
                "error": f"TTS error: {str(e)}"
            }
    
    def save_audio_temp(self, audio_data: bytes) -> Optional[str]:
        """
        Save audio data to temporary file for Streamlit playback
        
        Args:
            audio_data (bytes): Audio data from TTS
            
        Returns:
            Optional[str]: Path to temporary audio file or None if failed
        """
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_file:
                tmp_file.write(audio_data)
                return tmp_file.name
        except Exception as e:
            st.error(f"Failed to save audio: {str(e)}")
            return None
    
    def test_tts(self) -> Dict[str, Any]:
        """
        Test TTS functionality with a simple phrase
        
        Returns:
            Dict[str, Any]: Test result
        """
        test_text = "Hola, esta es una prueba de audio."
        result = self.text_to_speech(test_text, "Mexican Spanish", "Neutral")
        
        if result["success"]:
            return {
                "success": True,
                "message": "TTS test successful"
            }
        else:
            return {
                "success": False,
                "message": f"TTS test failed: {result['error']}"
            }