"""Comparison repository protocol."""

from typing import Protocol, runtime_checkable

from fonetic.domain.entities.comparison import Comparison


@runtime_checkable
class ComparisonRepository(Protocol):
    """Protocol for comparison data access.

    Implementations provide access to brand comparison data from
    various sources (files, databases, etc.).
    """

    def get_positive_comparisons(self) -> list[Comparison]:
        """Get comparisons expected to match (POSITIVE cases)."""
        ...

    def get_negative_comparisons(self) -> list[Comparison]:
        """Get comparisons expected not to match (NEGATIVE cases)."""
        ...

    def get_all_comparisons(self) -> list[Comparison]:
        """Get all comparisons (both POSITIVE and NEGATIVE)."""
        ...


@runtime_checkable
class ResultExporter(Protocol):
    """Protocol for exporting comparison results."""

    def export(self, results: list, path: str) -> None:
        """Export results to the specified path."""
        ...

    def export_json(self, results: list, path: str) -> None:
        """Export results as JSON."""
        ...
