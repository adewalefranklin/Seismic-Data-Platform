import pytest
from unittest.mock import MagicMock, patch
from botocore.exceptions import ClientError
import json
from io import BytesIO

from datetime import datetime, timezone

from src.usgs_pipeline.watermark import WatermarkManager


@pytest.fixture
def test_config(monkeypatch):
    monkeypatch.setenv(
        "USGS_URL",
        "https://earthquake.usgs.gov/fdsnws/event/1/query",
    )
    monkeypatch.setenv("AWS_REGION", "us-east-1")
    monkeypatch.setenv("S3_BUCKET", "usgs-test-bucket")
    monkeypatch.setenv("S3_PREFIX", "test/raw/")


def test_read_missing_watermark(test_config):
    # Arrange
    mock_s3 = MagicMock()

    mock_s3.get_object.side_effect = ClientError(
        error_response={
            "Error": {
                "Code": "NoSuchKey",
                "Message": "The specified key does not exist",
            }
        },
        operation_name="GetObject",
    )

    with patch(
        "src.usgs_pipeline.watermark.boto3.client",
        return_value=mock_s3,
    ):
        manager = WatermarkManager()

    # Act
    result = manager.read()

    # Assert
    assert result is None

    mock_s3.get_object.assert_called_once_with(
        Bucket="usgs-test-bucket",
        Key="usgs/checkpoints/watermark.json",
    )


def test_read_existing_watermark(test_config):
    # Arrange
    mock_s3 = MagicMock()

    watermark_data = {"watermark": "2026-12-01T12:00:00+00:00"}
    mock_s3.get_object.return_value = {
        "Body": BytesIO(json.dumps(watermark_data).encode("utf-8"))
    }

    with patch(
        "src.usgs_pipeline.watermark.boto3.client",
        return_value=mock_s3,
    ):
        manager = WatermarkManager()

    # Act
    result = manager.read()

    # Assert
    assert result == datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    mock_s3.get_object.assert_called_once_with(
        Bucket="usgs-test-bucket",
        Key="usgs/checkpoints/watermark.json",
    )


def test_get_updated_after_overlap(test_config):
    # Arrange
    mock_s3 = MagicMock()

    watermark_data = {"watermark": "2026-12-01T12:00:00+00:00"}
    mock_s3.get_object.return_value = {
        "Body": BytesIO(json.dumps(watermark_data).encode("utf-8"))
    }

    with patch(
        "src.usgs_pipeline.watermark.boto3.client",
        return_value=mock_s3,
    ):
        manager = WatermarkManager()

    # Act
    result = manager.get_updated_after(overlap_minutes=30)

    # Assert
    expected_time = datetime(2026, 12, 1, 11, 30, tzinfo=timezone.utc)
    assert result == expected_time.isoformat()

    mock_s3.get_object.assert_called_once_with(
        Bucket="usgs-test-bucket",
        Key="usgs/checkpoints/watermark.json",
    )


def test_save_watermark_success(test_config):
    # Arrange
    mock_s3 = MagicMock()

    with patch(
        "src.usgs_pipeline.watermark.boto3.client",
        return_value=mock_s3,
    ):
        manager = WatermarkManager()

    watermark_to_save = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    # Act
    manager.save(watermark_to_save)

    # Assert
    expected_payload = {"watermark": "2026-12-01T12:00:00+00:00"}
    mock_s3.put_object.assert_called_once_with(
        Bucket="usgs-test-bucket",
        Key="usgs/checkpoints/watermark.json",
        Body=json.dumps(expected_payload).encode("utf-8"),
        ContentType="application/json",
    )


def test_save_watermark_failure(test_config):
    # Arrange
    mock_s3 = MagicMock()

    mock_s3.put_object.side_effect = ClientError(
        error_response={
            "Error": {
                "Code": "AccessDenied",
                "Message": "Access Denied",
            }
        },
        operation_name="PutObject",
    )

    with patch(
        "src.usgs_pipeline.watermark.boto3.client",
        return_value=mock_s3,
    ):
        manager = WatermarkManager()

    watermark_to_save = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    # Act and Assert
    with pytest.raises(ClientError):
        manager.save(watermark_to_save)

    mock_s3.put_object.assert_called_once()
