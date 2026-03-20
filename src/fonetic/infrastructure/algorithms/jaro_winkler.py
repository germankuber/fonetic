"""Jaro-Winkler similarity algorithm."""

from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm


class JaroWinklerAlgorithm(BaseSimilarityAlgorithm):
    """Jaro-Winkler similarity algorithm.

    Measures similarity between two strings with a prefix boost.
    Better for short strings and names.
    """

    def __init__(self, prefix_scale: float = 0.1, max_prefix: int = 4) -> None:
        """Initialize with optional parameters.

        Args:
            prefix_scale: Scale factor for common prefix bonus (0.0-0.25).
            max_prefix: Maximum prefix length to consider.
        """
        self._prefix_scale = min(prefix_scale, 0.25)  # Cap at 0.25
        self._max_prefix = max_prefix

    @property
    def name(self) -> str:
        """Algorithm identifier."""
        return "jaro_winkler"

    def calculate_raw(self, s1: str, s2: str) -> float:
        """Calculate Jaro-Winkler similarity.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Similarity score between 0 and 1.
        """
        jaro_dist = self._jaro_distance(s1, s2)

        # Find common prefix length (up to max_prefix chars)
        prefix_len = 0
        for i in range(min(len(s1), len(s2), self._max_prefix)):
            if s1[i] == s2[i]:
                prefix_len += 1
            else:
                break

        return jaro_dist + (prefix_len * self._prefix_scale * (1 - jaro_dist))

    @staticmethod
    def _jaro_distance(s1: str, s2: str) -> float:
        """Calculate Jaro distance between two strings.

        Args:
            s1: First string.
            s2: Second string.

        Returns:
            Jaro distance between 0 and 1.
        """
        s1_len = len(s1)
        s2_len = len(s2)

        if s1_len == 0 and s2_len == 0:
            return 1.0

        if s1_len == 0 or s2_len == 0:
            return 0.0

        match_distance = max(s1_len, s2_len) // 2 - 1
        if match_distance < 0:
            match_distance = 0

        s1_matches = [False] * s1_len
        s2_matches = [False] * s2_len

        matches = 0
        transpositions = 0

        for i in range(s1_len):
            start = max(0, i - match_distance)
            end = min(i + match_distance + 1, s2_len)

            for j in range(start, end):
                if s2_matches[j]:
                    continue
                if s1[i] != s2[j]:
                    continue
                s1_matches[i] = True
                s2_matches[j] = True
                matches += 1
                break

        if matches == 0:
            return 0.0

        k = 0
        for i in range(s1_len):
            if not s1_matches[i]:
                continue
            while not s2_matches[k]:
                k += 1
            if s1[i] != s2[k]:
                transpositions += 1
            k += 1

        transpositions //= 2

        return (
            (matches / s1_len) + (matches / s2_len) + ((matches - transpositions) / matches)
        ) / 3.0
