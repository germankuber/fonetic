"""Domain entities."""

from fonetic.domain.entities.algorithm_result import AlgorithmResults, ThresholdResultsGroup
from fonetic.domain.entities.comparison import (
    Comparison,
    ComparisonResult,
    ComparisonShouldBe,
)
from fonetic.domain.entities.phonetic_text import (
    PhoneticComparison,
    PhoneticComparisonResult,
    PhoneticResult,
    PhoneticText,
    PhoneticWord,
    ProcessedText,
    WordWithSyllables,
)

__all__ = [
    # Phonetic entities
    "WordWithSyllables",
    "ProcessedText",
    "PhoneticWord",
    "PhoneticText",
    "PhoneticResult",
    "PhoneticComparison",
    "PhoneticComparisonResult",
    # Comparison entities
    "ComparisonShouldBe",
    "Comparison",
    "ComparisonResult",
    # Algorithm result entities
    "ThresholdResultsGroup",
    "AlgorithmResults",
]
