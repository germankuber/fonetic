"""Domain protocols (interfaces)."""

from fonetic.domain.protocols.comparison_repository import (
    ComparisonRepository,
    ResultExporter,
)
from fonetic.domain.protocols.phonetic_cache import PhoneticCache
from fonetic.domain.protocols.phonetic_converter import PhoneticConverter
from fonetic.domain.protocols.similarity_algorithm import SimilarityAlgorithm
from fonetic.domain.protocols.text_processor import TextProcessor

__all__ = [
    "SimilarityAlgorithm",
    "PhoneticConverter",
    "PhoneticCache",
    "TextProcessor",
    "ComparisonRepository",
    "ResultExporter",
]
