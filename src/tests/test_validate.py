import pytest

from src.usgs_pipeline.validate import validate_response
from src.usgs_pipeline.exceptions import ValidationError, ExtractionError


def test_valid_response():
    valid_data = {
        "features": [
            {
                "id": "earthquake_001",
                "properties": {"updated": 1760000000000}
            }
        ]
    }

    validate_response(valid_data)


def test_invalid_response_format():
    invalid_data = "not_a_dictionary"

    with pytest.raises(ValidationError):
        validate_response(invalid_data)


def test_missing_event_id():
    invalid_data = {
        "features": [
            {
                "id": "",
                "properties": {"updated": 1760000000000}
            }
        ]
    }

    with pytest.raises(ExtractionError):
        validate_response(invalid_data)

def test_invalid_timestamp():
    # Create an earthquake with updated = -100
    invalid_timestamp = {
        "features": [
            {
                "id": "earthquake_002",
                "properties": {"updated": -100}
            }
        ]
    }

    # Verify that validate_response raises ExtractionError
    with pytest.raises(ExtractionError):
        validate_response(invalid_timestamp)

def test_boolean_timestamp():
    # Create an earthquake with updated = True
    boolean_timestamp = {
        "features": [
            {
                "id": "earthquake_003",
                "properties": {"updated": True}
            }
        ]
    }

    # Verify that validate_response raises ExtractionError
    with pytest.raises(ExtractionError, match="Invalid update timestamp for event: earthquake_003"):
        validate_response(boolean_timestamp)

def test_invalid_features_type():
    invalid_data = {
        "features": "not_a_list"
    }

    with pytest.raises(ValidationError, match="Missing or invalid features list"):
        validate_response(invalid_data)

def test_missing_properties():

    invalid_data = {
        "features": [
            {
                "id": "earthquake_004",
                "properties": None
            }
        ]
    }

    with pytest.raises(ExtractionError, match="Missing properties for event: earthquake_004"):
        validate_response(invalid_data)

def test_invalid_earthquake_record():
    # Arrange
    invalid_data = {
        "features": [
            "not_a_dictionary"
        ]
    }

    # Act and assert
    with pytest.raises(ExtractionError, match="Invalid earthquake record"):
        validate_response(invalid_data)

def test_whitespace_event_id():
    invalid_data = {
        "features": [
            {
                "id": "   ",
                "properties": {"updated": 1760000000000}
            }
        ]
    }

    with pytest.raises(ExtractionError, match="Missing event ID"):
        validate_response(invalid_data)

def test_zero_updated_timestamp():
    invalid_data = {
        "features": [
            {
                "id": "earthquake_005",
                "properties": {"updated": 0}
            }
        ]
    }

    with pytest.raises(ExtractionError, match="Invalid update timestamp for event: earthquake_005"):
        validate_response(invalid_data)