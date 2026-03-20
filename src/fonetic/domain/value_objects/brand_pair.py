"""Brand pair value objects."""

from __future__ import annotations

from pydantic import BaseModel


class BrandPair(BaseModel):
    """Immutable value object representing a pair of brand names."""

    brand_1: str
    brand_2: str

    model_config = {"frozen": True}

    def as_tuple(self) -> tuple[str, str]:
        """Return as a tuple for hashing/comparison."""
        return (self.brand_1, self.brand_2)

    def __hash__(self) -> int:
        """Make BrandPair hashable."""
        return hash(self.as_tuple())

    def __eq__(self, other: object) -> bool:
        """Compare with another BrandPair."""
        if not isinstance(other, BrandPair):
            return False
        return self.as_tuple() == other.as_tuple()


class BrandPairSimilarity(BaseModel):
    """Value object representing a brand pair with similarity score."""

    brand_1: str
    brand_2: str
    similarity: float
    is_match: bool

    model_config = {"frozen": True}

    def to_brand_pair(self) -> BrandPair:
        """Convert to a simple BrandPair."""
        return BrandPair(brand_1=self.brand_1, brand_2=self.brand_2)
