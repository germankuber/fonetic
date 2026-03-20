"""Base algorithm class implementing the Strategy pattern."""

from abc import ABC, abstractmethod

from fonetic.domain.entities.phonetic_text import (
    PhoneticComparison,
    PhoneticComparisonResult,
    PhoneticText,
)
from fonetic.domain.value_objects.similarity_score import SimilarityScore


class BaseSimilarityAlgorithm(ABC):
    """Abstract base class for similarity algorithms.

    Implements the common logic for comparing phonetic texts while
    delegating the actual similarity calculation to subclasses.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Algorithm identifier."""
        pass

    @abstractmethod
    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate raw similarity between two strings.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Similarity score between 0 and 1.
        """
        pass

    def calculate(self, text_a: PhoneticText, text_b: PhoneticText) -> SimilarityScore:
        """Calculate maximum similarity between two phonetic texts.

        Compares all word pairs and returns the highest similarity found.

        Args:
            text_a: First phonetic text.
            text_b: Second phonetic text.

        Returns:
            The maximum similarity score.
        """
        max_similarity = 0.0

        for word_a in text_a.phonetic_words:
            phonemes_a = word_a.phonetic_string()
            for word_b in text_b.phonetic_words:
                phonemes_b = word_b.phonetic_string()
                similarity = self.calculate_raw(phonemes_a, phonemes_b)
                max_similarity = max(max_similarity, similarity)

        return SimilarityScore(value=max_similarity)

    def calculate_detailed(
        self, text_a: PhoneticText, text_b: PhoneticText
    ) -> PhoneticComparisonResult:
        """Calculate similarity with detailed word-by-word comparisons.

        Args:
            text_a: First phonetic text.
            text_b: Second phonetic text.

        Returns:
            Detailed comparison result with all word pairs.
        """
        comparisons: list[PhoneticComparison] = []

        for word_a in text_a.phonetic_words:
            phonemes_a = word_a.phonetic_string()
            for word_b in text_b.phonetic_words:
                phonemes_b = word_b.phonetic_string()
                score = self.calculate_raw(phonemes_a, phonemes_b)

                comparisons.append(
                    PhoneticComparison(
                        word_a=word_a.word,
                        word_b=word_b.word,
                        phonemes_a=phonemes_a,
                        phonemes_b=phonemes_b,
                        similarity=round(score, 4),
                    )
                )

        return PhoneticComparisonResult(comparisons=comparisons)
