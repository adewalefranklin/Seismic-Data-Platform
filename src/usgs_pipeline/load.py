import json
from datetime import datetime, timezone

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from src.usgs_pipeline.config import Config
from src.usgs_pipeline.logger import get_logger
from src.usgs_pipeline.exceptions import LoadingError


class S3Loader:
    def __init__(self):
        self.config = Config()
        self.config.validate_s3()

        self.logger = get_logger(__name__)

        self.s3 = boto3.client(
            "s3",
            region_name=self.config.aws_region,
        )

    def load_to_s3(self, data: dict) -> str:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

        key = f"{self.config.s3_prefix.strip('/')}/" f"earthquakes_{timestamp}.json"

        try:
            self.s3.put_object(
                Bucket=self.config.s3_bucket,
                Key=key,
                Body=json.dumps(data).encode("utf-8"),
                ContentType="application/json",
            )

            self.logger.info(f"Uploaded data to " f"s3://{self.config.s3_bucket}/{key}")

            return key

        except (BotoCoreError, ClientError) as e:
            self.logger.error(f"S3 upload failed: {e}")

            raise LoadingError(f"S3 upload failed: {e}") from e
