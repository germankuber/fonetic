"""Levenshtein distance-based similarity algorithm."""

from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm


class LevenshteinAlgorithm(BaseSimilarityAlgorithm):
    """Similarity algorithm using Levenshtein (edit) distance.

    Calculates the minimum number of single-character edits (insertions,
    deletions, substitutions) needed to transform one string into another.
    """

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        return "levenshtein"

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate similarity based on Levenshtein distance.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Similarity score between 0 and 1.
        """
        distance = self._levenshtein_distance(s1, s2)
        max_len = max(len(s1), len(s2))
        if max_len == 0:
            return 1.0
        return 1.0 - (distance / max_len)

    @staticmethod
    def _levenshtein_distance(s1: str, s2: str) -> int:
        """Calculate Levenshtein distance between two strings.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            The edit distance (number of operations needed).
        """
        if len(s1) < len(s2):
            return LevenshteinAlgorithm._levenshtein_distance(s2, s1)

        # len(s1) >= len(s2)
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]
