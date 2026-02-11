from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Gerador de Aulas SENAC"
    data_dir: Path = Path("data")
    assets_dir: Path = Path("assets")
    generated_dir: Path = Path("generated")
    cache_dir: Path = Path("cache/images")
    logo_filename: str = "senac_logo.png"
    youtube_api_key: str | None = None
    logo_url: str = "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9b/Logotipo_do_SENAC.svg/512px-Logotipo_do_SENAC.svg.png"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
