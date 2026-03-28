# 🎙️ Azure Cognitive Services — Serviço de Fala

Aplicação Streamlit para explorar o **Azure Speech Service** — transcrição de fala e síntese de voz neural.

## Funcionalidades

| Aba | O que faz |
|-----|-----------|
| 🎤 Fala → Texto (STT) | Grava pelo microfone ou carrega arquivo de áudio e transcreve para texto |
| 🔊 Texto → Fala (TTS) | Converte texto em áudio com vozes neurais, controle de velocidade e tom |

## Como usar

1. Acesse a aplicação no Streamlit Cloud (link acima)
2. Na **barra lateral**, insira:
   - **Speech Key** do seu recurso Azure Speech
   - **Região** do recurso (ex.: `brazilsouth`, `eastus`)
3. Escolha a aba desejada e interaja

> As credenciais **não são armazenadas** — cada aluno usa as suas próprias.

## Criar um recurso Azure Speech

1. Acesse o [Portal Azure](https://portal.azure.com)
2. Crie um recurso **"Speech"** (Azure AI Speech)
3. Anote a **Key 1** e a **Região** em *Chaves e Ponto de Extremidade*

## Vozes disponíveis

- 🇧🇷 pt-BR: Francisca (feminino), Antonio (masculino)
- 🇵🇹 pt-PT: Raquel (feminino)
- 🇺🇸 en-US: Jenny, Guy
- 🇪🇸 es-ES: Elvira
- 🇫🇷 fr-FR: Denise
- 🇩🇪 de-DE: Katja
- 🇯🇵 ja-JP: Nanami
- 🇨🇳 zh-CN: Xiaoxiao

## Executar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Dependências

```
streamlit
requests
audio-recorder-streamlit
```
