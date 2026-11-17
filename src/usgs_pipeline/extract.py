import requests

USGS_URL = "https://earthquake.usgs.gov/fdsnws/event/1/query"


def extract_earthquakes(start_time: str, end_time: str) -> dict:
    params = {
        "format": "geojson",
        "starttime": start_time,
        "endtime": end_time,
        "minmagnitude": 4,
        "limit": 100,
    }

    response = requests.get(
        USGS_URL,
        params=params,
        timeout=30,
    )
    response.raise_for_status()

    return response.json()


if __name__ == "__main__":
    data = extract_earthquakes(
        "2024-01-01",
        "2024-01-02",
    )

    print("Extracted records:", len(data["features"]))
    print("Metadata:", data["metadata"])
