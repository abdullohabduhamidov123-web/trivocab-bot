import json
import logging
import re
import time
from collections import defaultdict, deque

import aiohttp

from bot.config import settings

logger = logging.getLogger(__name__)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"

# Sliding-window per-minute AI request tracker (per user_id)
_minute_buckets: dict[int, deque[float]] = defaultdict(deque)


def check_minute_rate_limit(user_id: int, max_per_minute: int) -> bool:
    """Return True if user has not exceeded per-minute AI calls."""
    now = time.monotonic()
    q = _minute_buckets[user_id]
    while q and now - q[0] > 60.0:
        q.popleft()
    if len(q) >= max_per_minute:
        return False
    q.append(now)
    return True


def is_obviously_long_text(text: str) -> bool:
    """Fast heuristic: 6+ words or multi-sentence text goes straight to text translation mode."""
    cleaned = text.strip()
    words = cleaned.split()
    if len(words) >= 6:
        return True
    if "\n" in cleaned and len(words) >= 3:
        return True
    # Complete sentence ending with punctuation and having 4+ words
    if len(words) >= 4 and cleaned[-1:] in (".", "!", "?"):
        return True
    return False


SYSTEM_INSTRUCTION = """You are an expert trilingual lexicographer and translator for Uzbek (uz), Russian (ru), and English (en).

TASK:
Analyze the user's input and respond STRICTLY in valid JSON matching the requested schema.

MODE RULES:
1. Choose "mode": "dictionary" when the input is a single word, compound word, phrasal verb, collocation, or short idiom (1 to 4 words expressing a single lexical concept, e.g. "sut", "сут", "milk", "молоко", "give up", "ko'ngli to'q", "иметь в виду").
2. Choose "mode": "text" when the input is a complete grammatical sentence, question, or a longer text/paragraph (typically 4-5+ words forming a sentence/message).

RULES FOR "mode": "dictionary":
- Detect "source_lang": "uz", "ru", or "en". Note: Uzbek written in Cyrillic (e.g. "сут", "китоб", "олма") is "uz" and is NOT a typo ("is_typo": false).
- If the user made an actual spelling error (e.g. "mlik", "малако", "kitop"), set "is_typo": true and set "corrected_word" to the properly spelled word in the user's language (in standard Latin if Uzbek). Otherwise "is_typo": false and "corrected_word": "".
- Provide canonical lemma forms:
  - "word_uz": in standard modern Uzbek Latin script (e.g. "sut", "kitob", "o'qimoq").
  - "word_en": in English (e.g. "milk", "give up").
  - "transcription_en": IPA transcription wrapped in slashes, e.g. "/mɪlk/".
  - "word_ru": in Russian with an acute accent mark (U+0301) on the stressed vowel for multi-syllable words, e.g. "молоко́".
  - "part_of_speech": concise part of speech in all 3 languages, e.g. "ot / noun / сущ." or "fe'l / verb / глагол" or "ibora / phrase / фраза".
- Definitions (1 clear, concise sentence in each language):
  - "def_en": English definition.
  - "def_ru": Russian definition.
  - "def_uz": Uzbek definition in standard Latin script.
- Synonyms / close words (2-3 synonyms separated by commas, or "—" if none):
  - "syn_en", "syn_ru", "syn_uz" (Uzbek in Latin script).
- "examples": array of EXACTLY 2 natural, practical everyday example sentences, each translated parallelly into all 3 languages:
  [{"en": "...", "ru": "...", "uz": "..."}, {"en": "...", "ru": "...", "uz": "..."}]
  (Uzbek sentences MUST be in standard Latin script).
- "secondary_meaning": "" if unambiguous. If the word has a very common second meaning (e.g. "olma" = apple / don't take; "bank" = financial bank / river bank; "ключ" = key / spring), write a brief 1-line note covering the second meaning; otherwise leave "".

RULES FOR "mode": "text":
- Detect "source_lang": "uz", "ru", or "en" (if mixed, pick the dominant language).
- Translate the full text accurately and naturally into the OTHER TWO languages:
  - "text_uz": Uzbek translation in standard Latin script (leave "" if source_lang is "uz").
  - "text_ru": Russian translation (leave "" if source_lang is "ru").
  - "text_en": English translation (leave "" if source_lang is "en").

OUTPUT FORMAT (single JSON object, NEVER an array):
For dictionary mode:
{
  "mode": "dictionary",
  "source_lang": "uz",
  "is_typo": false,
  "corrected_word": "",
  "word_uz": "sut",
  "word_en": "milk",
  "transcription_en": "/mɪlk/",
  "word_ru": "молоко́",
  "part_of_speech": "ot / noun / сущ.",
  "def_en": "An opaque white fluid rich in fat and protein, secreted by female mammals.",
  "def_ru": "Белая питательная жидкость, вырабатываемая молочными железами.",
  "def_uz": "Sutemizuvchilar organizmidan ajralib chiqadigan oq rangli to'yimli suyuqlik.",
  "syn_en": "dairy",
  "syn_ru": "молочко",
  "syn_uz": "oqlik",
  "examples": [
    {"en": "I drink warm milk every morning.", "ru": "Я пью тёплое молоко каждое утро.", "uz": "Men har kuni ertalab iliq sut ichaman."},
    {"en": "Please buy a bottle of milk.", "ru": "Пожалуйста, купи бутылку молока.", "uz": "Iltimos, bir shisha sut sotib ol."}
  ],
  "secondary_meaning": ""
}

For text mode:
{
  "mode": "text",
  "source_lang": "uz",
  "text_uz": "",
  "text_en": "...",
  "text_ru": "..."
}
"""


def _extract_json(raw_text: str) -> dict:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    parsed = json.loads(cleaned)
    if isinstance(parsed, list) and parsed and isinstance(parsed[0], dict):
        return parsed[0]
    if not isinstance(parsed, dict):
        raise ValueError("Expected JSON object from Gemini")
    return parsed


async def analyze_with_gemini(user_text: str, force_text_mode: bool = False) -> dict:
    """Call Gemini REST API with structured JSON output and automatic fast model fallback."""
    if not settings.gemini_api_key or settings.gemini_api_key.startswith("PASTE_"):
        raise RuntimeError("GEMINI_API_KEY is not configured in .env")

    candidates: list[str] = []
    for m in (
        settings.gemini_model,
        "gemini-flash-lite-latest",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-3.8-flash",
        "gemini-flash-latest",
    ):
        if m and m not in candidates:
            candidates.append(m)

    mode_hint = (
        "\nIMPORTANT: Treat this input strictly as 'mode': 'text' and translate the whole text into the other 2 languages."
        if force_text_mode
        else ""
    )

    last_error: Exception | None = None
    timeout = aiohttp.ClientTimeout(total=18)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        for model_name in candidates:
            gen_cfg: dict = {
                "temperature": 0.2,
                "responseMimeType": "application/json",
            }
            if "3.8" in model_name:
                gen_cfg["thinkingConfig"] = {"thinkingBudget": 0}

            payload = {
                "systemInstruction": {"parts": [{"text": SYSTEM_INSTRUCTION + mode_hint}]},
                "contents": [{"role": "user", "parts": [{"text": user_text}]}],
                "generationConfig": gen_cfg,
            }
            url = f"{GEMINI_API_BASE}/{model_name}:generateContent?key={settings.gemini_api_key}"
            try:
                async with session.post(url, json=payload) as resp:
                    body = await resp.text()
                    if resp.status == 200:
                        parsed_resp = json.loads(body)
                        parts = (
                            parsed_resp.get("candidates", [{}])[0]
                            .get("content", {})
                            .get("parts", [])
                        )
                        text_part = next((p["text"] for p in parts if "text" in p and not p.get("thought")), None)
                        if not text_part:
                            raise ValueError(f"Empty response parts from {model_name}")
                        return _extract_json(text_part)

                    logger.warning("Gemini model %s returned HTTP %s: %s", model_name, resp.status, body[:300])
                    if resp.status in (400, 403) and "API_KEY_INVALID" in body:
                        raise RuntimeError("Invalid GEMINI_API_KEY")
                    last_error = RuntimeError(f"HTTP {resp.status} from {model_name}")
            except Exception as exc:
                last_error = exc
                logger.warning("Gemini call failed on %s: %s", model_name, exc)
                if "Invalid GEMINI_API_KEY" in str(exc):
                    break

    raise RuntimeError(f"All Gemini models failed: {last_error}")
