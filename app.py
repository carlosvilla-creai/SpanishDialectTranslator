import streamlit as st
import streamlit.components.v1 as components
import os
from gemini_client import GeminiClient
from tts_client import TTSClient
from slack_client import SlackClient

# Page configuration
st.set_page_config(
    page_title="Traductor de Español(es)",
    page_icon="🌎",
    layout="wide"
)

# Initialize Gemini client
@st.cache_resource
def get_gemini_client():
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key:
        st.error("⚠️ API key not found. Please set the GOOGLE_API_KEY environment variable.")
        st.stop()
    return GeminiClient(api_key)

# Initialize TTS client
@st.cache_resource
def get_tts_client():
    return TTSClient()

# Initialize Slack client
@st.cache_resource
def get_slack_client():
    return SlackClient()

def main():
    # Header
    st.title("🌎 Traductor de Español(es)")
    st.markdown("Traduce texto español a formas coloquiales de diferentes países latinoamericanos")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuración")
        
        # Target dialect selection
        dialect_options = {
            "Mexican Spanish": {
                "country": "Mexico",
                "city": "Ciudad de México",
                "description": "Español mexicano"
            },
            "Argentinian Spanish": {
                "country": "Argentina",
                "city": "Buenos Aires",
                "description": "Español argentino"
            },
            "Costa Rican Spanish": {
                "country": "Costa Rica",
                "city": "San José",
                "description": "Español costarricense"
            },
            "Chilean Spanish": {
                "country": "Chile",
                "city": "Santiago",
                "description": "Español chileno"
            },
            "Colombian Spanish": {
                "country": "Colombia",
                "city": "Bogotá",
                "description": "Español colombiano"
            },
            "Miami Spanish": {
                "country": "United States",
                "city": "Miami",
                "description": "Español de Miami"
            },
            "Nicaraguan Spanish": {
                "country": "Nicaragua",
                "city": "Managua",
                "description": "Español nicaragüense"
            },
            "Venezuelan Spanish": {
                "country": "Venezuela",
                "city": "Caracas",
                "description": "Español venezolano"
            },
            "Ecuadorian Spanish": {
                "country": "Ecuador",
                "city": "Quito",
                "description": "Español ecuatoriano"
            },
            "Peruvian Spanish": {
                "country": "Peru",
                "city": "Lima",
                "description": "Español peruano"
            },
            "Uruguayan Spanish": {
                "country": "Uruguay",
                "city": "Montevideo",
                "description": "Español uruguayo"
            }
        }
        
        selected_dialect = st.selectbox(
            "🌍 Dialecto objetivo:",
            options=list(dialect_options.keys()),
            help="Selecciona el dialecto español al que quieres traducir"
        )
        
        # Tone selector
        tone_options = {
            "Informal": "informal y amigable",
            "Neutral": "neutral y estándar",
            "Formal": "formal y respetuoso"
        }
        
        selected_tone = st.selectbox(
            "🎭 Tono:",
            options=list(tone_options.keys()),
            help="Selecciona el tono de la traducción"
        )
        
        # Display selection summary
        st.markdown("---")
        st.markdown("**📋 Configuración actual:**")
        st.markdown(f"**Dialecto:** {dialect_options[selected_dialect]['description']}")
        st.markdown(f"**Tono:** {tone_options[selected_tone]}")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Texto Original")
        
        # Text input
        input_text = st.text_area(
            "Escribe tu texto en español:",
            height=200,
            placeholder="Ejemplo: Hola, ¿cómo estás? Espero que tengas un buen día.",
            help="Ingresa cualquier oración en español que quieras traducir"
        )
        
        # Translation button
        translate_button = st.button(
            "🔄 Traducir",
            type="primary",
            use_container_width=True,
            disabled=not input_text.strip()
        )
    
    with col2:
        st.header("🎯 Traducción")
        
        # Translation output area
        if translate_button and input_text.strip():
            with st.spinner("🤖 Traduciendo..."):
                try:
                    # Initialize client
                    client = get_gemini_client()
                    
                    # Get dialect info
                    dialect_info = dialect_options[selected_dialect]
                    
                    # Perform translation
                    result = client.translate_text(
                        text=input_text.strip(),
                        target_dialect=selected_dialect,
                        country=dialect_info["country"],
                        city=dialect_info["city"],
                        tone=selected_tone
                    )
                    
                    if result["success"]:
                        # Display successful translation
                        st.success("✅ Traducción completada")
                        
                        # Show translation in a nice container
                        with st.container():
                            st.markdown("**🗣️ Resultado:**")
                            st.markdown(f"*{result['translation']}*")
                            
                            # Add TTS functionality
                            tts_client = get_tts_client()
                            if tts_client.is_available():
                                tts_html = tts_client.generate_tts_html(
                                    text=result['translation'],
                                    dialect=selected_dialect,
                                    tone=selected_tone
                                )
                                components.html(tts_html, height=200)
                            
                            # Additional info
                            st.markdown("---")
                            st.markdown(f"**🌍 Dialecto:** {dialect_info['description']}")
                            st.markdown(f"**🎭 Tono:** {tone_options[selected_tone]}")
                            st.markdown(f"**📍 Región:** {dialect_info['city']}, {dialect_info['country']}")
                        
                        # Feedback buttons for translation quality
                        st.markdown("**📊 ¿Qué te pareció la traducción?**")
                        col_feedback1, col_feedback2, col_feedback3 = st.columns([1, 1, 2])
                        
                        with col_feedback1:
                            if st.button("👍 Excelente", key="good_feedback"):
                                st.success("¡Gracias por tu feedback positivo!")
                        
                        with col_feedback2:
                            if st.button("👎 Mejorar", key="bad_feedback"):
                                st.info("Gracias por tu feedback. Trabajaremos en mejorar.")
                        
                        with col_feedback3:
                            if st.button("📊 Ver historial"):
                                st.info("Historial de traducciones próximamente")
                        
                        # Slack Integration - outside column layout for better button detection
                        st.markdown("---")
                        st.markdown("**📤 ¿Quieres compartir con el equipo?**")
                        
                        slack_client = get_slack_client()
                        st.write(f"🔍 DEBUG: Slack configured: {slack_client.is_configured}")
                        st.write(f"🔍 DEBUG: Translation available: {bool(result.get('translation'))}")
                        
                        if slack_client.is_configured:
                            if st.button("📤 Enviar a Slack", key="send_slack", help="Compartir traducción con el equipo"):
                                st.write("🔍 DEBUG: Button clicked!")
                                try:
                                    st.write(f"🔍 DEBUG: Sending translation: {result['translation'][:50]}...")
                                    with st.spinner("Enviando a Slack..."):
                                        slack_result = slack_client.send_translation(
                                            original_text=input_text.strip(),
                                            translation=result['translation'],
                                            dialect=selected_dialect,
                                            tone=selected_tone,
                                            country=dialect_info["country"],
                                            city=dialect_info["city"]
                                        )
                                        
                                        st.write(f"🔍 DEBUG: Slack result: {slack_result}")
                                        
                                        if slack_result["success"]:
                                            st.success("✅ Enviado a Slack exitosamente!")
                                        else:
                                            st.error(f"❌ Error: {slack_result['message']}")
                                            st.error(f"Detalles: {slack_result.get('error', 'Sin detalles')}")
                                except Exception as e:
                                    st.error(f"❌ Error inesperado: {str(e)}")
                                    st.write(f"🔍 DEBUG: Exception details: {str(e)}")
                        else:
                            st.warning("⚙️ Slack no configurado")
                        
                        # Future features placeholder comments
                        # TODO: Log translation to Google Sheets via n8n
                        # TODO: Store feedback data for prompt optimization
                        
                    else:
                        st.error(f"❌ Error en la traducción: {result['error']}")
                        
                except Exception as e:
                    st.error(f"❌ Error inesperado: {str(e)}")
                    st.markdown("Por favor, verifica tu conexión a internet y vuelve a intentar.")
        
        elif not input_text.strip():
            st.info("👆 Escribe algo de texto para traducir")
        else:
            st.info("✨ La traducción aparecerá aquí")
    
    # Footer with additional information
    st.markdown("---")
    with st.expander("ℹ️ Información adicional"):
        st.markdown("""
        **¿Cómo funciona?**
        
        Esta aplicación utiliza inteligencia artificial (Gemini Flash 2.0) para traducir texto español 
        a formas coloquiales específicas de diferentes países latinoamericanos.
        
        **Dialectos disponibles:**
        - 🇲🇽 **Mexicano**: Modismos y expresiones típicas de México
        - 🇦🇷 **Argentino**: Lunfardo y expresiones rioplatenses
        - 🇨🇷 **Costarricense**: Expresiones típicas de Costa Rica
        - 🇨🇱 **Chileno**: Chilenismos y expresiones locales
        - 🇨🇴 **Colombiano**: Expresiones típicas de Colombia
        - 🇺🇸 **Miami**: Español cubano-americano y expresiones de Miami
        - 🇳🇮 **Nicaragüense**: Expresiones típicas de Nicaragua
        - 🇻🇪 **Venezolano**: Modismos y expresiones venezolanas
        - 🇪🇨 **Ecuatoriano**: Expresiones típicas de Ecuador
        - 🇵🇪 **Peruano**: Modismos y expresiones peruanas
        - 🇺🇾 **Uruguayo**: Expresiones rioplatenses uruguayas
        
        **Tonos disponibles:**
        - **Informal**: Para conversaciones casuales entre amigos
        - **Neutral**: Para situaciones cotidianas generales
        - **Formal**: Para contextos profesionales o respetuosos
        """)
    
    # Future features section (commented)
    """
    # Future Features (Commented for implementation):
    
    # 1. TTS Integration
    if st.button("🔊 Escuchar traducción"):
        # TODO: Integrate with Chatterbox TTS API
        # tts_result = chatterbox_client.text_to_speech(result['translation'])
        # st.audio(tts_result)
        pass
    
    # 2. Feedback System
    col_feedback1, col_feedback2 = st.columns([1, 1])
    with col_feedback1:
        if st.button("👍 Buena traducción"):
            # TODO: Log positive feedback for prompt improvement
            pass
    with col_feedback2:
        if st.button("👎 Mejorar traducción"):
            # TODO: Log negative feedback for prompt improvement
            pass
    
    # 3. Translation History
    if st.button("📊 Ver historial"):
        # TODO: Display translation history from Google Sheets
        pass
    """

if __name__ == "__main__":
    main()
