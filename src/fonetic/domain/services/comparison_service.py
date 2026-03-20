"""Comparison service - core domain logic."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from fonetic.domain.entities.comparison import (
    Comparison,
    ComparisonResult,
    ComparisonShouldBe,
)
from fonetic.domain.entities.phonetic_text import PhoneticText
from fonetic.domain.value_objects.similarity_score import SimilarityScore

if TYPE_CHECKING:
    from fonetic.domain.protocols.similarity_algorithm import SimilarityAlgorithm

logger = logging.getLogger(__name__)


class ComparisonService:
    """Domain service for comparing phonetic texts.

    This service contains the core comparison logic using similarity algorithms.
    """

    def __init__(self, default_algorithm: SimilarityAlgorithm) -> None:
        """Initialize with a default algorithm.

        Args:
            default_algorithm: The default algorithm to use for comparisons.
        """
        self._default_algorithm = default_algorithm

    def compare(
        self,
        text_a: PhoneticText,
        text_b: PhoneticText,
        threshold: float,
        algorithm: SimilarityAlgorithm | None = None,
    ) -> tuple[SimilarityScore, bool]:
        """Compare two phonetic texts.

        Args:
            text_a: First phonetic text.
            text_b: Second phonetic text.
            threshold: Similarity threshold for matching.
            algorithm: Algorithm to use (defaults to configured default).

        Returns:
            Tuple of (similarity_score, is_match).
        """
        algo = algorithm or self._default_algorithm
        similarity = algo.calculate(text_a, text_b)
        is_match = similarity.meets_threshold(threshold)

        logger.debug(
            "Compared texts: similarity=%.3f, threshold=%.3f, match=%s",
            similarity.value,
            threshold,
            is_match,
        )

        return similarity, is_match

    def compare_with_result(
        self,
        comparison: Comparison,
        threshold: float,
        algorithm: SimilarityAlgorithm | None = None,
    ) -> ComparisonResult:
        """Compare two brands and create a ComparisonResult.

        Args:
            comparison: The comparison to evaluate.
            threshold: Similarity threshold.
            algorithm: Algorithm to use.

        Returns:
            A ComparisonResult with all metrics.
        """
        algo = algorithm or self._default_algorithm
        similarity = algo.calculate(
            comparison.brand_1.phonetic,
            comparison.brand_2.phonetic,
        )

        return ComparisonResult(
            comparison=comparison,
            threshold=threshold,
            similarity=similarity.value,
            should_be=comparison.comparison_should_be,
        )

    def batch_compare(
        self,
        comparisons: list[Comparison],
        threshold: float,
        algorithm: SimilarityAlgorithm | None = None,
    ) -> list[ComparisonResult]:
        """Compare multiple brand pairs.

        Args:
            comparisons: List of comparisons to evaluate.
            threshold: Similarity threshold.
            algorithm: Algorithm to use.

        Returns:
            List of ComparisonResults.
        """
        return [
            self.compare_with_result(comp, threshold, algorithm) for comp in comparisons
        ]

    def filter_matches(
        self, results: list[ComparisonResult], is_match: bool = True
    ) -> list[ComparisonResult]:
        """Filter results by match status."""
        return [r for r in results if r.is_match == is_match]

    def filter_by_expected(
        self, results: list[ComparisonResult], should_be: ComparisonShouldBe
    ) -> list[ComparisonResult]:
        """Filter results by expected outcome."""
        return [r for r in results if r.should_be == should_be]

    def get_false_positives(self, results: list[ComparisonResult]) -> list[ComparisonResult]:
        """Get all false positives (NEGATIVE that matched)."""
        return [r for r in results if r.is_false_positive]

    def get_false_negatives(self, results: list[ComparisonResult]) -> list[ComparisonResult]:
        """Get all false negatives (POSITIVE that didn't match)."""
        return [r for r in results if r.is_false_negative]

    def calculate_accuracy(self, results: list[ComparisonResult]) -> float:
        """Calculate accuracy percentage."""
        if not results:
            return 0.0
        correct = sum(1 for r in results if r.is_correct)
        return (correct / len(results)) * 100
