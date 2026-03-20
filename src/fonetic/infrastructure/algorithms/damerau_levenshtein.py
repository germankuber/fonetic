"""Damerau-Levenshtein distance-based similarity algorithm."""

from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm


class DamerauLevenshteinAlgorithm(BaseSimilarityAlgorithm):
    """Damerau-Levenshtein similarity algorithm.

    Like Levenshtein but also considers transpositions (swapping adjacent characters)
    as a single operation. Better handles common typing errors.
    """

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        return "damerau_levenshtein"

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate similarity based on Damerau-Levenshtein distance.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Similarity score between 0 and 1.
        """
        distance = self._damerau_levenshtein_distance(s1, s2)
        max_len = max(len(s1), len(s2))
        if max_len == 0:
            return 1.0
        return 1.0 - (distance / max_len)

    @staticmethod
    def _damerau_levenshtein_distance(s1: str, s2: str) -> int:
        """Calculate Damerau-Levenshtein distance.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            The edit distance including transpositions.
        """
        d: dict[tuple[int, int], int] = {}
        len_s1 = len(s1)
        len_s2 = len(s2)

        for i in range(-1, len_s1 + 1):
            d[(i, -1)] = i + 1
        for j in range(-1, len_s2 + 1):
            d[(-1, j)] = j + 1

        for i in range(len_s1):
            for j in range(len_s2):
                cost = 0 if s1[i] == s2[j] else 1
                d[(i, j)] = min(
                    d[(i - 1, j)] + 1,  # deletion
                    d[(i, j - 1)] + 1,  # insertion
                    d[(i - 1, j - 1)] + cost,  # substitution
                )
                # Transposition
                if i > 0 and j > 0 and s1[i] == s2[j - 1] and s1[i - 1] == s2[j]:
                    d[(i, j)] = min(d[(i, j)], d[(i - 2, j - 2)] + cost)

        return d[(len_s1 - 1, len_s2 - 1)]
