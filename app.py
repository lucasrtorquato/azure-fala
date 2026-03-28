import io
import requests
import streamlit as st
from audio_recorder_streamlit import audio_recorder

st.set_page_config(
    page_title="Azure - Serviço de Fala",
    page_icon="🎙️",
    layout="wide"
)

st.title("🎙️ Azure Cognitive Services — Serviço de Fala")
st.markdown("Insira suas credenciais na barra lateral e experimente os recursos de fala do Azure.")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("🔑 Suas Credenciais Azure")
    subscription_key = st.text_input(
        "Chave de Subscrição (Speech Key)",
        type="password",
        placeholder="Cole sua Speech Key aqui"
    )
    region = st.text_input(
        "Região",
        placeholder="Ex.: brazilsouth, eastus",
        help="Região onde o recurso Speech foi criado."
    )
    st.divider()
    st.caption("As credenciais não são armazenadas. Use as suas próprias chaves do Azure.")
    st.markdown(
        "[Como criar um recurso Speech?](https://learn.microsoft.com/pt-br/azure/ai-services/speech-service/get-started-speech-to-text)"
    )

# ── Helper: obter token de acesso ─────────────────────────────────────────────
@st.cache_data(ttl=540, show_spinner=False)   # token válido por 10 min; cache por 9
def get_token(key: str, reg: str) -> str:
    url = f"https://{reg}.api.cognitive.microsoft.com/sts/v1.0/issuetoken"
    response = requests.post(url, headers={"Ocp-Apim-Subscription-Key": key})
    response.raise_for_status()
    return response.text


def check_credentials():
    if not subscription_key or not region:
        st.error("⚠️ Preencha a Chave de Subscrição e a Região na barra lateral.")
        st.stop()


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["🎤 Fala → Texto (STT)", "🔊 Texto → Fala (TTS)"])

# ── Tab 1: Speech-to-Text ─────────────────────────────────────────────────────
with tab1:
    st.subheader("Fala para Texto (Speech-to-Text)")
    st.markdown("Transcreva áudio gravado ou carregado para texto.")

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.markdown("#### Gravar pelo microfone")
        st.caption("Clique no ícone de microfone para iniciar/parar a gravação.")
        audio_bytes = audio_recorder(
            text="",
            recording_color="#e87070",
            neutral_color="#6aa36f",
            icon_size="2x",
            pause_threshold=3.0,
        )

    with col_right:
        st.markdown("#### Ou carregar arquivo de áudio")
        uploaded_file = st.file_uploader(
            "Arquivo WAV / OGG / MP3",
            type=["wav", "ogg", "mp3"],
            key="stt_upload"
        )

    lang_stt = st.selectbox(
        "Idioma do áudio",
        options=["pt-BR", "en-US", "es-ES", "fr-FR", "de-DE", "it-IT", "ja-JP", "zh-CN"],
        index=0,
        key="lang_stt"
    )

    audio_data = None
    content_type = "audio/wav"

    if audio_bytes:
        st.audio(audio_bytes, format="audio/wav")
        audio_data = audio_bytes
        content_type = "audio/wav; codecs=audio/pcm; samplerate=16000"
    elif uploaded_file:
        audio_data = uploaded_file.read()
        ext = uploaded_file.name.split(".")[-1].lower()
        content_type_map = {
            "wav": "audio/wav; codecs=audio/pcm; samplerate=16000",
            "ogg": "audio/ogg; codecs=opus",
            "mp3": "audio/mpeg",
        }
        content_type = content_type_map.get(ext, "audio/wav")
        st.audio(audio_data, format=f"audio/{ext}")

    if st.button("Transcrever", key="btn_stt"):
        if audio_data is None:
            st.warning("Grave ou carregue um áudio primeiro.")
        else:
            check_credentials()
            with st.spinner("Transcrevendo..."):
                try:
                    token = get_token(subscription_key, region)
                    url = (
                        f"https://{region}.stt.speech.microsoft.com"
                        f"/speech/recognition/conversation/cognitiveservices/v1"
                        f"?language={lang_stt}&format=detailed"
                    )
                    headers = {
                        "Authorization": f"Bearer {token}",
                        "Content-Type": content_type,
                    }
                    resp = requests.post(url, headers=headers, data=audio_data)
                    resp.raise_for_status()
                    result = resp.json()

                    recognition_status = result.get("RecognitionStatus", "")
                    if recognition_status == "Success":
                        nbest = result.get("NBest", [])
                        if nbest:
                            best = nbest[0]
                            st.success("Transcrição concluída!")
                            st.markdown(f"### 📄 Texto reconhecido\n> {best.get('Display', '')}")
                            with st.expander("Detalhes"):
                                st.json({
                                    "Confiança": f"{best.get('Confidence', 0):.2%}",
                                    "Léxico": best.get("Lexical", ""),
                                    "ITN": best.get("ITN", ""),
                                    "ITN mascarado": best.get("MaskedITN", ""),
                                })
                        else:
                            st.info("Nenhuma transcrição retornada.")
                    elif recognition_status == "NoMatch":
                        st.warning("Nenhuma fala reconhecida no áudio.")
                    elif recognition_status == "InitialSilenceTimeout":
                        st.warning("Silêncio detectado — envie um áudio com fala.")
                    else:
                        st.error(f"Status: {recognition_status}")
                        st.json(result)
                except requests.HTTPError as e:
                    st.error(f"Erro HTTP {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Erro: {e}")

# ── Tab 2: Text-to-Speech ─────────────────────────────────────────────────────
with tab2:
    st.subheader("Texto para Fala (Text-to-Speech)")
    st.markdown("Converta texto em áudio sintético usando vozes neurais do Azure.")

    VOICES = {
        "pt-BR — Francisca (feminino)": ("pt-BR", "pt-BR-FranciscaNeural"),
        "pt-BR — Antonio (masculino)": ("pt-BR", "pt-BR-AntonioNeural"),
        "pt-PT — Raquel (feminino)": ("pt-PT", "pt-PT-RaquelNeural"),
        "en-US — Jenny (feminino)": ("en-US", "en-US-JennyNeural"),
        "en-US — Guy (masculino)": ("en-US", "en-US-GuyNeural"),
        "es-ES — Elvira (feminino)": ("es-ES", "es-ES-ElviraNeural"),
        "fr-FR — Denise (feminino)": ("fr-FR", "fr-FR-DeniseNeural"),
        "de-DE — Katja (feminino)": ("de-DE", "de-DE-KatjaNeural"),
        "ja-JP — Nanami (feminino)": ("ja-JP", "ja-JP-NanamiNeural"),
        "zh-CN — Xiaoxiao (feminino)": ("zh-CN", "zh-CN-XiaoxiaoNeural"),
    }

    text_tts = st.text_area(
        "Texto a ser sintetizado",
        height=140,
        placeholder="Ex.: Olá! Bem-vindo ao Azure Speech Service.",
        key="tts_text"
    )

    voice_label = st.selectbox("Voz", options=list(VOICES.keys()), key="tts_voice")
    lang_tts, voice_name = VOICES[voice_label]

    col1, col2 = st.columns(2)
    rate = col1.slider("Velocidade (%)", min_value=50, max_value=200, value=100, step=5, key="tts_rate")
    pitch = col2.slider("Tom (semitones)", min_value=-10, max_value=10, value=0, key="tts_pitch")

    output_format = st.selectbox(
        "Formato de saída",
        options=["audio-16khz-128kbitrate-mono-mp3", "audio-24khz-160kbitrate-mono-mp3", "riff-16khz-16bit-mono-pcm"],
        key="tts_format"
    )

    if st.button("Sintetizar Fala", key="btn_tts"):
        if not text_tts.strip():
            st.warning("Digite um texto para sintetizar.")
        else:
            check_credentials()
            with st.spinner("Sintetizando..."):
                try:
                    token = get_token(subscription_key, region)
                    url = f"https://{region}.tts.speech.microsoft.com/cognitiveservices/v1"

                    rate_str = f"+{rate - 100}%" if rate >= 100 else f"{rate - 100}%"
                    pitch_str = f"+{pitch}st" if pitch >= 0 else f"{pitch}st"

                    ssml = f"""<speak version='1.0' xml:lang='{lang_tts}'>
  <voice xml:lang='{lang_tts}' name='{voice_name}'>
    <prosody rate='{rate_str}' pitch='{pitch_str}'>
      {text_tts}
    </prosody>
  </voice>
</speak>"""

                    is_mp3 = "mp3" in output_format
                    audio_fmt = "audio/mpeg" if is_mp3 else "audio/wav"

                    headers = {
                        "Authorization": f"Bearer {token}",
                        "Content-Type": "application/ssml+xml",
                        "X-Microsoft-OutputFormat": output_format,
                    }
                    resp = requests.post(url, headers=headers, data=ssml.encode("utf-8"))
                    resp.raise_for_status()

                    audio_content = resp.content
                    st.success("Áudio gerado com sucesso!")
                    st.audio(audio_content, format=audio_fmt)

                    ext = "mp3" if is_mp3 else "wav"
                    st.download_button(
                        label=f"⬇️ Baixar áudio (.{ext})",
                        data=audio_content,
                        file_name=f"azure_tts.{ext}",
                        mime=audio_fmt,
                    )
                except requests.HTTPError as e:
                    st.error(f"Erro HTTP {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    st.error(f"Erro: {e}")
