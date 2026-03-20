"""Threshold value object."""

from __future__ import annotations

from pydantic import BaseModel, field_validator

from fonetic.domain.exceptions import InvalidThresholdError


class Threshold(BaseModel):
    """Immutable value object representing a comparison threshold between 0 and 1."""

    value: float

    model_config = {"frozen": True}

    @field_validator("value")
    @classmethod
    def validate_threshold(cls, v: float) -> float:
        """Validate that the threshold is between 0 and 1."""
        if not 0.0 <= v <= 1.0:
            raise InvalidThresholdError(v)
        return v

    def __float__(self) -> float:
        """Allow using the threshold as a float."""
        return self.value

    def __lt__(self, other: Threshold | float) -> bool:
        """Compare with another threshold or float."""
        other_value = other.value if isinstance(other, Threshold) else other
        return self.value < other_value

    def __le__(self, other: Threshold | float) -> bool:
        """Compare with another threshold or float."""
        other_value = other.value if isinstance(other, Threshold) else other
        return self.value <= other_value

    def __gt__(self, other: Threshold | float) -> bool:
        """Compare with another threshold or float."""
        other_value = other.value if isinstance(other, Threshold) else other
        return self.value > other_value

    def __ge__(self, other: Threshold | float) -> bool:
        """Compare with another threshold or float."""
        other_value = other.value if isinstance(other, Threshold) else other
        return self.value >= other_value

    @classmethod
    def default(cls) -> Threshold:
        """Create the default threshold (0.5)."""
        return cls(value=0.5)

    @classmethod
    def strict(cls) -> Threshold:
        """Create a strict threshold (0.8)."""
        return cls(value=0.8)

    @classmethod
    def lenient(cls) -> Threshold:
        """Create a lenient threshold (0.3)."""
        return cls(value=0.3)
