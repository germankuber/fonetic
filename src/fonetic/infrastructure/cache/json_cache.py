"""JSON file-based phonetic cache."""

import json
import logging
from pathlib import Path

from fonetic.domain.exceptions import CacheError

logger = logging.getLogger(__name__)


class JsonPhoneticCache:
    """JSON file-based cache for phonetic conversions.

    Implements the PhoneticCache protocol for persistent caching.
    """

    def __init__(self, path: Path = Path("phonetic_cache.json"), enabled: bool = True) -> None:
        """Initialize the cache.

        Args:
            path: Path to the cache file.
            enabled: Whether caching is enabled.
        """
        self._path = path
        self._enabled = enabled
        self._cache: dict[str, str] = {}

    def get(self, key: str) -> str | None:
        """Get cached phonetic value."""
        if not self._enabled:
            return None
        return self._cache.get(key)

    def set(self, key: str, value: str) -> None:
        """Cache a phonetic value."""
        if self._enabled:
            self._cache[key] = value

    def has(self, key: str) -> bool:
        """Check if key exists in cache."""
        return key in self._cache

    def load(self) -> None:
        """Load cache from file."""
        if not self._enabled:
            return

        if self._path.exists():
            try:
                with open(self._path, encoding="utf-8") as f:
                    self._cache = json.load(f)
                logger.debug("Loaded %d entries from cache", len(self._cache))
            except (json.JSONDecodeError, IOError) as e:
                logger.warning("Failed to load cache: %s", e)
                self._cache = {}

    def save(self) -> None:
        """Save cache to file."""
        if not self._enabled:
            return

        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, ensure_ascii=False, indent=2)
            logger.debug("Saved %d entries to cache", len(self._cache))
        except IOError as e:
            raise CacheError(f"Failed to save cache: {e}") from e

    def clear(self) -> None:
        """Clear all cached values."""
        self._cache = {}

    def size(self) -> int:
        """Return number of cached entries."""
        return len(self._cache)

    @property
    def enabled(self) -> bool:
        """Check if cache is enabled."""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:
        """Enable or disable cache."""
        self._enabled = value
