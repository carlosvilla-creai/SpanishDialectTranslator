import requests
import json
import os
from typing import Dict, Any

class GeminiClient:
    """
    Client for interacting with Google Gemini Flash 2.0 API
    Implements Model Context Protocol (MCP) principles for prompt construction
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the Gemini client with API key
        
        Args:
            api_key (str): Google Gemini API key
        """
        self.api_key = api_key
        self.base_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-exp:generateContent"
        self.headers = {
            "Content-Type": "application/json"
        }
    
    def _build_mcp_prompt(self, text: str, target_dialect: str, country: str, city: str, tone: str) -> str:
        """
        Build a prompt using Model Context Protocol (MCP) principles
        
        Args:
            text (str): Original Spanish text to translate
            target_dialect (str): Target dialect name
            country (str): Target country
            city (str): Target city
            tone (str): Desired tone (Informal, Neutral, Formal)
        
        Returns:
            str: Structured prompt following MCP principles
        """
        # Persona definition
        persona = f"You are a native Spanish speaker from {city}, {country}. You speak naturally using the colloquial expressions, slang, and linguistic patterns typical of your region."
        
        # Task definition
        task = f"Rephrase the following Spanish message using the natural, colloquial Spanish from {country}, specifically the {target_dialect.lower()} dialect."
        
        # Context definition
        context_map = {
            "Informal": "The speaker is talking to a close friend in a casual, relaxed conversation about everyday topics.",
            "Neutral": "The speaker is having a normal conversation with someone they know moderately well.",
            "Formal": "The speaker is addressing someone in a respectful, professional context."
        }
        context = context_map.get(tone, context_map["Neutral"])
        
        # Format specification
        format_instruction = f"Return ONLY the rephrased message in {tone.lower()} tone. Use authentic regional expressions, slang, and linguistic patterns that a native speaker from {city} would naturally use. Do not include explanations or additional text."
        
        # Original text
        original_text = f"Original message: \"{text}\""
        
        # Combine all parts
        full_prompt = f"{persona}\n\n{task}\n\n{context}\n\n{format_instruction}\n\n{original_text}"
        
        return full_prompt
    
    def translate_text(self, text: str, target_dialect: str, country: str, city: str, tone: str) -> Dict[str, Any]:
        """
        Translate Spanish text to colloquial form using Gemini API
        
        Args:
            text (str): Original Spanish text
            target_dialect (str): Target dialect
            country (str): Target country
            city (str): Target city
            tone (str): Desired tone
        
        Returns:
            Dict[str, Any]: Translation result with success status and content
        """
        try:
            # Build the prompt using MCP principles
            prompt = self._build_mcp_prompt(text, target_dialect, country, city, tone)
            
            # Prepare the request payload
            payload = {
                "contents": [
                    {
                        "parts": [
                            {
                                "text": prompt
                            }
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.7,
                    "topK": 40,
                    "topP": 0.95,
                    "maxOutputTokens": 1024,
                }
            }
            
            # Make the API request
            url = f"{self.base_url}?key={self.api_key}"
            response = requests.post(
                url,
                headers=self.headers,
                json=payload,
                timeout=30
            )
            
            # Check for HTTP errors
            if response.status_code != 200:
                error_message = f"API request failed with status {response.status_code}"
                try:
                    error_detail = response.json()
                    if "error" in error_detail:
                        error_message += f": {error_detail['error'].get('message', 'Unknown error')}"
                except:
                    pass
                
                return {
                    "success": False,
                    "error": error_message,
                    "translation": None
                }
            
            # Parse the response
            response_data = response.json()
            
            # Extract the generated text
            if "candidates" in response_data and len(response_data["candidates"]) > 0:
                candidate = response_data["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    parts = candidate["content"]["parts"]
                    if len(parts) > 0 and "text" in parts[0]:
                        translation = parts[0]["text"].strip()
                        
                        # Clean up the translation (remove quotes if present)
                        if translation.startswith('"') and translation.endswith('"'):
                            translation = translation[1:-1]
                        
                        return {
                            "success": True,
                            "error": None,
                            "translation": translation
                        }
            
            # If we reach here, the response format was unexpected
            return {
                "success": False,
                "error": "Unexpected response format from API",
                "translation": None
            }
            
        except requests.exceptions.Timeout:
            return {
                "success": False,
                "error": "Request timed out. Please try again.",
                "translation": None
            }
        
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": "Connection error. Please check your internet connection.",
                "translation": None
            }
        
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Request error: {str(e)}",
                "translation": None
            }
        
        except json.JSONDecodeError:
            return {
                "success": False,
                "error": "Invalid response format from API",
                "translation": None
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}",
                "translation": None
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test the connection to Gemini API with a simple request
        
        Returns:
            Dict[str, Any]: Connection test result
        """
        try:
            test_result = self.translate_text(
                text="Hola, ¿cómo estás?",
                target_dialect="Mexican Spanish",
                country="Mexico",
                city="Ciudad de México",
                tone="Informal"
            )
            
            if test_result["success"]:
                return {
                    "success": True,
                    "message": "Connection to Gemini API successful"
                }
            else:
                return {
                    "success": False,
                    "message": f"Connection test failed: {test_result['error']}"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Connection test error: {str(e)}"
            }
