import json
from datetime import datetime, timedelta, timezone

import boto3
from botocore.exceptions import ClientError

from src.usgs_pipeline.config import Config

# stateful incremental ingestion pipeline.


class WatermarkManager:
    def __init__(self):
        self.config = Config()
        self.config.validate_s3()

        self.s3 = boto3.client(
            "s3",
            region_name=self.config.aws_region,
        )

        self.key = "usgs/checkpoints/watermark.json"

    def read(self) -> datetime | None:
        try:
            response = self.s3.get_object(
                Bucket=self.config.s3_bucket,
                Key=self.key,
            )

            data = json.loads(response["Body"].read())
            watermark = datetime.fromisoformat(data["watermark"])

            if watermark.tzinfo is None:
                raise ValueError("Watermark must contain a timezone")

            return watermark.astimezone(timezone.utc)

        except ClientError as e:
            code = e.response["Error"]["Code"]

            if code in ("NoSuchKey", "404"):
                return None

            raise

    def save(self, watermark: datetime) -> None:
        if watermark.tzinfo is None:
            raise ValueError("Watermark must contain a timezone")

        payload = {"watermark": watermark.astimezone(timezone.utc).isoformat()}

        self.s3.put_object(
            Bucket=self.config.s3_bucket,
            Key=self.key,
            Body=json.dumps(payload).encode("utf-8"),
            ContentType="application/json",
        )

    def get_updated_after(
        self,
        overlap_minutes: int = 30,
    ) -> str | None:
        watermark = self.read()

        if watermark is None:
            return None

        updated_after = watermark - timedelta(minutes=overlap_minutes)

        return updated_after.isoformat()
