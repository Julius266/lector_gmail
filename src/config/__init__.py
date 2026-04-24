from pathlib import Path
from dotenv import load_dotenv
import os

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT_DIR / ".env")


class Config:
    GMAIL_CLIENT_SECRET_FILE = os.getenv("GMAIL_CLIENT_SECRET_FILE", "credentials.json")
    GMAIL_TOKEN_FILE = os.getenv("GMAIL_TOKEN_FILE", "token.json")
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
    
    SCHEDULE_HOUR = int(os.getenv("SCHEDULE_HOUR", 8))
    SCHEDULE_MINUTE = int(os.getenv("SCHEDULE_MINUTE", 0))
    MAX_EMAILS_TO_PROCESS = int(os.getenv("MAX_EMAILS_TO_PROCESS", 10))
    GMAIL_HOURS_BACK = int(os.getenv("GMAIL_HOURS_BACK", 24))

    @classmethod
    def validate(cls):
        missing = []
        if not cls.OPENAI_API_KEY:
            missing.append("OPENAI_API_KEY")
        if not cls.TELEGRAM_BOT_TOKEN:
            missing.append("TELEGRAM_BOT_TOKEN")
        if not cls.TELEGRAM_CHAT_ID:
            missing.append("TELEGRAM_CHAT_ID")
        if missing:
            raise ValueError(f"Missing required env vars: {', '.join(missing)}")

        if cls.SCHEDULE_HOUR < 0 or cls.SCHEDULE_HOUR > 23:
            raise ValueError("SCHEDULE_HOUR must be between 0 and 23")

        if cls.SCHEDULE_MINUTE < 0 or cls.SCHEDULE_MINUTE > 59:
            raise ValueError("SCHEDULE_MINUTE must be between 0 and 59")

        if cls.MAX_EMAILS_TO_PROCESS <= 0:
            raise ValueError("MAX_EMAILS_TO_PROCESS must be greater than 0")

        if cls.GMAIL_HOURS_BACK <= 0:
            raise ValueError("GMAIL_HOURS_BACK must be greater than 0")

        valid_levels = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "NOTSET"}
        if cls.LOG_LEVEL not in valid_levels:
            raise ValueError(
                "LOG_LEVEL must be one of: CRITICAL, ERROR, WARNING, INFO, DEBUG, NOTSET"
            )

        return True