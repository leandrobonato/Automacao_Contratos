"""Configurações da aplicação, carregadas de variáveis de ambiente (.env)."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def _as_bool(value: str) -> bool:
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    templates_dir: Path = BASE_DIR / "templates"
    data_dir: Path = BASE_DIR / "data"
    output_dir: Path = BASE_DIR / os.getenv("OUTPUT_DIR", "output")

    signature_api_url: str = os.getenv("SIGNATURE_API_URL", "")
    signature_api_token: str = os.getenv("SIGNATURE_API_TOKEN", "")
    mock_signature_api: bool = _as_bool(os.getenv("MOCK_SIGNATURE_API", "true"))


settings = Settings()
settings.output_dir.mkdir(parents=True, exist_ok=True)
