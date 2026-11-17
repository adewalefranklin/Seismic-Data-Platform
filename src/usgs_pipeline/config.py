from dotenv import load_dotenv
import os
from src.usgs_pipeline.exeption import ConfigError


class Config:
    def __init__(self):
        load_dotenv()
        self.usgs_url = os.getenv("USGS_URL")
        self.aws_region = os.getenv("AWS_REGION")
        self.s3_bucket = os.getenv("S3_BUCKET")
        self.s3_prefix = os.getenv("S3_PREFIX")
        self.validate()
        self.validate_s3()

    def validate(self) -> None:
        if not self.usgs_url:
            raise ConfigError("USGS_URL is missing")

        if not self.usgs_url.startswith("https://earthquake.usgs.gov/"):
            raise ConfigError("Invalid USGS URL")

    def validate_s3(self) -> None:
        if not self.aws_region:
            raise ConfigError("AWS_REGION is missing")

        if not self.s3_bucket:
            raise ConfigError("S3_BUCKET is missing")

        if not self.s3_prefix:
            raise ConfigError("S3_PREFIX is missing")
