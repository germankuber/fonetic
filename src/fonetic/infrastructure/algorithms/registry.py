"""Algorithm registry for dynamic algorithm lookup and management."""

from typing import Type

from fonetic.domain.exceptions import AlgorithmNotFoundError
from fonetic.infrastructure.algorithms.base import BaseSimilarityAlgorithm
from fonetic.infrastructure.algorithms.combined import CombinedAlgorithm
from fonetic.infrastructure.algorithms.damerau_levenshtein import DamerauLevenshteinAlgorithm
from fonetic.infrastructure.algorithms.jaro_winkler import JaroWinklerAlgorithm
from fonetic.infrastructure.algorithms.levenshtein import LevenshteinAlgorithm
from fonetic.infrastructure.algorithms.sequence_matcher import SequenceMatcherAlgorithm


class AlgorithmRegistry:
    """Registry for similarity algorithms.

    Supports Open/Closed Principle by allowing new algorithms to be
    registered without modifying existing code.
    """

    def __init__(self) -> None:
        """Initialize with default algorithms."""
        self._algorithms: dict[str, Type[BaseSimilarityAlgorithm]] = {}
        self._register_defaults()

    def _register_defaults(self) -> None:
        """Register built-in algorithms."""
        self.register(SequenceMatcherAlgorithm)
        self.register(LevenshteinAlgorithm)
        self.register(JaroWinklerAlgorithm)
        self.register(DamerauLevenshteinAlgorithm)
        self.register(CombinedAlgorithm)

    def register(self, algorithm_class: Type[BaseSimilarityAlgorithm]) -> None:
        """Register a new algorithm.

        Args:
            algorithm_class: The algorithm class to register.
        """
        instance = algorithm_class()
        self._algorithms[instance.name] = algorithm_class

    def get(self, name: str) -> BaseSimilarityAlgorithm:
        """Get an algorithm by name.

        Args:
            name: The algorithm identifier.

        Returns:
            A new instance of the requested algorithm.

        Raises:
            AlgorithmNotFoundError: If the algorithm is not registered.
        """
        if name not in self._algorithms:
            raise AlgorithmNotFoundError(name, self.available_names())
        return self._algorithms[name]()

    def get_all(self) -> list[BaseSimilarityAlgorithm]:
        """Get instances of all registered algorithms.

        Returns:
            List of algorithm instances.
        """
        return [cls() for cls in self._algorithms.values()]

    def available_names(self) -> list[str]:
        """Get list of available algorithm names.

        Returns:
            List of registered algorithm identifiers.
        """
        return list(self._algorithms.keys())

    def is_registered(self, name: str) -> bool:
        """Check if an algorithm is registered.

        Args:
            name: The algorithm identifier.

        Returns:
            True if registered, False otherwise.
        """
        return name in self._algorithms

    def unregister(self, name: str) -> bool:
        """Remove an algorithm from the registry.

        Args:
            name: The algorithm identifier.

        Returns:
            True if removed, False if not found.
        """
        if name in self._algorithms:
            del self._algorithms[name]
            return True
        return False
