
import requests

from src.usgs_pipeline.config import Config
from src.usgs_pipeline.logger import get_logger
from src.usgs_pipeline.exeption import ExtractionError

logger = get_logger(__name__)

config = Config()
USGS_URL = config.usgs_url


def extract_earthquakes(start_time: str, end_time: str) -> dict:
    logger.info(
        f"Extracting earthquakes from {start_time} to {end_time}"
    )

    params = {
        "format": "geojson",
        "starttime": start_time,
        "endtime": end_time,
        "minmagnitude": 4,
        "limit": 100,
    }

    try:
        response = requests.get(
            USGS_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

    except requests.exceptions.RequestException as e:
        logger.error(f"Error extracting earthquakes: {e}")

        raise ExtractionError(
            f"Error extracting earthquakes: {e}"
        ) from e

    return data


# if __name__ == "__main__":
#     data = extract_earthquakes(
#         "2024-01-01",
#         "2024-01-02",
#     )

#     print("Extracted records:", len(data["features"]))
#     print("Metadata:", data["metadata"])
