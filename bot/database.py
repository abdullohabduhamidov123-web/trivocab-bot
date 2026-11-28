import json
import math
import re
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    delete,
    func,
    select,
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from bot.config import settings

APOSTROPHE_VARIANTS = ("ʻ", "ʼ", "’", "‘", "`", "´", "ʹ")


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def normalize_lookup_key(raw: str) -> str:
    """Normalize a word/phrase for deterministic cache lookups across scripts and apostrophes."""
    text = (raw or "").strip().lower()
    # Remove combining acute stress marks (e.g. молоко́ -> молоко)
    text = text.replace("\u0301", "")
    for ch in APOSTROPHE_VARIANTS:
        text = text.replace(ch, "'")
    text = re.sub(r"\s+", " ", text)
    text = text.strip(" .,!?;:\"'()[]{}")
    return text[:160]


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    telegram_id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=False)
    username: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ui_lang: Mapped[str] = mapped_column(String(8), default="uz")
    is_registered: Mapped[bool] = mapped_column(Boolean, default=False)
    daily_reminder: Mapped[bool] = mapped_column(Boolean, default=False)
    ai_requests_today: Mapped[int] = mapped_column(Integer, default=0)
    last_request_date: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class DictionaryEntry(Base):
    __tablename__ = "dictionary_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    word_uz: Mapped[str] = mapped_column(String(200))
    word_ru: Mapped[str] = mapped_column(String(200))
    word_en: Mapped[str] = mapped_column(String(200))
    transcription_en: Mapped[str] = mapped_column(String(120), default="")
    part_of_speech: Mapped[str] = mapped_column(String(120), default="")
    def_en: Mapped[str] = mapped_column(Text, default="")
    def_ru: Mapped[str] = mapped_column(Text, default="")
    def_uz: Mapped[str] = mapped_column(Text, default="")
    syn_en: Mapped[str] = mapped_column(String(300), default="—")
    syn_ru: Mapped[str] = mapped_column(String(300), default="—")
    syn_uz: Mapped[str] = mapped_column(String(300), default="—")
    examples_json: Mapped[str] = mapped_column(Text, default="[]")
    secondary_meaning: Mapped[str] = mapped_column(Text, default="")
    audio_en_file_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    audio_ru_file_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    @property
    def examples(self) -> list[dict[str, str]]:
        try:
            data = json.loads(self.examples_json or "[]")
            return data if isinstance(data, list) else []
        except Exception:
            return []


class WordAlias(Base):
    __tablename__ = "word_aliases"

    alias: Mapped[str] = mapped_column(String(160), primary_key=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("dictionary_entries.id", ondelete="CASCADE"), index=True)
    entry: Mapped[DictionaryEntry] = relationship("DictionaryEntry", lazy="joined")


class UserWord(Base):
    __tablename__ = "user_words"
    __table_args__ = (UniqueConstraint("user_id", "entry_id", name="uq_user_entry"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    entry_id: Mapped[int] = mapped_column(ForeignKey("dictionary_entries.id", ondelete="CASCADE"))
    box: Mapped[int] = mapped_column(Integer, default=0)
    review_count: Mapped[int] = mapped_column(Integer, default=0)
    last_reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    entry: Mapped[DictionaryEntry] = relationship("DictionaryEntry", lazy="joined")


class BotSetting(Base):
    __tablename__ = "bot_settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, default="")


_engine_kwargs: dict = {
    "connect_args": settings.db_connect_args,
    "pool_pre_ping": True,
}
if settings.database_url.startswith("postgresql"):
    _engine_kwargs["pool_recycle"] = 240

engine = create_async_engine(settings.database_url, **_engine_kwargs)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


# ----------------- User Operations -----------------


async def get_user(telegram_id: int) -> Optional[User]:
    async with SessionLocal() as session:
        return await session.get(User, telegram_id)


async def upsert_user_lang(telegram_id: int, username: Optional[str], lang: str) -> User:
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if user is None:
            user = User(
                telegram_id=telegram_id,
                username=username,
                ui_lang=lang,
                is_registered=False,
            )
            session.add(user)
        else:
            user.ui_lang = lang
            if username:
                user.username = username
        await session.commit()
        await session.refresh(user)
        return user


async def complete_user_registration(telegram_id: int, username: Optional[str], full_name: str) -> User:
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if user is None:
            user = User(
                telegram_id=telegram_id,
                username=username,
                full_name=full_name.strip(),
                ui_lang="uz",
                is_registered=True,
            )
            session.add(user)
        else:
            user.full_name = full_name.strip()
            user.is_registered = True
            if username:
                user.username = username
        await session.commit()
        await session.refresh(user)
        return user


async def toggle_user_reminder(telegram_id: int) -> bool:
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if not user:
            return False
        user.daily_reminder = not user.daily_reminder
        await session.commit()
        return user.daily_reminder


async def check_and_increment_daily_quota(telegram_id: int, daily_limit: int) -> bool:
    """Return True and increment counter if user is within today's AI request quota."""
    today = utcnow().strftime("%Y-%m-%d")
    async with SessionLocal() as session:
        user = await session.get(User, telegram_id)
        if not user:
            return True
        if user.last_request_date != today:
            user.last_request_date = today
            user.ai_requests_today = 0
        if user.ai_requests_today >= daily_limit:
            return False
        user.ai_requests_today += 1
        await session.commit()
        return True


# ----------------- Smart Cache & Dictionary Operations -----------------


async def find_cached_entry(query_text: str) -> Optional[DictionaryEntry]:
    key = normalize_lookup_key(query_text)
    if not key:
        return None
    async with SessionLocal() as session:
        alias_row = await session.get(WordAlias, key)
        return alias_row.entry if alias_row else None


async def get_entry_by_id(entry_id: int) -> Optional[DictionaryEntry]:
    async with SessionLocal() as session:
        return await session.get(DictionaryEntry, entry_id)


async def save_dictionary_entry(data: dict, raw_input: Optional[str] = None, is_typo: bool = False) -> DictionaryEntry:
    """Save a newly generated dictionary entry (or reuse existing if one of the canonical words already exists)."""
    canonical_keys = {
        normalize_lookup_key(data.get("word_uz", "")),
        normalize_lookup_key(data.get("word_ru", "")),
        normalize_lookup_key(data.get("word_en", "")),
    }
    if raw_input and not is_typo:
        canonical_keys.add(normalize_lookup_key(raw_input))
    canonical_keys.discard("")

    async with SessionLocal() as session:
        existing_entry: Optional[DictionaryEntry] = None
        for key in canonical_keys:
            alias_obj = await session.get(WordAlias, key)
            if alias_obj and alias_obj.entry:
                existing_entry = alias_obj.entry
                break

        if existing_entry is None:
            existing_entry = DictionaryEntry(
                word_uz=data.get("word_uz", "").strip(),
                word_ru=data.get("word_ru", "").strip(),
                word_en=data.get("word_en", "").strip(),
                transcription_en=data.get("transcription_en", "").strip(),
                part_of_speech=data.get("part_of_speech", "").strip(),
                def_en=data.get("def_en", "").strip(),
                def_ru=data.get("def_ru", "").strip(),
                def_uz=data.get("def_uz", "").strip(),
                syn_en=data.get("syn_en", "—").strip() or "—",
                syn_ru=data.get("syn_ru", "—").strip() or "—",
                syn_uz=data.get("syn_uz", "—").strip() or "—",
                examples_json=json.dumps(data.get("examples", []), ensure_ascii=False),
                secondary_meaning=data.get("secondary_meaning", "").strip(),
            )
            session.add(existing_entry)
            await session.flush()

        for key in canonical_keys:
            if await session.get(WordAlias, key) is None:
                session.add(WordAlias(alias=key, entry_id=existing_entry.id))

        await session.commit()
        await session.refresh(existing_entry)
        return existing_entry


async def save_entry_audio_file_id(entry_id: int, lang: str, file_id: str) -> None:
    async with SessionLocal() as session:
        entry = await session.get(DictionaryEntry, entry_id)
        if not entry:
            return
        if lang == "en":
            entry.audio_en_file_id = file_id
        elif lang == "ru":
            entry.audio_ru_file_id = file_id
        await session.commit()


# ----------------- Personal Vocabulary & Flashcards -----------------


async def add_word_to_user(telegram_id: int, entry_id: int) -> None:
    async with SessionLocal() as session:
        stmt = select(UserWord).where(
            UserWord.user_id == telegram_id,
            UserWord.entry_id == entry_id,
        )
        existing = (await session.execute(stmt)).scalar_one_or_none()
        if existing is None:
            session.add(UserWord(user_id=telegram_id, entry_id=entry_id, box=0))
            await session.commit()


async def get_flashcard_batch(telegram_id: int, limit: int = 10) -> list[UserWord]:
    """Fetch words prioritized by lowest Leitner box (hardest/newest first) and least recently reviewed."""
    async with SessionLocal() as session:
        stmt = (
            select(UserWord)
            .where(UserWord.user_id == telegram_id)
            .order_by(UserWord.box.asc(), UserWord.last_reviewed_at.asc().nullsfirst(), UserWord.added_at.desc())
            .limit(limit)
        )
        rows = (await session.execute(stmt)).scalars().all()
        return list(rows)


async def get_user_word_by_id(user_word_id: int) -> Optional[UserWord]:
    async with SessionLocal() as session:
        stmt = select(UserWord).where(UserWord.id == user_word_id)
        return (await session.execute(stmt)).scalar_one_or_none()


async def record_flashcard_review(user_word_id: int, knew: bool) -> None:
    async with SessionLocal() as session:
        uw = await session.get(UserWord, user_word_id)
        if not uw:
            return
        uw.review_count += 1
        uw.last_reviewed_at = utcnow()
        if knew:
            uw.box = min(uw.box + 1, 5)
        else:
            uw.box = 0
        await session.commit()


async def get_user_words_page(telegram_id: int, page: int = 1, page_size: int = 8) -> tuple[list[UserWord], int, int]:
    """Return (items, total_count, total_pages)."""
    async with SessionLocal() as session:
        count_stmt = select(func.count(UserWord.id)).where(UserWord.user_id == telegram_id)
        total = (await session.execute(count_stmt)).scalar_one() or 0
        if total == 0:
            return [], 0, 1
        total_pages = max(1, math.ceil(total / page_size))
        page = max(1, min(page, total_pages))
        offset = (page - 1) * page_size
        stmt = (
            select(UserWord)
            .where(UserWord.user_id == telegram_id)
            .order_by(UserWord.added_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        items = list((await session.execute(stmt)).scalars().all())
        return items, total, total_pages


async def delete_user_word(telegram_id: int, entry_id: int) -> bool:
    async with SessionLocal() as session:
        stmt = delete(UserWord).where(
            UserWord.user_id == telegram_id,
            UserWord.entry_id == entry_id,
        )
        res = await session.execute(stmt)
        await session.commit()
        return (res.rowcount or 0) > 0


async def get_user_stats(telegram_id: int) -> dict:
    async with SessionLocal() as session:
        total = (
            await session.execute(select(func.count(UserWord.id)).where(UserWord.user_id == telegram_id))
        ).scalar_one() or 0
        mastered = (
            await session.execute(
                select(func.count(UserWord.id)).where(UserWord.user_id == telegram_id, UserWord.box >= 3)
            )
        ).scalar_one() or 0
        reviews = (
            await session.execute(
                select(func.coalesce(func.sum(UserWord.review_count), 0)).where(UserWord.user_id == telegram_id)
            )
        ).scalar_one() or 0
        return {
            "total": total,
            "mastered": mastered,
            "learning": max(0, total - mastered),
            "reviews": reviews,
        }


async def get_users_for_daily_reminder() -> list[tuple[User, int]]:
    """Return registered users with daily_reminder=True who have at least 1 saved word."""
    async with SessionLocal() as session:
        stmt = (
            select(User, func.count(UserWord.id).label("word_count"))
            .join(UserWord, UserWord.user_id == User.telegram_id)
            .where(User.is_registered.is_(True), User.daily_reminder.is_(True))
            .group_by(User.telegram_id)
            .having(func.count(UserWord.id) > 0)
        )
        rows = (await session.execute(stmt)).all()
        return [(row[0], int(row[1])) for row in rows]


# ----------------- Admin & Bot Settings -----------------


async def get_admin_stats() -> dict:
    async with SessionLocal() as session:
        total_users = (await session.execute(select(func.count(User.telegram_id)))).scalar_one() or 0
        registered_users = (
            await session.execute(select(func.count(User.telegram_id)).where(User.is_registered.is_(True)))
        ).scalar_one() or 0
        cached_words = (await session.execute(select(func.count(DictionaryEntry.id)))).scalar_one() or 0
        saved_links = (await session.execute(select(func.count(UserWord.id)))).scalar_one() or 0
        return {
            "total_users": total_users,
            "registered_users": registered_users,
            "cached_words": cached_words,
            "saved_links": saved_links,
        }


async def get_all_users_with_word_counts() -> list[tuple[User, int]]:
    async with SessionLocal() as session:
        stmt = (
            select(User, func.count(UserWord.id))
            .outerjoin(UserWord, UserWord.user_id == User.telegram_id)
            .group_by(User.telegram_id)
            .order_by(User.created_at.desc())
        )
        rows = (await session.execute(stmt)).all()
        return [(row[0], int(row[1] or 0)) for row in rows]


async def get_all_user_ids() -> list[int]:
    async with SessionLocal() as session:
        rows = (await session.execute(select(User.telegram_id))).scalars().all()
        return list(rows)


async def get_sub_settings() -> dict[str, str]:
    async with SessionLocal() as session:
        rows = (await session.execute(select(BotSetting))).scalars().all()
        mapping = {r.key: r.value for r in rows}
        return {
            "enabled": mapping.get("sub_enabled", "0"),
            "channel_id": mapping.get("sub_channel_id", ""),
            "channel_url": mapping.get("sub_channel_url", ""),
        }


async def set_sub_settings(enabled: bool, channel_id: Optional[str] = None, channel_url: Optional[str] = None) -> None:
    async with SessionLocal() as session:
        updates = {"sub_enabled": "1" if enabled else "0"}
        if channel_id is not None:
            updates["sub_channel_id"] = channel_id.strip()
        if channel_url is not None:
            updates["sub_channel_url"] = channel_url.strip()

        for k, v in updates.items():
            row = await session.get(BotSetting, k)
            if row is None:
                session.add(BotSetting(key=k, value=v))
            else:
                row.value = v
        await session.commit()
