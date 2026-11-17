import requests

from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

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

class USGSExtractor:
    def __init__(self):
        self.config = Config()
        self.logger = get_logger(__name__)
        self.usgs_url = self.config.usgs_url

        self.session = self.create_session()

        # Retry handling with exponential backoff

    def create_session(self) -> requests.Session:
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        session = requests.Session()

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)

        return session

    # Function to extract earthquake data from the USGS API

    except requests.exceptions.RequestException as e:
        raise ExtractionError(f"API request failed: {e}") from e

        params = {
            "format": "geojson",
            "starttime": start_time,
            "endtime": end_time,
            "minmagnitude": 4,
            "limit": limit,
            "offset": offset,
            "orderby": "time-asc",
        }

        if updated_after is not None:
            params["updatedafter"] = updated_after

        try:
            response = self.session.get(
                self.usgs_url,
                params=params,
                timeout=30,
            )

            response.raise_for_status()

            data = response.json()
            validate_response(data)

            self.logger.info(
                f"Extracted {len(data['features'])} records " f"at offset {offset}"
            )

            return data

        except requests.exceptions.RequestException as e:
            self.logger.error(f"API request failed: {e}")
            raise ExtractionError(f"API request failed: {e}") from e

        # Pagination handling to extract all records within the specified time range

    def extract_all_earthquakes(
        self,
        start_time: str,
        end_time: str,
        limit: int = 1000,
        updated_after: str | None = None,
    ) -> list:

        all_events = []
        offset = 1

        while True:
            data = self.extract_earthquakes(
                start_time=start_time,
                end_time=end_time,
                limit=limit,
                offset=offset,
                updated_after=updated_after,
            )

            events = data["features"]
            all_events.extend(events)

            if len(events) < limit:
                break

            offset += limit

        self.logger.info(f"Total extracted earthquake records: {len(all_events)}")

        return all_events

    def close(self) -> None:
        self.session.close()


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
