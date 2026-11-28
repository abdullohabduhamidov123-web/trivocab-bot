import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _normalize_database_url(raw_url: str) -> tuple[str, dict]:
    """Convert standard postgres URLs into async SQLAlchemy URLs (compatible with Neon/Supabase & SQLite)."""
    url = (raw_url or "").strip()
    if not url:
        db_path = (BASE_DIR / "bot_data.db").as_posix()
        return f"sqlite+aiosqlite:///{db_path}", {}

    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    connect_args: dict = {}
    if url.startswith("postgresql+asyncpg://"):
        parts = urlsplit(url)
        query_params = dict(parse_qsl(parts.query, keep_blank_values=True))
        sslmode = query_params.pop("sslmode", None)
        query_params.pop("channel_binding", None)
        if sslmode and sslmode != "disable":
            connect_args["ssl"] = "require"
        # PgBouncer (-pooler) compatibility on Neon/Supabase
        connect_args["statement_cache_size"] = 0
        clean_query = urlencode(query_params)
        url = urlunsplit((parts.scheme, parts.netloc, parts.path, clean_query, parts.fragment))

    return url, connect_args


def _parse_admin_ids(raw_ids: str) -> set[int]:
    result: set[int] = set()
    for chunk in (raw_ids or "").replace(";", ",").split(","):
        chunk = chunk.strip()
        if chunk.isdigit():
            result.add(int(chunk))
    return result


@dataclass(frozen=True)
class Settings:
    bot_token: str
    gemini_api_key: str
    gemini_model: str
    admin_ids: set[int]
    database_url: str
    db_connect_args: dict
    reminder_hour: int
    reminder_minute: int
    port: int
    max_text_length: int = 1500
    rate_limit_per_minute: int = 8
    rate_limit_per_day: int = 60
    flashcard_session_size: int = 10


def load_settings() -> Settings:
    db_url, connect_args = _normalize_database_url(os.getenv("DATABASE_URL", ""))
    return Settings(
        bot_token=os.getenv("BOT_TOKEN", "").strip(),
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest").strip() or "gemini-flash-lite-latest",
        admin_ids=_parse_admin_ids(os.getenv("ADMIN_IDS", "")),
        database_url=db_url,
        db_connect_args=connect_args,
        reminder_hour=int(os.getenv("REMINDER_HOUR", "20")),
        reminder_minute=int(os.getenv("REMINDER_MINUTE", "0")),
        port=int(os.getenv("PORT", "8080")),
    )


settings = load_settings()
