import os
from pathlib import Path
from dotenv import load_dotenv

# Base project directory (mailmate_ai/)
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables from .env file in root directory
load_dotenv(dotenv_path=BASE_DIR / ".env")


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "MailMate AI")

    # OpenAI Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_CHAT_MODEL: str = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini").strip()
    OPENAI_WHISPER_MODEL: str = os.getenv("OPENAI_WHISPER_MODEL", "whisper-1").strip()
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "").strip()

    # Local Storage Paths
    DATABASE_PATH: Path = BASE_DIR / os.getenv("DATABASE_PATH", "data/mailmate.db")
    GOOGLE_CREDENTIALS_FILE: Path = BASE_DIR / os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json")
    GOOGLE_TOKEN_FILE: Path = BASE_DIR / os.getenv("GOOGLE_TOKEN_FILE", "token.json")

    # Gmail Least-Privilege Scopes (Drafts + Read Threads Only)
    GMAIL_SCOPES: list[str] = [
        "https://www.googleapis.com/auth/gmail.readonly",
        "https://www.googleapis.com/auth/gmail.compose",
    ]

    # Supported Email Tones
    AVAILABLE_TONES: list[str] = [
        "Professional",
        "Formal",
        "Friendly",
        "Polite",
        "Corporate",
    ]


settings = Settings()
