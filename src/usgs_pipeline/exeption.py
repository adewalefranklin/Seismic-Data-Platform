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
