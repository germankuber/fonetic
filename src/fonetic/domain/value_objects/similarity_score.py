"""Similarity score value object."""

from __future__ import annotations

from pydantic import BaseModel, field_validator

from fonetic.domain.exceptions import InvalidSimilarityScoreError


class SimilarityScore(BaseModel):
    """Immutable value object representing a similarity score between 0 and 1."""

    value: float

    model_config = {"frozen": True}

    @field_validator("value")
    @classmethod
    def validate_score(cls, v: float) -> float:
        """Validate that the score is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise InvalidSimilarityScoreError(v)
        return round(v, 4)

    def meets_threshold(self, threshold: float) -> bool:
        """Check if this score meets or exceeds the given threshold."""
        return self.value >= threshold

    def as_percentage(self) -> float:
        """Return the score as a percentage (0-100)."""
        return self.value * 100

    def __float__(self) -> float:
        """Allow using the score as a float."""
        return self.value

    def __lt__(self, other: SimilarityScore | float) -> bool:
        """Compare with another score or float."""
        other_value = other.value if isinstance(other, SimilarityScore) else other
        return self.value < other_value

    def __le__(self, other: SimilarityScore | float) -> bool:
        """Compare with another score or float."""
        other_value = other.value if isinstance(other, SimilarityScore) else other
        return self.value <= other_value

    def __gt__(self, other: SimilarityScore | float) -> bool:
        """Compare with another score or float."""
        other_value = other.value if isinstance(other, SimilarityScore) else other
        return self.value > other_value

    def __ge__(self, other: SimilarityScore | float) -> bool:
        """Compare with another score or float."""
        other_value = other.value if isinstance(other, SimilarityScore) else other
        return self.value >= other_value

    @classmethod
    def zero(cls) -> SimilarityScore:
        """Create a score of 0."""
        return cls(value=0.0)

    @classmethod
    def perfect(cls) -> SimilarityScore:
        """Create a perfect score of 1."""
        return cls(value=1.0)

    @classmethod
    def from_distance(cls, distance: int, max_length: int) -> SimilarityScore:
        """Create a similarity score from an edit distance."""
        if max_length == 0:
            return cls.perfect()
        return cls(value=1.0 - (distance / max_length))
