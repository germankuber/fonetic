"""Value objects for the domain layer."""

from fonetic.domain.value_objects.brand_pair import BrandPair, BrandPairSimilarity
from fonetic.domain.value_objects.similarity_score import SimilarityScore
from fonetic.domain.value_objects.threshold import Threshold

__all__ = [
    "SimilarityScore",
    "Threshold",
    "BrandPair",
    "BrandPairSimilarity",
]
