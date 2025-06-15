"""
OneDrive Client for Spanish Dialect Translator
Implements Model Context Protocol (MCP) for translation history storage
Uses Microsoft Graph API to save translation logs to OneDrive
"""

import os
import json
import requests
from datetime import datetime
from typing import Dict, Any, List
import pandas as pd
from io import StringIO


class OneDriveClient:
    """
    Client for storing translation history in OneDrive using Microsoft Graph API
    Implements MCP principles for structured data management and authentication
    """
    
    def __init__(self):
        """
        Initialize OneDrive client with Microsoft Graph API credentials
        
        Required environment variables:
            MICROSOFT_CLIENT_ID: Azure App Registration client ID
            MICROSOFT_CLIENT_SECRET: Azure App Registration client secret
            MICROSOFT_TENANT_ID: Azure tenant ID
            MICROSOFT_REDIRECT_URI: OAuth redirect URI
        """
        self.client_id = os.getenv("MICROSOFT_CLIENT_ID", "")
        self.client_secret = os.getenv("MICROSOFT_CLIENT_SECRET", "")
        self.tenant_id = os.getenv("MICROSOFT_TENANT_ID", "")
        self.redirect_uri = os.getenv("MICROSOFT_REDIRECT_URI", "https://login.microsoftonline.com/common/oauth2/nativeclient")
        
        self.access_token = None
        self.refresh_token = None
        
        # OneDrive file configuration
        self.history_filename = "spanish_translations_history.json"
        self.csv_filename = "spanish_translations_export.csv"
        
        self.is_configured = bool(
            self.client_id and 
            self.client_secret and 
            self.tenant_id
        )
        
        print(f"[DEBUG] OneDriveClient initialized: configured={self.is_configured}")
    
    def get_auth_url(self) -> str:
        """
        Generate Microsoft OAuth 2.0 authorization URL
        
        Returns:
            str: Authorization URL for user consent
        """
        scopes = "https://graph.microsoft.com/Files.ReadWrite https://graph.microsoft.com/offline_access"
        auth_url = (
            f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/authorize?"
            f"client_id={self.client_id}&"
            f"response_type=code&"
            f"redirect_uri={self.redirect_uri}&"
            f"response_mode=query&"
            f"scope={scopes}&"
            f"state=12345"
        )
        return auth_url
    
    def exchange_code_for_token(self, auth_code: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access token
        
        Args:
            auth_code (str): Authorization code from OAuth callback
            
        Returns:
            Dict[str, Any]: Token exchange result
        """
        try:
            token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
            
            data = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "code": auth_code,
                "redirect_uri": self.redirect_uri,
                "grant_type": "authorization_code"
            }
            
            response = requests.post(token_url, data=data)
            
            print(f"[DEBUG] Token request URL: {token_url}")
            print(f"[DEBUG] Token request data: {data}")
            print(f"[DEBUG] Response status: {response.status_code}")
            print(f"[DEBUG] Response text: {response.text}")
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get("access_token")
                self.refresh_token = token_data.get("refresh_token")
                
                return {
                    "success": True,
                    "message": "Token obtained successfully",
                    "expires_in": token_data.get("expires_in", 3600)
                }
            else:
                return {
                    "success": False,
                    "message": f"Token exchange failed: {response.status_code}",
                    "error": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Token exchange error: {str(e)}",
                "error": str(e)
            }
    
    def refresh_access_token(self) -> Dict[str, Any]:
        """
        Refresh expired access token using refresh token
        
        Returns:
            Dict[str, Any]: Token refresh result
        """
        if not self.refresh_token:
            return {
                "success": False,
                "message": "No refresh token available"
            }
        
        try:
            token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
            
            data = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "refresh_token": self.refresh_token,
                "grant_type": "refresh_token",
                "scope": "https://graph.microsoft.com/Files.ReadWrite https://graph.microsoft.com/offline_access"
            }
            
            response = requests.post(token_url, data=data)
            
            if response.status_code == 200:
                token_data = response.json()
                self.access_token = token_data.get("access_token")
                
                return {
                    "success": True,
                    "message": "Token refreshed successfully"
                }
            else:
                return {
                    "success": False,
                    "message": f"Token refresh failed: {response.status_code}",
                    "error": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Token refresh error: {str(e)}",
                "error": str(e)
            }
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Get HTTP headers with authorization token
        
        Returns:
            Dict[str, str]: Headers for Microsoft Graph API requests
        """
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def create_translation_record(self, original_text: str, translation: str, 
                                dialect: str, tone: str, country: str, city: str) -> Dict[str, Any]:
        """
        Create structured translation record following MCP data principles
        
        Args:
            original_text (str): Original Spanish text
            translation (str): Translated colloquial text
            dialect (str): Target Spanish dialect
            tone (str): Translation tone
            country (str): Target country
            city (str): Target city
            
        Returns:
            Dict[str, Any]: Structured translation record
        """
        return {
            "id": f"trans_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            "timestamp": datetime.now().isoformat(),
            "original_text": original_text,
            "translation": translation,
            "dialect": dialect,
            "tone": tone,
            "country": country,
            "city": city,
            "character_count": len(original_text),
            "translation_length": len(translation),
            "session_id": datetime.now().strftime('%Y%m%d'),
            "version": "1.0"
        }
    
    def get_existing_history(self) -> Dict[str, Any]:
        """
        Retrieve existing translation history from OneDrive
        
        Returns:
            Dict[str, Any]: Existing history data or empty structure
        """
        if not self.access_token:
            return {
                "success": False,
                "message": "Not authenticated",
                "data": {"translations": []}
            }
        
        try:
            # Get file from OneDrive
            file_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{self.history_filename}:/content"
            
            response = requests.get(file_url, headers=self._get_headers())
            
            if response.status_code == 200:
                history_data = response.json()
                return {
                    "success": True,
                    "message": "History retrieved successfully",
                    "data": history_data
                }
            elif response.status_code == 404:
                # File doesn't exist, return empty structure
                return {
                    "success": True,
                    "message": "No existing history found",
                    "data": {
                        "translations": [],
                        "created": datetime.now().isoformat(),
                        "last_updated": datetime.now().isoformat()
                    }
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to retrieve history: {response.status_code}",
                    "error": response.text,
                    "data": {"translations": []}
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error retrieving history: {str(e)}",
                "error": str(e),
                "data": {"translations": []}
            }
    
    def save_translation_history(self, original_text: str, translation: str, 
                                dialect: str, tone: str, country: str, city: str) -> Dict[str, Any]:
        """
        Save translation to OneDrive history file
        
        Args:
            original_text (str): Original Spanish text
            translation (str): Translated text
            dialect (str): Target dialect
            tone (str): Translation tone
            country (str): Target country
            city (str): Target city
            
        Returns:
            Dict[str, Any]: Save operation result
        """
        if not self.access_token:
            return {
                "success": False,
                "message": "Not authenticated - please authorize OneDrive access first"
            }
        
        try:
            # Get existing history
            history_result = self.get_existing_history()
            history_data = history_result["data"]
            
            # Create new translation record
            new_record = self.create_translation_record(
                original_text, translation, dialect, tone, country, city
            )
            
            # Add to history
            history_data["translations"].append(new_record)
            history_data["last_updated"] = datetime.now().isoformat()
            history_data["total_translations"] = len(history_data["translations"])
            
            # Upload updated history to OneDrive
            file_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{self.history_filename}:/content"
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.put(
                file_url, 
                headers=headers,
                data=json.dumps(history_data, indent=2)
            )
            
            if response.status_code in [200, 201]:
                return {
                    "success": True,
                    "message": "Translation saved to OneDrive successfully",
                    "record_id": new_record["id"],
                    "total_translations": history_data["total_translations"]
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to save to OneDrive: {response.status_code}",
                    "error": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error saving translation: {str(e)}",
                "error": str(e)
            }
    
    def export_to_csv(self) -> Dict[str, Any]:
        """
        Export translation history to CSV format in OneDrive
        
        Returns:
            Dict[str, Any]: Export operation result
        """
        if not self.access_token:
            return {
                "success": False,
                "message": "Not authenticated"
            }
        
        try:
            # Get history data
            history_result = self.get_existing_history()
            
            if not history_result["success"] or not history_result["data"]["translations"]:
                return {
                    "success": False,
                    "message": "No translation data available to export"
                }
            
            # Convert to DataFrame
            df = pd.DataFrame(history_result["data"]["translations"])
            
            # Create CSV content
            csv_buffer = StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_content = csv_buffer.getvalue()
            
            # Upload CSV to OneDrive
            file_url = f"https://graph.microsoft.com/v1.0/me/drive/root:/{self.csv_filename}:/content"
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "text/csv"
            }
            
            response = requests.put(file_url, headers=headers, data=csv_content)
            
            if response.status_code in [200, 201]:
                return {
                    "success": True,
                    "message": f"CSV exported successfully: {self.csv_filename}",
                    "records_exported": len(df)
                }
            else:
                return {
                    "success": False,
                    "message": f"Failed to export CSV: {response.status_code}",
                    "error": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Error exporting CSV: {str(e)}",
                "error": str(e)
            }
    
    def get_translation_stats(self) -> Dict[str, Any]:
        """
        Get statistics from translation history
        
        Returns:
            Dict[str, Any]: Translation statistics
        """
        try:
            history_result = self.get_existing_history()
            
            if not history_result["success"]:
                return history_result
            
            translations = history_result["data"]["translations"]
            
            if not translations:
                return {
                    "success": True,
                    "stats": {
                        "total_translations": 0,
                        "dialects_used": [],
                        "countries_targeted": [],
                        "most_common_tone": None,
                        "average_length": 0
                    }
                }
            
            # Calculate statistics
            df = pd.DataFrame(translations)
            
            stats = {
                "total_translations": len(translations),
                "dialects_used": df["dialect"].value_counts().to_dict(),
                "countries_targeted": df["country"].value_counts().to_dict(),
                "tones_used": df["tone"].value_counts().to_dict(),
                "most_common_tone": df["tone"].mode().iloc[0] if not df["tone"].empty else None,
                "average_original_length": df["character_count"].mean(),
                "average_translation_length": df["translation_length"].mean(),
                "latest_translation": df["timestamp"].max(),
                "first_translation": df["timestamp"].min()
            }
            
            return {
                "success": True,
                "stats": stats
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Error calculating stats: {str(e)}",
                "error": str(e)
            }
    
    def test_connection(self) -> Dict[str, Any]:
        """
        Test connection to Microsoft Graph API
        
        Returns:
            Dict[str, Any]: Connection test result
        """
        if not self.access_token:
            return {
                "success": False,
                "message": "No access token available - authentication required"
            }
        
        try:
            # Test with a simple profile request
            test_url = "https://graph.microsoft.com/v1.0/me"
            response = requests.get(test_url, headers=self._get_headers())
            
            if response.status_code == 200:
                user_data = response.json()
                return {
                    "success": True,
                    "message": "OneDrive connection successful",
                    "user": user_data.get("displayName", "Unknown"),
                    "email": user_data.get("mail", user_data.get("userPrincipalName", "Unknown"))
                }
            else:
                return {
                    "success": False,
                    "message": f"Connection test failed: {response.status_code}",
                    "error": response.text
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Connection test error: {str(e)}",
                "error": str(e)
            }