"""Combined algorithm using multiple strategies."""

from fonetic.domain.entities.phonetic_text import (
    PhoneticComparison,
    PhoneticComparisonResult,
    PhoneticText,
)
from fonetic.domain.value_objects.similarity_score import SimilarityScore
from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm
from fonetic.infrastructure.algorithms.jaro_winkler import JaroWinklerAlgorithm
from fonetic.infrastructure.algorithms.sequence_matcher import SequenceMatcherAlgorithm


class CombinedAlgorithm(BaseSimilarityAlgorithm):
    """Combined algorithm using the maximum of SequenceMatcher and Jaro-Winkler.

    Takes the best result from both algorithms for each comparison,
    providing a conservative approach that captures matches from either method.
    """

    def __init__(self) -> None:
        """Initialize with sub-algorithms."""
        self._sequence_matcher = SequenceMatcherAlgorithm()
        self._jaro_winkler = JaroWinklerAlgorithm()

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        return "combined"

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate combined similarity (max of both algorithms).

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Maximum similarity from both algorithms.
        """
        seq_score = self._sequence_matcher.calculate_raw(s1, s2)
        jw_score = self._jaro_winkler.calculate_raw(s1, s2)
        return max(seq_score, jw_score)

    def calculate_detailed(
        self, text_a: PhoneticText, text_b: PhoneticText
    ) -> PhoneticComparisonResult:
        """Calculate detailed comparison using both algorithms.

        Args:
            text_a: First phonetic text.
            text_b: Second phonetic text.

        Returns:
            Comparison result with maximum scores.
        """
        result_seq = self._sequence_matcher.calculate_detailed(text_a, text_b)
        result_jw = self._jaro_winkler.calculate_detailed(text_a, text_b)

        combined_comparisons: list[PhoneticComparison] = []

        for comp_seq, comp_jw in zip(
            result_seq.comparisons, result_jw.comparisons, strict=True
        ):
            combined_score = max(comp_seq.similarity, comp_jw.similarity)
            combined_comparisons.append(
                PhoneticComparison(
                    word_a=comp_seq.word_a,
                    word_b=comp_seq.word_b,
                    phonemes_a=comp_seq.phonemes_a,
                    phonemes_b=comp_seq.phonemes_b,
                    similarity=round(combined_score, 4),
                )
            )

        return PhoneticComparisonResult(comparisons=combined_comparisons)

    def calculate(self, text_a: PhoneticText, text_b: PhoneticText) -> SimilarityScore:
        """Calculate maximum combined similarity.

        Args:
            text_a: First phonetic text.
            text_b: Second phonetic text.

        Returns:
            Maximum similarity score.
        """
        result = self.calculate_detailed(text_a, text_b)
        return SimilarityScore(value=result.get_similarity())
