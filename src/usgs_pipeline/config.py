from dotenv import load_dotenv
import os
from src.usgs_pipeline.exeption import ConfigError


class Config:
    def __init__(self):
        load_dotenv()
        self.usgs_url = os.getenv("USGS_URL")
        self.validate()

    def validate(self) -> None:
        if not self.usgs_url:
            raise ConfigError("USGS_URL is missing")

        if not self.usgs_url.startswith("https://earthquake.usgs.gov/"):
            raise ConfigError("Invalid USGS URL")
