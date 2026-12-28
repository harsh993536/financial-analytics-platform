
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine

# Project root ka .env locate karo
BASE_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE, override=True)

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        f"DATABASE_URL not found. Expected .env at: {ENV_FILE}"
    )

engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True
)
