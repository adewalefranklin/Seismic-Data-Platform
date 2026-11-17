from datetime import datetime, timedelta, timezone

from src.usgs_pipeline.pipeline import USGSPipeline


def main() -> None:
    now = datetime.now(timezone.utc)

    start_time = (now - timedelta(days=30)).isoformat()
    end_time = now.isoformat()

    pipeline = USGSPipeline()

    s3_key = pipeline.run(
        start_time=start_time,
        end_time=end_time,
    )

    print(f"Successfully uploaded: {s3_key}")


if __name__ == "__main__":
    main()
