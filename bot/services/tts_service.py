import asyncio
import io
import logging

import edge_tts
from gtts import gTTS

logger = logging.getLogger(__name__)

VOICE_MAP = {
    "en": "en-US-AriaNeural",
    "ru": "ru-RU-SvetlanaNeural",
}


def _clean_for_tts(word: str) -> str:
    """Remove combining acute accent marks so TTS engines read cleanly."""
    return (word or "").replace("\u0301", "").strip()


def _gtts_sync(text: str, lang: str) -> bytes:
    buf = io.BytesIO()
    tts = gTTS(text=text, lang=lang)
    tts.write_to_fp(buf)
    return buf.getvalue()


async def synthesize_speech(word: str, lang: str) -> bytes:
    """Generate MP3 pronunciation bytes in memory (edge-tts primary, gTTS fallback)."""
    clean_text = _clean_for_tts(word)
    if not clean_text:
        raise ValueError("Empty word for TTS")

    voice = VOICE_MAP.get(lang, "en-US-AriaNeural")
    try:
        communicate = edge_tts.Communicate(text=clean_text, voice=voice)
        buf = io.BytesIO()
        async for chunk in communicate.stream():
            if chunk.get("type") == "audio" and chunk.get("data"):
                buf.write(chunk["data"])
        audio_bytes = buf.getvalue()
        if audio_bytes:
            return audio_bytes
    except Exception as exc:
        logger.warning("edge-tts failed for '%s' (%s), falling back to gTTS: %s", clean_text, lang, exc)

    gtts_lang = "ru" if lang == "ru" else "en"
    return await asyncio.to_thread(_gtts_sync, clean_text, gtts_lang)
