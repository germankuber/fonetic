"""Similarity algorithms implementing the Strategy pattern."""

from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm
from fonetic.infrastructure.algorithms.combined import CombinedAlgorithm
from fonetic.infrastructure.algorithms.damerau_levenshtein import DamerauLevenshteinAlgorithm
from fonetic.infrastructure.algorithms.jaro_winkler import JaroWinklerAlgorithm
from fonetic.infrastructure.algorithms.levenshtein import LevenshteinAlgorithm
from fonetic.infrastructure.algorithms.registry import AlgorithmRegistry
from fonetic.infrastructure.algorithms.sequence_matcher import SequenceMatcherAlgorithm

__all__ = [
    "BaseSimilarityAlgorithm",
    "SequenceMatcherAlgorithm",
    "LevenshteinAlgorithm",
    "JaroWinklerAlgorithm",
    "DamerauLevenshteinAlgorithm",
    "CombinedAlgorithm",
    "AlgorithmRegistry",
]
