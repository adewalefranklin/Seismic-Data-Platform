import json
import pytest

from unittest.mock import MagicMock, patch

from src.usgs_pipeline.load import S3Loader
from src.usgs_pipeline.exceptions import LoadingError
from botocore.exceptions import ClientError


@pytest.fixture
def test_config(monkeypatch):
    monkeypatch.setenv(
        "USGS_URL",
        "https://earthquake.usgs.gov/fdsnws/event/1/query",
    )
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "usgs-test-bucket")
    monkeypatch.setenv("S3_PREFIX", "test/raw/")


def test_load_to_s3_success(test_config):
    # Arrange
    mock_s3_client = MagicMock()

    data = {
        "features": [
            {
                "id": "earthquake_001",
                "properties": {"updated": 1760000000000},
            }
        ]
    }

    with patch(
        "src.usgs_pipeline.load.boto3.client",
        return_value=mock_s3_client,
    ):
        loader = S3Loader()

        # Act
        returned_key = loader.load_to_s3(data)

    # Assert: Verify the generated key
    assert returned_key.startswith("test/raw/earthquakes_")
    assert returned_key.endswith(".json")

    # Assert: Verify the actual upload arguments
    mock_s3_client.put_object.assert_called_once_with(
        Bucket="usgs-test-bucket",
        Key=returned_key,
        Body=json.dumps(data).encode("utf-8"),
        ContentType="application/json",
    )


def test_load_to_s3_failure(test_config):
    # Arrange
    mock_s3_client = MagicMock()
    mock_s3_client.put_object.side_effect = ClientError(
        error_response={
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access Denied",
            }
        },
        operation_name="PutObject",
    )

    data = {
        "features": [
            {
                "id": "earthquake_001",
                "properties": {"updated": 1760000000000},
            }
        ]
    }

    with patch(
        "src.usgs_pipeline.load.boto3.client",
        return_value=mock_s3_client,
    ):
        loader = S3Loader()

        # Act & Assert: Verify that an exception is raised during upload
        with pytest.raises(LoadingError, match="S3 upload failed"):
            loader.load_to_s3(data)

    mock_s3_client.put_object.assert_called_once()
