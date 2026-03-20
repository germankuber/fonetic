"""Sequence Matcher algorithm using Python's difflib."""

from difflib import SequenceMatcher

from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm


class SequenceMatcherAlgorithm(BaseSimilarityAlgorithm):
    """Similarity algorithm using Python's SequenceMatcher.

    Uses the longest contiguous matching subsequence to calculate similarity.
    Fast and good for phonetic comparison.
    """

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        return "sequence_matcher"

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate similarity using SequenceMatcher.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Similarity ratio between 0 and 1.
        """
        return SequenceMatcher(None, s1, s2).ratio()
