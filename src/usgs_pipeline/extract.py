import requests

from requests.adapters import (
    HTTPAdapter,
)  # this is used to create a custom HTTP adapter for the requests session
from urllib3.util.retry import (
    Retry,
)  # this is used to implement a retry strategy for the requests session

from src.usgs_pipeline.config import Config
from src.usgs_pipeline.logger import get_logger
from src.usgs_pipeline.exceptions import ExtractionError
from src.usgs_pipeline.validate import validate_response


class USGSExtractor:
    def __init__(self):
        self.config = Config() 
        self.logger = get_logger(__name__)
        self.usgs_url = self.config.usgs_url

        self.session = self.create_session()

        # Retry handling with exponential backoff

    def create_session(
        self,
    ) -> requests.Session:  # Create a requests session with retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,  # This ensures that the wait time between retries increases exponentially (0s, 2s, 4s, etc.)
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )

        session = requests.Session()

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("https://", adapter)

        return session

    # Function to extract earthquake data from the USGS API

    def extract_earthquakes(
        self,
        start_time: str,
        end_time: str,
        limit: int,
        offset: int,
        updated_after: str | None = None,
    ) -> dict:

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


# if __name__ == "__main__":
#     extractor = USGSExtractor()

#     try:
#         events = extractor.extract_all_earthquakes(
#             start_time="2024-01-01",
#             end_time="2024-02-01",
#             limit=1000,
#             updated_after="2024-01-15T00:00:00",
#         )

#         print("Total records:", len(events))
#         print("Unique IDs:", len({event["id"] for event in events}))

#     finally:
#         extractor.close()
