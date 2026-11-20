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

    def run(self, start_time: str, end_time: str) -> str:
        run_started_at = datetime.now(timezone.utc)

        try:
            logger.info("Starting USGS pipeline")

            updated_after = self.watermark.get_updated_after()

            logger.info(f"Updated after: {updated_after}")

            events = self.extractor.extract_all_earthquakes(
                start_time=start_time,
                end_time=end_time,
                limit=1000,
                updated_after=updated_after,
            )

            payload = {
                "features": events,
                "record_count": len(events),
                "extracted_at": run_started_at.isoformat(),
                "updated_after": updated_after,
            }

            # First persist data successfully
            s3_key = self.loader.load_to_s3(payload)

            # Only then advance the checkpoint
            self.watermark.save(run_started_at)

            logger.info(f"Pipeline completed: {len(events)} records")

            return s3_key

        except Exception:
            logger.exception("USGS pipeline failed")
            raise PipelineError("USGS pipeline failed") from None

        finally:
            self.extractor.close()
