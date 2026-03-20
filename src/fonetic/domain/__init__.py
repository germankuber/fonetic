"""Domain layer - Core business logic."""

from fonetic.domain.exceptions import (
    AlgorithmNotFoundError,
    CacheError,
    ConfigurationError,
    FoneticError,
    InvalidSimilarityScoreError,
    InvalidThresholdError,
    PhoneticConversionError,
    RepositoryError,
    ValidationError,
)

__all__ = [
    "FoneticError",
    "ValidationError",
    "InvalidSimilarityScoreError",
    "InvalidThresholdError",
    "AlgorithmNotFoundError",
    "PhoneticConversionError",
    "CacheError",
    "RepositoryError",
    "ConfigurationError",
]
