"""Threshold analyzer service."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import TYPE_CHECKING

from fonetic.domain.entities.algorithm_result import AlgorithmResults, ThresholdResultsGroup
from fonetic.domain.entities.comparison import Comparison, ComparisonResult

if TYPE_CHECKING:
    from fonetic.domain.protocols.similarity_algorithm import SimilarityAlgorithm
    from fonetic.domain.services.comparison_service import ComparisonService

logger = logging.getLogger(__name__)


@dataclass
class ThresholdAnalysis:
    """Analysis result for a threshold."""

    threshold: float
    accuracy: float
    true_positive_rate: float
    false_positive_rate: float
    true_negative_rate: float


class ThresholdAnalyzer:
    """Service for analyzing comparison results across multiple thresholds."""

    def __init__(self, comparison_service: ComparisonService) -> None:
        """Initialize with comparison service.

        Args:
            comparison_service: The service to use for comparisons.
        """
        self._comparison_service = comparison_service

    def analyze_thresholds(
        self,
        comparisons: list[Comparison],
        thresholds: list[float],
        algorithm: SimilarityAlgorithm,
    ) -> AlgorithmResults:
        """Analyze comparisons across multiple thresholds.

        Args:
            comparisons: List of comparisons to analyze.
            thresholds: List of threshold values to test.
            algorithm: Algorithm to use for comparisons.

        Returns:
            AlgorithmResults with results for each threshold.
        """
        threshold_groups: list[ThresholdResultsGroup] = []

        for threshold in sorted(thresholds):
            results = self._comparison_service.batch_compare(
                comparisons, threshold, algorithm
            )
            threshold_groups.append(
                ThresholdResultsGroup(
                    threshold=threshold,
                    results=results,
                    algorithms=[algorithm.name],
                )
            )

        return AlgorithmResults(name=algorithm.name, results=threshold_groups)

    def find_optimal_threshold(
        self,
        comparisons: list[Comparison],
        thresholds: list[float],
        algorithm: SimilarityAlgorithm,
    ) -> tuple[float, ThresholdAnalysis]:
        """Find the threshold with the best accuracy.

        Args:
            comparisons: List of comparisons.
            thresholds: Thresholds to test.
            algorithm: Algorithm to use.

        Returns:
            Tuple of (optimal_threshold, analysis).
        """
        results = self.analyze_thresholds(comparisons, thresholds, algorithm)
        best_group = results.best_threshold()

        if not best_group:
            return 0.5, ThresholdAnalysis(
                threshold=0.5,
                accuracy=0.0,
                true_positive_rate=0.0,
                false_positive_rate=0.0,
                true_negative_rate=0.0,
            )

        analysis = ThresholdAnalysis(
            threshold=best_group.threshold,
            accuracy=best_group.accuracy(),
            true_positive_rate=best_group.true_positive_rate(),
            false_positive_rate=best_group.false_positive_rate(),
            true_negative_rate=best_group.true_negative_rate(),
        )

        return best_group.threshold, analysis

    def get_threshold_summary(
        self, results: ThresholdResultsGroup
    ) -> dict[str, float]:
        """Get a summary of metrics for a threshold result.

        Args:
            results: Threshold results to summarize.

        Returns:
            Dictionary with metric names and values.
        """
        return {
            "threshold": results.threshold,
            "accuracy": results.accuracy(),
            "true_positive_rate": results.true_positive_rate(),
            "false_positive_rate": results.false_positive_rate(),
            "true_negative_rate": results.true_negative_rate(),
            "positive_count": float(results.positive_count()),
            "negative_count": float(results.negative_count()),
        }

    def compare_algorithms(
        self,
        comparisons: list[Comparison],
        threshold: float,
        algorithms: list[SimilarityAlgorithm],
    ) -> list[tuple[str, list[ComparisonResult]]]:
        """Compare multiple algorithms at a specific threshold.

        Args:
            comparisons: List of comparisons.
            threshold: Threshold to use.
            algorithms: Algorithms to compare.

        Returns:
            List of (algorithm_name, results) tuples.
        """
        return [
            (algo.name, self._comparison_service.batch_compare(comparisons, threshold, algo))
            for algo in algorithms
        ]
