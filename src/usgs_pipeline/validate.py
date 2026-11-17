
from src.usgs_pipeline.exeption import ExtractionError


def validate_response(data: dict) -> None:
    """Validate the structure and essential fields of a USGS response."""

    if not isinstance(data, dict):
        raise ExtractionError("Invalid response format")

    features = data.get("features")

    if not isinstance(features, list):
        raise ExtractionError("Missing or invalid features list")

    for event in features:
        if not isinstance(event, dict):
            raise ExtractionError("Invalid earthquake record")

        event_id = event.get("id")
        properties = event.get("properties")

        if not isinstance(event_id, str) or not event_id.strip():
            raise ExtractionError("Missing event ID")

        if not isinstance(properties, dict):
            raise ExtractionError(
                f"Missing properties for event: {event_id}"
            )

        updated = properties.get("updated")

        if (
            not isinstance(updated, int)
            or isinstance(updated, bool)
            or updated <= 0
        ):
            raise ExtractionError(
                f"Invalid update timestamp for event: {event_id}"
            )
