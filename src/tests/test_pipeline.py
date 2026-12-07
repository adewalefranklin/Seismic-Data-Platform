import pytest

from src.usgs_pipeline.validate import validate_response
from src.usgs_pipeline.exceptions import ExtractionError, LoadingError, PipelineError


def test_validate_response_accepts_empty_features():
    payload = {"features": []}

    assert validate_response(payload) is None


from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from src.usgs_pipeline.pipeline import USGSPipeline


def test_pipeline_success():
    # Arrange: Create mocked pipeline components
    mock_extractor = MagicMock()
    mock_loader = MagicMock()
    mock_watermark = MagicMock()

    mock_watermark.read.return_value = None
    mock_watermark.get_updated_after.return_value = None

    mock_extractor.extract_all_earthquakes.return_value = [
        {
            "id": "earthquake_001",
            "properties": {"updated": 1760000000000},
        }
    ]

    mock_loader.load_to_s3.return_value = "usgs/raw/earthquakes_test.json"

    # Replace the real components before creating the pipeline
    with (
        patch(
            "src.usgs_pipeline.pipeline.USGSExtractor",
            return_value=mock_extractor,
        ),
        patch(
            "src.usgs_pipeline.pipeline.S3Loader",
            return_value=mock_loader,
        ),
        patch(
            "src.usgs_pipeline.pipeline.WatermarkManager",
            return_value=mock_watermark,
        ),
    ):
        pipeline = USGSPipeline()

    # Act
    result = pipeline.run(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
    )

    # Assert
    assert result == "usgs/raw/earthquakes_test.json"

    mock_extractor.extract_all_earthquakes.assert_called_once_with(
        start_time="2023-01-01T00:00:00",
        end_time="2023-01-02T00:00:00",
        limit=1000,
        updated_after=None,
    )

    mock_loader.load_to_s3.assert_called_once()

    expected_watermark = datetime.fromtimestamp(
        1760000000000 / 1000,
        tz=timezone.utc,
    )

    mock_watermark.save.assert_called_once_with(expected_watermark)

    mock_extractor.close.assert_called_once()


def test_pipeline_extraction_failure():
    mock_extractor = MagicMock()
    mock_loader = MagicMock()
    mock_watermark = MagicMock()

    mock_watermark.read.return_value = None
    mock_watermark.get_updated_after.return_value = None

    mock_extractor.extract_all_earthquakes.side_effect = ExtractionError(
        "API request failed"
    )

    with (
        patch("src.usgs_pipeline.pipeline.USGSExtractor", return_value=mock_extractor),
        patch("src.usgs_pipeline.pipeline.S3Loader", return_value=mock_loader),
        patch(
            "src.usgs_pipeline.pipeline.WatermarkManager",
            return_value=mock_watermark,
        ),
    ):
        pipeline = USGSPipeline()

    with pytest.raises(PipelineError, match="USGS pipeline failed"):
        pipeline.run(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
        )

    mock_loader.load_to_s3.assert_not_called()
    mock_watermark.save.assert_not_called()
    mock_extractor.close.assert_called_once()


def test_pipeline_upload_failure():
    mock_extractor = MagicMock()
    mock_loader = MagicMock()
    mock_watermark = MagicMock()

    mock_watermark.read.return_value = None
    mock_watermark.get_updated_after.return_value = None

    mock_extractor.extract_all_earthquakes.return_value = [
        {
            "id": "earthquake_001",
            "properties": {"updated": 1760000000000},
        }
    ]
    mock_loader.load_to_s3.side_effect = LoadingError("S3 upload failed")

    with (
        patch("src.usgs_pipeline.pipeline.USGSExtractor", return_value=mock_extractor),
        patch("src.usgs_pipeline.pipeline.S3Loader", return_value=mock_loader),
        patch(
            "src.usgs_pipeline.pipeline.WatermarkManager",
            return_value=mock_watermark,
        ),
    ):
        pipeline = USGSPipeline()

    with pytest.raises(PipelineError, match="USGS pipeline failed"):
        pipeline.run(
            start_time="2023-01-01T00:00:00",
            end_time="2023-01-02T00:00:00",
        )

    mock_watermark.save.assert_not_called()
    mock_extractor.close.assert_called_once()
