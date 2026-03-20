"""Similarity algorithm protocol."""

from typing import Protocol, runtime_checkable

from fonetic.domain.entities.phonetic_text import PhoneticComparisonResult, PhoneticText
from fonetic.domain.value_objects.similarity_score import SimilarityScore


@runtime_checkable
class SimilarityAlgorithm(Protocol):
    """Protocol for similarity algorithms.

    Implementations must provide a name property and calculate methods
    for comparing phonetic texts.
    """

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        ...

    def calculate(self, text_a: PhoneticText, text_b: PhoneticText) -> SimilarityScore:
        """Calculate similarity between two phonetic texts.

        Returns the maximum similarity found among all word pair comparisons.
        """
        ...

    def calculate_detailed(
        self, text_a: PhoneticText, text_b: PhoneticText
    ) -> PhoneticComparisonResult:
        """Calculate similarity with detailed word-by-word comparisons."""
        ...

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate raw similarity between two strings."""
        ...
