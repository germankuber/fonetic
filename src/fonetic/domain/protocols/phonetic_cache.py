"""Phonetic cache protocol."""

from typing import Protocol, runtime_checkable


@runtime_checkable
class PhoneticCache(Protocol):
    """Protocol for phonetic caching.

    Implementations provide caching for phonetic conversions to avoid
    repeated expensive calls to phonetic engines.
    """

    def get(self, key: str) -> str | None:
        """Get cached phonetic value for a key.

        Returns None if not found.
        """
        ...

    def set(self, key: str, value: str) -> None:
        """Cache a phonetic value for a key."""
        ...

    def has(self, key: str) -> bool:
        """Check if a key exists in the cache."""
        ...

    def load(self) -> None:
        """Load cache from persistent storage."""
        ...

    def save(self) -> None:
        """Save cache to persistent storage."""
        ...

    def clear(self) -> None:
        """Clear all cached values."""
        ...

    def size(self) -> int:
        """Return the number of cached entries."""
        ...
