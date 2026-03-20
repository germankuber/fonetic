"""Algorithm result entities."""

from __future__ import annotations

from pydantic import BaseModel

from fonetic.domain.entities.comparison import ComparisonResult, ComparisonShouldBe
from fonetic.domain.value_objects.brand_pair import BrandPair, BrandPairSimilarity


class ThresholdResultsGroup(BaseModel):
    """Results for a specific threshold value."""

    threshold: float
    results: list[ComparisonResult]
    algorithms: list[str] = []

    def positive_count(self) -> int:
        """Count of POSITIVE comparisons."""
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.POSITIVE)

    def negative_count(self) -> int:
        """Count of NEGATIVE comparisons."""
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.NEGATIVE)

    def positive_match_count(self) -> int:
        """Count of POSITIVE comparisons that matched (true positives)."""
        return sum(
            1
            for r in self.results
            if r.should_be == ComparisonShouldBe.POSITIVE and r.is_match
        )

    def negative_match_count(self) -> int:
        """Count of NEGATIVE comparisons that matched (false positives)."""
        return sum(
            1
            for r in self.results
            if r.should_be == ComparisonShouldBe.NEGATIVE and r.is_match
        )

    def positive_percentage(self) -> float:
        """Percentage of POSITIVE comparisons that matched correctly."""
        total = self.positive_count()
        if total == 0:
            return 0.0
        return (self.positive_match_count() / total) * 100

    def negative_percentage(self) -> float:
        """Percentage of NEGATIVE comparisons that matched (false positive rate)."""
        total = self.negative_count()
        if total == 0:
            return 0.0
        return (self.negative_match_count() / total) * 100

    def true_positive_rate(self) -> float:
        """Percentage of POSITIVE comparisons correctly identified."""
        return self.positive_percentage()

    def false_positive_rate(self) -> float:
        """Percentage of NEGATIVE comparisons incorrectly matched."""
        return self.negative_percentage()

    def true_negative_rate(self) -> float:
        """Percentage of NEGATIVE comparisons correctly rejected."""
        total = self.negative_count()
        if total == 0:
            return 0.0
        non_matches = sum(
            1
            for r in self.results
            if r.should_be == ComparisonShouldBe.NEGATIVE and not r.is_match
        )
        return (non_matches / total) * 100

    def accuracy(self) -> float:
        """Overall accuracy percentage."""
        if not self.results:
            return 0.0
        correct = sum(1 for r in self.results if r.is_correct)
        return (correct / len(self.results)) * 100

    def get_false_negatives(self) -> list[ComparisonResult]:
        """Get all false negatives (POSITIVE that didn't match)."""
        return [r for r in self.results if r.is_false_negative]

    def get_false_positives(self) -> list[ComparisonResult]:
        """Get all false positives (NEGATIVE that matched)."""
        return [r for r in self.results if r.is_false_positive]

    def positive_non_matches(self) -> list[BrandPair]:
        """Get brand pairs for POSITIVE comparisons that didn't match (false negatives)."""
        return [r.to_brand_pair() for r in self.get_false_negatives()]

    def negative_matches(self) -> list[BrandPair]:
        """Get brand pairs for NEGATIVE comparisons that matched (false positives)."""
        return [r.to_brand_pair() for r in self.get_false_positives()]

    def positive_non_matches_with_similarity(self) -> list[BrandPairSimilarity]:
        """Get brand pairs with similarity for false negatives."""
        return [r.to_brand_pair_similarity() for r in self.get_false_negatives()]

    def negative_matches_with_similarity(self) -> list[BrandPairSimilarity]:
        """Get brand pairs with similarity for false positives."""
        return [r.to_brand_pair_similarity() for r in self.get_false_positives()]

    def negative_correct_rejections(self) -> list[BrandPair]:
        """Get brand pairs for NEGATIVE comparisons correctly rejected."""
        return [
            r.to_brand_pair()
            for r in self.results
            if r.should_be == ComparisonShouldBe.NEGATIVE and not r.is_match
        ]

    def filter_by_match(self, is_match: bool) -> list[ComparisonResult]:
        """Filter results by match status."""
        return [r for r in self.results if r.is_match == is_match]

    def filter_by_should_be(self, should_be: ComparisonShouldBe) -> list[ComparisonResult]:
        """Filter results by expected outcome."""
        return [r for r in self.results if r.should_be == should_be]


class AlgorithmResults(BaseModel):
    """Results for a specific algorithm across multiple thresholds."""

    name: str
    results: list[ThresholdResultsGroup]

    def get_by_threshold(self, threshold: float) -> ThresholdResultsGroup | None:
        """Get results for a specific threshold."""
        for result in self.results:
            if result.threshold == threshold:
                return result
        return None

    def best_threshold(self) -> ThresholdResultsGroup | None:
        """Get the threshold with the best accuracy."""
        if not self.results:
            return None
        return max(self.results, key=lambda r: r.accuracy())

    def thresholds(self) -> list[float]:
        """Get all thresholds tested."""
        return [r.threshold for r in self.results]
