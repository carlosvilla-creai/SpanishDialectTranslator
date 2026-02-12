# SpanishDialectTranslator 🌎

AI-powered translator that converts Spanish text into colloquial forms from different Latin American countries and regions.

## Features

- 🌍 **Multiple Dialects**: Support for 11+ Spanish variants
  - Mexican, Argentinian, Colombian, Chilean, Costa Rican
  - Venezuelan, Ecuadorian, Peruvian, Uruguayan, Nicaraguan
  - Miami Spanish
- 🎭 **Tone Control**: Informal, Neutral, or Formal translations
- 🤖 **AI-Powered**: Uses Google Gemini Flash 2.0 for authentic translations
- 🔊 **Text-to-Speech**: Built-in voice synthesis with Web Speech API
- 💬 **Slack Integration**: Share translations with your team
- 💾 **OneDrive Storage**: Save translation history to the cloud
- 📊 **Statistics**: Track usage by dialect and tone

## Tech Stack

- **Frontend**: Streamlit
- **AI Model**: Google Gemini Flash 2.0
- **Integrations**:
  - Web Speech API (TTS)
  - Slack Webhooks
  - Microsoft OneDrive API
- **Language**: Python 3.11+
- **Package Manager**: UV

## Setup

1. **Install Dependencies**

   Using UV (recommended):
   ```bash
   uv pip install streamlit requests
   ```

   Using pip:
   ```bash
   pip install streamlit requests
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your Google Gemini API key (required):
     ```
     GOOGLE_API_KEY=your-api-key-here
     ```
   - Get your API key from: https://makersuite.google.com/app/apikey

3. **Optional Integrations**

   **Slack (optional):**
   - Create a webhook at: https://api.slack.com/messaging/webhooks
   - Add to `.env`:
     ```
     SP_T_BOT_SLCK_WH=your-slack-webhook-url
     ```

   **OneDrive (optional):**
   - Register app at: https://portal.azure.com
   - Add to `.env`:
     ```
     MICROSOFT_CLIENT_ID=your-client-id
     MICROSOFT_TENANT_ID=your-tenant-id
     ```

4. **Run the Application**
   ```bash
   streamlit run app.py
   ```

5. **Access the App**
   - Open your browser to `http://localhost:8501`

## Project Structure

```
SpanishDialectTranslator/
├── app.py                          # Main Streamlit application
├── gemini_client.py                # Gemini AI integration
├── tts_client.py                   # Text-to-speech functionality
├── slack_client.py                 # Slack webhook integration
├── onedrive_client.py              # OneDrive API integration
├── TECHNOLOGY_DOCUMENTATION.md     # Technical documentation
├── pyproject.toml                  # Dependencies
└── README.md                       # This file
```

## How It Works

1. **Select Dialect**: Choose target Spanish variant (Mexican, Argentinian, etc.)
2. **Choose Tone**: Select informal, neutral, or formal style
3. **Enter Text**: Type or paste Spanish text to translate
4. **AI Translation**: Gemini analyzes and converts to colloquial form
5. **Listen**: Use text-to-speech to hear the pronunciation
6. **Share/Save**: Send to Slack or save to OneDrive

## Translation Examples

**Original (Standard Spanish):**
> "Hola, ¿cómo estás? Espero que tengas un buen día."

**Mexican Spanish (Informal):**
> "¿Qué onda? ¿Cómo andas? Espero que la estés pasando chido."

**Argentinian Spanish (Informal):**
> "Che, ¿cómo andás? Ojalá que tengas un día re copado."

**Colombian Spanish (Neutral):**
> "Hola, ¿cómo vas? Que tengas un buen día, parcero."

## Supported Dialects

- 🇲🇽 Mexican Spanish (Ciudad de México)
- 🇦🇷 Argentinian Spanish (Buenos Aires)
- 🇨🇷 Costa Rican Spanish (San José)
- 🇨🇱 Chilean Spanish (Santiago)
- 🇨🇴 Colombian Spanish (Bogotá)
- 🇺🇸 Miami Spanish (Miami, FL)
- 🇳🇮 Nicaraguan Spanish (Managua)
- 🇻🇪 Venezuelan Spanish (Caracas)
- 🇪🇨 Ecuadorian Spanish (Quito)
- 🇵🇪 Peruvian Spanish (Lima)
- 🇺🇾 Uruguayan Spanish (Montevideo)

## Environment Variables

**Required:**
- `GOOGLE_API_KEY` - Google Gemini API key

**Optional:**
- `SP_T_BOT_SLCK_WH` - Slack webhook URL
- `MICROSOFT_CLIENT_ID` - Azure App Registration client ID
- `MICROSOFT_TENANT_ID` - Azure tenant ID
- `MICROSOFT_CLIENT_SECRET` - Azure client secret (optional)

## Features in Detail

### Model Context Protocol (MCP)
The translator implements MCP principles for optimal prompt construction:
- Clear persona definition
- Structured task specification
- Contextual tone guidance
- Format instructions

### Text-to-Speech
Built-in Web Speech API integration provides:
- Natural voice synthesis
- Dialect-appropriate pronunciation
- Adjustable speech rate and pitch

### Cloud Storage
OneDrive integration features:
- Automatic translation history
- CSV export functionality
- Usage statistics
- Multi-device sync

## License

MIT

## Credits

Developed with Streamlit and Google Gemini Flash 2.0
