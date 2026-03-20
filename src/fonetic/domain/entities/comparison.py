"""Comparison entities."""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, computed_field

from fonetic.domain.entities.phonetic_text import PhoneticResult
from fonetic.domain.value_objects.brand_pair import BrandPair, BrandPairSimilarity


class ComparisonShouldBe(str, Enum):
    """Expected result of a comparison."""

    POSITIVE = "Positive"  # Should match (similar brands)
    NEGATIVE = "Negative"  # Should NOT match (different brands)


class Comparison(BaseModel):
    """A comparison between two brand names with expected outcome."""

    brand_1: PhoneticResult
    brand_2: PhoneticResult
    comparison_should_be: ComparisonShouldBe

    model_config = {"frozen": True}

    def to_brand_pair(self) -> BrandPair:
        """Convert to a BrandPair value object."""
        return BrandPair(
            brand_1=self.brand_1.original,
            brand_2=self.brand_2.original,
        )


class ComparisonResult(BaseModel):
    """Result of a comparison with similarity score and threshold evaluation.

    BUG FIX: The original code incorrectly calculated `should_match` based on
    similarity/threshold. `should_match` should simply reflect the expected outcome
    (True for POSITIVE, False for NEGATIVE). The actual match result is `is_match`.
    """

    comparison: Comparison
    threshold: float
    similarity: float
    should_be: ComparisonShouldBe

    model_config = {"frozen": True}

    @computed_field  # type: ignore[prop-decorator]
    @property
    def should_match(self) -> bool:
        """Expected match status based on the comparison label.

        FIX: This was incorrectly calculated as:
            if should_be == POSITIVE: similarity >= threshold
            else: similarity < threshold

        CORRECT: should_match simply reflects what SHOULD happen:
            - POSITIVE comparisons SHOULD match (return True)
            - NEGATIVE comparisons should NOT match (return False)
        """
        return self.should_be == ComparisonShouldBe.POSITIVE

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_match(self) -> bool:
        """Actual match status based on similarity and threshold."""
        return self.similarity >= self.threshold

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_correct(self) -> bool:
        """Whether the actual result matches the expected result."""
        return self.should_match == self.is_match

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_false_positive(self) -> bool:
        """True if matched but shouldn't have (NEGATIVE that matched)."""
        return self.should_be == ComparisonShouldBe.NEGATIVE and self.is_match

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_false_negative(self) -> bool:
        """True if didn't match but should have (POSITIVE that didn't match)."""
        return self.should_be == ComparisonShouldBe.POSITIVE and not self.is_match

    def to_brand_pair(self) -> BrandPair:
        """Convert to a BrandPair value object."""
        return self.comparison.to_brand_pair()

    def to_brand_pair_similarity(self) -> BrandPairSimilarity:
        """Convert to a BrandPairSimilarity value object."""
        return BrandPairSimilarity(
            brand_1=self.comparison.brand_1.original,
            brand_2=self.comparison.brand_2.original,
            similarity=self.similarity,
            is_match=self.is_match,
        )
