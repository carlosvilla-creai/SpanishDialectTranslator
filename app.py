import streamlit as st
import streamlit.components.v1 as components
import os
from gemini_client import GeminiClient
from tts_client import TTSClient
from slack_client import SlackClient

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

    # Slack Integration — placed outside columns and translation blocks
    st.markdown("---")
    slack_client = get_slack_client()
    if slack_client.is_configured and st.session_state["last_translation"]:
        st.markdown("**📤 ¿Quieres compartirlo con el equipo en Slack?**")
        if st.button("📤 Enviar a Slack", key="send_slack"):
            st.write("🔍 DEBUG: Button clicked!")
            data = st.session_state["last_translation"]
            with st.spinner("Enviando a Slack..."):
                slack_result = slack_client.send_translation(
                    original_text=data["original"],
                    translation=data["translation"],
                    dialect=data["dialect"],
                    tone=data["tone"],
                    country=data["country"],
                    city=data["city"])
                st.write(f"🔍 DEBUG: Slack result: {slack_result}")
                if slack_result["success"]:
                    st.success("✅ Enviado a Slack exitosamente!")
                else:
                    st.error(f"❌ Error: {slack_result['message']}")
                    st.error(
                        f"Detalles: {slack_result.get('error', 'Sin detalles')}"
                    )
    elif not slack_client.is_configured:
        st.warning("⚙️ Slack no configurado")

    # Footer
    st.markdown("---")
    with st.expander("ℹ️ Información adicional"):
        st.markdown("""
        Esta aplicación utiliza Gemini Flash 2.0 para traducir texto español a formas coloquiales de diferentes países latinoamericanos.
        """)


if __name__ == "__main__":
    main()
