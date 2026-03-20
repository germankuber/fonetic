"""Domain exceptions for Fonetic."""


class FoneticError(Exception):
    """Base exception for all Fonetic errors."""

    pass


class ValidationError(FoneticError):
    """Raised when validation fails."""

    pass


class InvalidSimilarityScoreError(ValidationError):
    """Raised when similarity score is out of bounds [0, 1]."""

    def __init__(self, value: float) -> None:
        super().__init__(f"Similarity score must be between 0 and 1, got {value}")
        self.value = value


class InvalidThresholdError(ValidationError):
    """Raised when threshold is invalid."""

    def __init__(self, value: float) -> None:
        super().__init__(f"Threshold must be between 0 and 1, got {value}")
        self.value = value


class AlgorithmNotFoundError(FoneticError):
    """Raised when requested algorithm doesn't exist."""

    def __init__(self, name: str, available: list[str] | None = None) -> None:
        msg = f"Algorithm '{name}' not found"
        if available:
            msg += f". Available: {available}"
        super().__init__(msg)
        self.name = name
        self.available = available


class PhoneticConversionError(FoneticError):
    """Raised when phonetic conversion fails."""

    def __init__(self, text: str, reason: str) -> None:
        super().__init__(f"Failed to convert '{text}': {reason}")
        self.text = text
        self.reason = reason


class CacheError(FoneticError):
    """Raised when cache operations fail."""

    pass


class RepositoryError(FoneticError):
    """Raised when repository operations fail."""

    pass


class ConfigurationError(FoneticError):
    """Raised when configuration is invalid."""

    pass
