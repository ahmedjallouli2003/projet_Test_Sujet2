
import os

from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

PROJECT_ROOT = BASE_DIR.parent

SPRING_PROJECT = PROJECT_ROOT / "Smartorder"

REPORTS_DIR = PROJECT_ROOT / "reports"

GENERATED_TEST_DIR = (
    SPRING_PROJECT /
    "src/test/java/tn/enis/smartorder/generated"
)

PROMPTS_DIR = BASE_DIR / "prompts"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_BASE_URL = "https://api.groq.com/openai/v1"

LLM_MODEL = os.getenv(
    "LLM_MODEL",
    "openai/gpt-oss-120b"
)

LLM_REASONING_EFFORT = os.getenv(
    "LLM_REASONING_EFFORT",
    "medium"
)

REPORTS_DIR.mkdir(
    parents=True,
    exist_ok=True
)

GENERATED_TEST_DIR.mkdir(
    parents=True,
    exist_ok=True
)
# ==============================
# AUTOMATIC REPAIR CONFIGURATION
# ==============================

MAX_REPAIR_ATTEMPTS = int(
    os.getenv("MAX_REPAIR_ATTEMPTS", "3")
)

REPAIR_MODEL = os.getenv(
    "REPAIR_MODEL",
    LLM_MODEL
)

REPAIR_REASONING_EFFORT = os.getenv(
    "REPAIR_REASONING_EFFORT",
    "medium"
)

REPAIR_MAX_COMPLETION_TOKENS = int(
    os.getenv(
        "REPAIR_MAX_COMPLETION_TOKENS",
        "8192"
    )
)

REPAIR_RUNS_DIR = (
    PROJECT_ROOT / "experiments" / "repair_runs"
)

REPAIR_RUNS_DIR.mkdir(
    parents=True,
    exist_ok=True
)