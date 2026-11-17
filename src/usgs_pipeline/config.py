from dotenv import load_dotenv
import os
from src.usgs_pipeline.exeption import ConfigError

load_dotenv()

USGS_URL = os.getenv("USGS_URL")


def validate(usgs_url: str) -> None:
    if not usgs_url:
        raise ConfigError("USGS_URL is missing")

    if not usgs_url.startswith("https://earthquake.usgs.gov/"):
        raise ConfigError("Invalid USGS URL")
