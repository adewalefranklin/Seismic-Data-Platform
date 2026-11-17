
import requests
from src.usgs_pipeline.config import Config
from src.usgs_pipeline.logger import get_logger
from src.usgs_pipeline.exeption import ExtractionError
from src.usgs_pipeline.validate import validate_response

logger = get_logger(__name__)

config = Config()
USGS_URL = config.usgs_url

def extract_earthquakes(
    start_time: str,
    end_time: str,
    limit: int = 100,
    offset: int = 1,
) -> dict:
    params = {
        "format": "geojson",
        "starttime": start_time,
        "endtime": end_time,
        "minmagnitude": 4,
        "limit": limit,
        "offset": offset,
    }

    try:
        response = requests.get(
            USGS_URL,
            params=params,
            timeout=30,
        )

        response.raise_for_status()

        data = response.json()

        validate_response(data)  # Validation happens HERE

        return data

    except requests.exceptions.RequestException as e:
        raise ExtractionError(
            f"API request failed: {e}"
        ) from e


def extract_all_earthquakes(
    start_time: str,
    end_time: str,
    limit: int = 10,
) -> list:
    all_events = []
    offset = 1

    while True:
        data = extract_earthquakes(
            start_time=start_time,
            end_time=end_time,
            limit=limit,
            offset=offset,
        )

        events = data["features"]
        all_events.extend(events)

        print(f"Offset: {offset}, Records: {len(events)}")

        if len(events) < limit:
            break

        offset += limit

    return all_events


if __name__ == "__main__":
    page_1 = extract_earthquakes(
        "2024-01-01",
        "2024-01-02",
        limit=10,
        offset=1,
    )

    page_2 = extract_earthquakes(
        "2024-01-01",
        "2024-01-02",
        limit=10,
        offset=11,
    )

    ids_1 = {event["id"] for event in page_1["features"]}
    ids_2 = {event["id"] for event in page_2["features"]}

    print("Page 1 records:", len(ids_1))
    print("Page 2 records:", len(ids_2))
    print("Overlapping IDs:", ids_1 & ids_2)