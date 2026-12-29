import io
from services.ai_service import _get_client
from config.settings import settings


def transcribe_audio(audio_bytes: bytes, filename: str = "voice.wav") -> str:
    """
    Transcribes recorded Hindi/Hinglish/English microphone audio into text
    using the configured Whisper model (Groq whisper-large-v3 or OpenAI whisper-1).
    """
    if not audio_bytes:
        raise ValueError("No audio data received. Please record your voice first.")

    client = _get_client()

    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename

    transcription = client.audio.transcriptions.create(
        model=settings.OPENAI_WHISPER_MODEL,
        file=audio_file,
        response_format="text",
    )

    return str(transcription).strip()
