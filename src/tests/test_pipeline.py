from src.usgs_pipeline.validate import validate_response


def test_validate_response_accepts_empty_features():
    payload = {"features": []}

    assert validate_response(payload) is None
