import requests
import json
import os
from typing import Dict, Any
from datetime import datetime

class SlackClient:
    """
    Client for sending translation results to Slack channel via webhook
    Implements workflow automation for sharing translations with team
    """
    
    def __init__(self):
        """
        Initialize Slack client with webhook URL from environment
        """
        self.webhook_url = os.getenv("SP_T_BOT_SLCK_WH", "")
        self.is_configured = bool(self.webhook_url)
    
    def format_translation_message(self, original_text: str, translation: str, 
                                 dialect: str, tone: str, country: str, city: str) -> Dict[str, Any]:
        """
        Format translation data into Slack message with simple text formatting
        
        Args:
            original_text (str): Original Spanish text
            translation (str): Translated text
            dialect (str): Target dialect
            tone (str): Translation tone
            country (str): Target country
            city (str): Target city
            
        Returns:
            Dict[str, Any]: Formatted Slack message payload
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create simple text message for better compatibility
        message_text = f"""🌎 **Nueva Traducción a {dialect}**

📝 **Texto original:** {original_text}

🗣️ **Traducción:** _{translation}_

📍 **Detalles:**
• Dialecto: {dialect}
• Tono: {tone}
• Región: {city}, {country}
• Fecha: {timestamp}

---
Enviado desde Traductor de Español(es)"""
        
        message = {
            "text": message_text
        }
        
        return message
    
    def send_translation(self, original_text: str, translation: str, 
                        dialect: str, tone: str, country: str, city: str) -> Dict[str, Any]:
        """
        Send translation result to Slack channel
        
        Args:
            original_text (str): Original Spanish text
            translation (str): Translated text
            dialect (str): Target dialect
            tone (str): Translation tone
            country (str): Target country
            city (str): Target city
            
        Returns:
            Dict[str, Any]: Result with success status and message
        """
        if not self.is_configured:
            return {
                "success": False,
                "error": "Slack webhook no configurado",
                "message": "No se encontró la URL del webhook de Slack"
            }
        
        try:
            # Format message
            message_payload = self.format_translation_message(
                original_text, translation, dialect, tone, country, city
            )
            
            # Debug: Log the payload
            print(f"Sending to Slack: {self.webhook_url[:50]}...")
            print(f"Payload: {json.dumps(message_payload, indent=2)}")
            
            # Send to Slack
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                json=message_payload,
                timeout=10
            )
            
            print(f"Response status: {response.status_code}")
            print(f"Response text: {response.text}")
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "error": None,
                    "message": "Traducción enviada a Slack exitosamente"
                }
            else:
                return {
                    "success": False,
                    "error": f"Error HTTP {response.status_code}",
                    "message": f"Falló el envío a Slack: {response.text}"
                }
                
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Timeout",
                "message": "Tiempo de espera agotado al conectar con Slack"
            }
        
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Connection Error",
                "message": "Error de conexión con Slack"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "message": f"Error inesperado: {str(e)}"
            }
    
    def test_webhook(self) -> Dict[str, Any]:
        """
        Test Slack webhook connection
        
        Returns:
            Dict[str, Any]: Test result
        """
        if not self.is_configured:
            return {
                "success": False,
                "message": "Webhook no configurado"
            }
        
        try:
            test_message = {
                "text": "🧪 Prueba de conexión desde Traductor de Español(es)",
                "blocks": [
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "✅ *Conexión exitosa*\nEl webhook de Slack está funcionando correctamente."
                        }
                    }
                ]
            }
            
            response = requests.post(
                self.webhook_url,
                headers={"Content-Type": "application/json"},
                json=test_message,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "success": True,
                    "message": "Conexión con Slack exitosa"
                }
            else:
                return {
                    "success": False,
                    "message": f"Error en la prueba: {response.status_code}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error en la prueba: {str(e)}"
            }