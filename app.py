import streamlit as st
import streamlit.components.v1 as components
import os
from urllib.parse import urlparse, parse_qs
from gemini_client import GeminiClient
from tts_client import TTSClient
from slack_client import SlackClient
from onedrive_client import OneDriveClient

# Page configuration
st.set_page_config(page_title="Traductor de Español(es)",
                   page_icon="🌎",
                   layout="wide")


# Initialize clients
@st.cache_resource
def get_gemini_client():
    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key:
        st.error(
            "⚠️ API key not found. Please set the GOOGLE_API_KEY environment variable."
        )
        st.stop()
    return GeminiClient(api_key)


@st.cache_resource
def get_tts_client():
    return TTSClient()


@st.cache_resource
def get_slack_client():
    return SlackClient()

@st.cache_resource
def get_onedrive_client():
    return OneDriveClient()


def main():
    # Init session state
    if "last_translation" not in st.session_state:
        st.session_state["last_translation"] = None

    # Header
    st.title("🌎 Traductor de Español(es)")
    st.markdown(
        "Traduce texto español a formas coloquiales de diferentes países latinoamericanos"
    )

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuración")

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

        tone_options = {
            "Informal": "informal y amigable",
            "Neutral": "neutral y estándar",
            "Formal": "formal y respetuoso"
        }

        selected_dialect = st.selectbox("🌍 Dialecto objetivo:",
                                        options=list(dialect_options.keys()))
        selected_tone = st.selectbox("🎭 Tono:",
                                     options=list(tone_options.keys()))

        st.markdown("---")
        st.markdown("**📋 Configuración actual:**")
        st.markdown(
            f"**Dialecto:** {dialect_options[selected_dialect]['description']}"
        )
        st.markdown(f"**Tono:** {tone_options[selected_tone]}")

    # Content columns
    col1, col2 = st.columns([1, 1])

    with col1:
        st.header("📝 Texto Original")
        input_text = st.text_area(
            "Escribe tu texto en español:",
            height=200,
            placeholder=
            "Ejemplo: Hola, ¿cómo estás? Espero que tengas un buen día.")
        translate_button = st.button("🔄 Traducir",
                                     type="primary",
                                     use_container_width=True,
                                     disabled=not input_text.strip())

    with col2:
        st.header("🎯 Traducción")
        if translate_button and input_text.strip():
            with st.spinner("🤖 Traduciendo..."):
                try:
                    client = get_gemini_client()
                    dialect_info = dialect_options[selected_dialect]
                    result = client.translate_text(
                        text=input_text.strip(),
                        target_dialect=selected_dialect,
                        country=dialect_info["country"],
                        city=dialect_info["city"],
                        tone=selected_tone)

                    if result["success"]:
                        st.success("✅ Traducción completada")
                        st.session_state["last_translation"] = {
                            "original": input_text.strip(),
                            "translation": result["translation"],
                            "dialect": selected_dialect,
                            "tone": selected_tone,
                            "country": dialect_info["country"],
                            "city": dialect_info["city"]
                        }

                        with st.container():
                            st.markdown("**🗣️ Resultado:**")
                            st.markdown(f"*{result['translation']}*")

                            tts_client = get_tts_client()
                            if tts_client.is_available():
                                tts_html = tts_client.generate_tts_html(
                                    text=result['translation'],
                                    dialect=selected_dialect,
                                    tone=selected_tone)
                                components.html(tts_html, height=200)

                            st.markdown("---")
                            st.markdown(
                                f"**🌍 Dialecto:** {dialect_info['description']}"
                            )
                            st.markdown(
                                f"**🎭 Tono:** {tone_options[selected_tone]}")
                            st.markdown(
                                f"**📍 Región:** {dialect_info['city']}, {dialect_info['country']}"
                            )

                        st.markdown("**📊 ¿Qué te pareció la traducción?**")
                        col_feedback1, col_feedback2, _ = st.columns([1, 1, 2])
                        with col_feedback1:
                            if st.button("👍 Excelente", key="good_feedback"):
                                st.success(
                                    "¡Gracias por tu feedback positivo!")
                        with col_feedback2:
                            if st.button("👎 Mejorar", key="bad_feedback"):
                                st.info(
                                    "Gracias por tu feedback. Trabajaremos en mejorar."
                                )
                    else:
                        st.error(
                            f"❌ Error en la traducción: {result['error']}")
                except Exception as e:
                    st.error(f"❌ Error inesperado: {str(e)}")
        elif not input_text.strip():
            st.info("👆 Escribe algo de texto para traducir")
        else:
            st.info("✨ La traducción aparecerá aquí")

    # Integration Actions — placed outside columns and translation blocks
    if st.session_state["last_translation"]:
        st.markdown("---")
        st.markdown("**📤 Compartir y Guardar**")
        
        col_slack, col_onedrive = st.columns([1, 1])
        
        # Slack Integration
        with col_slack:
            slack_client = get_slack_client()
            if slack_client.is_configured:
                if st.button("📤 Enviar a Slack", key="send_slack"):
                    data = st.session_state["last_translation"]
                    with st.spinner("Enviando a Slack..."):
                        slack_result = slack_client.send_translation(
                            original_text=data["original"],
                            translation=data["translation"],
                            dialect=data["dialect"],
                            tone=data["tone"],
                            country=data["country"],
                            city=data["city"])
                        
                        if slack_result["success"]:
                            st.success("✅ Enviado a Slack!")
                        else:
                            st.error(f"❌ Error: {slack_result['message']}")
            else:
                st.warning("⚙️ Slack no configurado")
        
        # OneDrive Integration
        with col_onedrive:
            onedrive_client = get_onedrive_client()
            if onedrive_client.is_configured and onedrive_client.access_token:
                if st.button("💾 Guardar en OneDrive", key="save_onedrive"):
                    data = st.session_state["last_translation"]
                    with st.spinner("Guardando en OneDrive..."):
                        save_result = onedrive_client.save_translation_history(
                            original_text=data["original"],
                            translation=data["translation"],
                            dialect=data["dialect"],
                            tone=data["tone"],
                            country=data["country"],
                            city=data["city"])
                        
                        if save_result["success"]:
                            st.success(f"✅ Guardado! Total: {save_result['total_translations']}")
                        else:
                            st.error(f"❌ Error: {save_result['message']}")
            else:
                st.warning("⚙️ OneDrive no configurado")

    # OneDrive History Management
    st.markdown("---")
    with st.expander("📊 Gestión de Historial OneDrive"):
        onedrive_client = get_onedrive_client()
        
        if not onedrive_client.is_configured:
            st.warning("⚙️ OneDrive no configurado. Necesitas credenciales de Microsoft Azure.")
            st.code("""
Configurar variables de entorno:
- MICROSOFT_CLIENT_ID (Application ID de Azure)
- MICROSOFT_CLIENT_SECRET (Client Secret de Azure)  
- MICROSOFT_TENANT_ID (Directory ID - formato: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx)
            """)
            st.error("⚠️ **Problema detectado**: El TENANT_ID parece ser incorrecto. Debe ser el Directory ID (GUID de 36 caracteres), no el Client Secret.")
        elif not onedrive_client.access_token:
            st.info("🔐 Autorización de OneDrive requerida")
            auth_url = onedrive_client.get_auth_url()
            
            st.markdown("**Configuración requerida en Azure Portal:**")
            st.code("Redirect URI: https://login.microsoftonline.com/common/oauth2/nativeclient")
            st.markdown("Ve a Azure Portal → App registrations → Tu app → Authentication → Add a platform → Mobile and desktop applications → Check the nativeclient URL")
            
            st.markdown("**Pasos para autorizar:**")
            st.markdown(f"1. [🔗 Haz clic aquí para autorizar OneDrive]({auth_url})")
            st.markdown("2. Inicia sesión con tu cuenta Microsoft")
            st.markdown("3. Acepta los permisos solicitados")
            st.markdown("4. **Importante**: Te llevará a una página en blanco, copia toda la URL")
            st.markdown("5. Pega la URL completa abajo")
            
            redirect_url = st.text_input(
                "URL completa después de autorizar:", 
                help="Pega aquí la URL completa (que contiene code=...)",
                placeholder="https://login.microsoftonline.com/common/oauth2/nativeclient?code=..."
            )
            
            if st.button("✅ Extraer código y autorizar") and redirect_url:
                try:
                    # Extract authorization code from URL
                    parsed_url = urlparse(redirect_url)
                    query_params = parse_qs(parsed_url.query)
                    auth_code = query_params.get('code', [None])[0]
                    
                    st.write(f"🔍 URL procesada: {redirect_url}")
                    st.write(f"🔍 Código extraído: {auth_code[:20] if auth_code else 'None'}...")
                    
                    if auth_code:
                        with st.spinner("Intercambiando código por token..."):
                            token_result = onedrive_client.exchange_code_for_token(auth_code)
                            if token_result["success"]:
                                st.success("✅ OneDrive autorizado correctamente!")
                                st.rerun()
                            else:
                                st.error(f"❌ Error: {token_result['message']}")
                                if 'error' in token_result:
                                    st.code(token_result['error'])
                    else:
                        st.error("❌ No se encontró código de autorización en la URL")
                except Exception as e:
                    st.error(f"❌ Error procesando URL: {str(e)}")
        else:
            st.success("✅ OneDrive conectado")
            
            col_stats, col_export = st.columns([1, 1])
            
            with col_stats:
                if st.button("📈 Ver estadísticas"):
                    with st.spinner("Cargando estadísticas..."):
                        stats_result = onedrive_client.get_translation_stats()
                        if stats_result["success"]:
                            stats = stats_result["stats"]
                            st.metric("Total traducciones", stats["total_translations"])
                            
                            if stats["total_translations"] > 0:
                                st.write("**Dialectos más usados:**")
                                for dialect, count in list(stats["dialects_used"].items())[:5]:
                                    st.write(f"• {dialect}: {count}")
                                
                                st.write("**Tonos preferidos:**")
                                for tone, count in stats["tones_used"].items():
                                    st.write(f"• {tone}: {count}")
                        else:
                            st.error(f"Error: {stats_result['message']}")
            
            with col_export:
                if st.button("📥 Exportar CSV"):
                    with st.spinner("Exportando a CSV..."):
                        export_result = onedrive_client.export_to_csv()
                        if export_result["success"]:
                            st.success(f"✅ Exportado: {export_result['records_exported']} registros")
                        else:
                            st.error(f"Error: {export_result['message']}")
            
            if st.button("🔄 Probar conexión"):
                test_result = onedrive_client.test_connection()
                if test_result["success"]:
                    st.success(f"✅ Conectado como: {test_result['user']}")
                else:
                    st.error(f"❌ {test_result['message']}")

    # Footer
    st.markdown("---")
    with st.expander("ℹ️ Información adicional"):
        st.markdown("""
        Esta aplicación utiliza Gemini Flash 2.0 para traducir texto español a formas coloquiales de diferentes países latinoamericanos.
        
        **Integraciones:**
        - 🤖 Google Gemini Flash 2.0 para traducción
        - 🔊 Web Speech API para texto-a-voz
        - 💬 Slack para compartir con equipos
        - 💾 OneDrive para historial de traducciones
        """)


if __name__ == "__main__":
    main()
