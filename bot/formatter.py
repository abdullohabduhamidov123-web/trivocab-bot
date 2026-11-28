import html

from bot.database import DictionaryEntry
from bot.i18n import t

LANG_FLAGS = {
    "uz": "🇺🇿",
    "en": "🇬🇧",
    "ru": "🇷🇺",
}


def format_dictionary_card(
    entry: DictionaryEntry,
    ui_lang: str,
    source_lang: str | None = None,
    corrected_word: str = "",
) -> str:
    """Render a clean, rich HTML dictionary card for Telegram."""
    lines: list[str] = []

    if corrected_word:
        lines.append(t(ui_lang, "typo_fixed", corrected=html.escape(corrected_word)).strip())
        lines.append("")

    pos = f" <i>({html.escape(entry.part_of_speech)})</i>" if entry.part_of_speech else ""
    tr = f" <code>{html.escape(entry.transcription_en)}</code>" if entry.transcription_en else ""

    # Show input language on top if known, followed by the 2 opposite languages
    lang_rows = {
        "uz": f"🇺🇿 <b>{html.escape(entry.word_uz.capitalize())}</b>",
        "en": f"🇬🇧 <b>{html.escape(entry.word_en)}</b>{tr}",
        "ru": f"🇷🇺 <b>{html.escape(entry.word_ru)}</b>",
    }
    order = ["uz", "en", "ru"]
    if source_lang in lang_rows:
        order = [source_lang] + [l for l in order if l != source_lang]

    for idx, code in enumerate(order):
        suffix = pos if idx == 0 else ""
        lines.append(f"{lang_rows[code]}{suffix}")

    lines.append("")
    lines.append(t(ui_lang, "label_definition"))
    if entry.def_en:
        lines.append(f"• <b>EN:</b> {html.escape(entry.def_en)}")
    if entry.def_ru:
        lines.append(f"• <b>RU:</b> {html.escape(entry.def_ru)}")
    if entry.def_uz:
        lines.append(f"• <b>UZ:</b> {html.escape(entry.def_uz)}")

    lines.append("")
    lines.append(t(ui_lang, "label_synonyms"))
    lines.append(f"• <b>EN:</b> {html.escape(entry.syn_en or '—')}")
    lines.append(f"• <b>RU:</b> {html.escape(entry.syn_ru or '—')}")
    lines.append(f"• <b>UZ:</b> {html.escape(entry.syn_uz or '—')}")

    examples = entry.examples
    if examples:
        lines.append("")
        lines.append(t(ui_lang, "label_examples"))
        badges = ["1️⃣", "2️⃣"]
        for i, ex in enumerate(examples[:2]):
            badge = badges[i] if i < len(badges) else "•"
            ex_en = html.escape(ex.get("en", ""))
            ex_ru = html.escape(ex.get("ru", ""))
            ex_uz = html.escape(ex.get("uz", ""))
            lines.append(f"{badge} <i>{ex_en}</i>")
            lines.append(f"— {ex_ru}")
            lines.append(f"— {ex_uz}")
            if i == 0 and len(examples) > 1:
                lines.append("")

    if entry.secondary_meaning:
        lines.append("")
        lines.append(t(ui_lang, "label_secondary", note=html.escape(entry.secondary_meaning)))

    return "\n".join(lines)


def format_text_translation(data: dict, ui_lang: str) -> str:
    """Render clean 2-target-language translation for longer sentences/paragraphs."""
    source_lang = data.get("source_lang", "uz")
    lines = [t(ui_lang, "text_translation_title"), ""]

    targets = [code for code in ("en", "ru", "uz") if code != source_lang]
    for idx, code in enumerate(targets):
        flag = LANG_FLAGS[code]
        label = code.upper()
        translated = (data.get(f"text_{code}") or "").strip()
        if translated:
            lines.append(f"{flag} <b>{label}:</b>\n{html.escape(translated)}")
            if idx < len(targets) - 1:
                lines.append("")

    return "\n".join(lines)
