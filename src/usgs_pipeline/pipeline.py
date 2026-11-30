
from datetime import datetime, timezone

from src.usgs_pipeline.extract import USGSExtractor
from src.usgs_pipeline.load import S3Loader
from src.usgs_pipeline.watermark import WatermarkManager
from src.usgs_pipeline.logger import get_logger
from src.usgs_pipeline.exceptions import PipelineError

logger = get_logger(__name__)


class USGSPipeline:
    def __init__(self):
        self.extractor = USGSExtractor()
        self.loader = S3Loader()
        self.watermark = WatermarkManager()

    def run(self, start_time: str, end_time: str) -> str | None:
        run_started_at = datetime.now(timezone.utc)

        try:
            logger.info("Starting USGS pipeline")

            # 1. Read the previous checkpoint
            previous_watermark = self.watermark.read()
            updated_after = self.watermark.get_updated_after()

            logger.info(f"Updated after: {updated_after}")

            # 2. Extract earthquake observations
            events = self.extractor.extract_all_earthquakes(
                start_time=start_time,
                end_time=end_time,
                limit=1000,
                updated_after=updated_after,
            )

            # 3. Handle empty extraction results
            if not events:
                logger.info("No new or updated earthquakes found")
                return None

            # 4. Calculate the latest source-update timestamp
            latest_updated = max(
                event["properties"]["updated"]
                for event in events
            )

            new_watermark = datetime.fromtimestamp(
                latest_updated / 1000,
                tz=timezone.utc,
            )

            # Never move the checkpoint backwards
            if previous_watermark is not None:
                new_watermark = max(
                    previous_watermark,
                    new_watermark,
                )

            # 5. Prepare the S3 payload
            payload = {
                "type": "FeatureCollection",
                "features": events,
                "record_count": len(events),
                "extracted_at": run_started_at.isoformat(),
                "updated_after": updated_after,
            }

            # 6. Persist observations before advancing state
            s3_key = self.loader.load_to_s3(payload)

            # 7. Save the checkpoint only after successful upload
            if (
                previous_watermark is None
                or new_watermark > previous_watermark
            ):
                self.watermark.save(new_watermark)

            logger.info(
                f"Pipeline completed: {len(events)} records"
            )

            return s3_key

        except Exception as e:
            logger.exception("USGS pipeline failed")
            raise PipelineError("USGS pipeline failed") from e

        finally:
            self.extractor.close()
