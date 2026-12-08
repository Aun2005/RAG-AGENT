
import os
from pathlib import Path
from dotenv import load_dotenv


# Project root: D:\RAG AGENT
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Load the existing .env file
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE)


class Settings:

    PROJECT_NAME = "Advanced RAG Agent API"
    VERSION = "1.0.0"

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    FIREBASE_SERVICE_ACCOUNT_PATH = os.getenv(
        "FIREBASE_SERVICE_ACCOUNT_PATH"
    )

    MODEL_NAME = "gemini-2.5-flash"


settings = Settings()
