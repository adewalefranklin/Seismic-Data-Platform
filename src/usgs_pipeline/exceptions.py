class PipelineError(Exception):
    """Base class for exceptions in this module."""

    pass


class ExtractionError(PipelineError):
    """Exception raised for errors in the extraction process."""

    pass


class LoadingError(PipelineError):
    """Exception raised for errors in the loading process."""

    pass


class ConfigError(PipelineError):
    """Exception raised for errors in the configuration."""

    pass


class ValidationError(PipelineError):
    """Exception raised for validation errors."""

    pass


class WatermarkError(PipelineError):
    """Exception raised for errors related to watermarking."""

    pass
