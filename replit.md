# Overview

The Traductor de Español(es) is an AI-powered Spanish dialect translation application that rephrases Spanish text into specific regional dialects and tones. The application leverages Google Gemini Flash 2.0 for natural language processing, implementing Model Context Protocol (MCP) principles for structured prompt engineering. Users can translate Spanish text into 11 different regional variants (Mexican, Argentinian, Costa Rican, Chilean, Colombian, Miami, Nicaraguan, Venezuelan, Ecuadorian, Peruvian, and Uruguayan Spanish) with three tone options (Informal, Neutral, Formal). The system includes text-to-speech capabilities, Slack integration for team sharing, and OneDrive integration for translation history storage and analytics.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
The application uses **Streamlit** as the primary web framework, providing a responsive single-page interface. The frontend implements a sidebar configuration system for dialect and tone selection, real-time translation display, and integrated audio playback controls. The UI follows a wide layout configuration with component caching for optimal performance.

## AI Translation Engine
The core translation functionality is built around **Google Gemini Flash 2.0 API** with carefully tuned parameters (temperature: 0.7, topK: 40, topP: 0.95, max tokens: 1024). The system implements **Model Context Protocol (MCP)** principles for prompt engineering, structuring each request with:
- **Persona**: Regional native speaker identity from specific cities
- **Task**: Clear dialect adaptation instructions  
- **Context**: Tone-specific conversational scenarios
- **Format**: Explicit output formatting requirements

## Data Storage and Analytics
Translation history is managed through **Microsoft OneDrive integration** using the Microsoft Graph API. The system implements OAuth 2.0 authentication flow and stores structured JSON records for each translation. It provides CSV export functionality for data analysis and maintains translation statistics and usage analytics.

## Audio Processing
Text-to-speech functionality is implemented using the **browser-based Web Speech API** rather than server-side processing. This approach provides cross-platform compatibility and reduces server load. The system includes dialect-specific voice mappings and tone-based speech rate adjustments.

## Integration Architecture
The application supports **Slack webhook integration** for team collaboration, allowing users to share translation results directly to Slack channels. The messaging system formats translations with metadata including dialect, tone, region, and timestamp information.

## Caching Strategy
The application implements Streamlit's `@st.cache_resource` decorator for client initialization, ensuring efficient resource management and preventing unnecessary API client recreation across user sessions.

# External Dependencies

## AI Services
- **Google Gemini Flash 2.0 API** - Core translation engine requiring GOOGLE_API_KEY environment variable
- **Model Context Protocol (MCP)** - Prompt engineering methodology by Anthropic/AWS

## Cloud Storage
- **Microsoft Graph API** - OneDrive integration for translation history storage
- **Microsoft Azure** - OAuth 2.0 authentication provider requiring MICROSOFT_CLIENT_ID, MICROSOFT_CLIENT_SECRET, MICROSOFT_TENANT_ID, and MICROSOFT_REDIRECT_URI

## Communication Services
- **Slack Webhooks** - Team collaboration integration requiring SP_T_BOT_SLCK_WH webhook URL

## Frontend Framework
- **Streamlit** - Web application framework with components library
- **Web Speech API** - Browser-based text-to-speech functionality

## Data Processing
- **Pandas** - CSV export and data analysis functionality
- **Requests** - HTTP client for API communications

## Authentication
- **OAuth 2.0** - Microsoft authentication flow for OneDrive access