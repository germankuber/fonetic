"""Text processor protocol."""

from typing import Protocol, runtime_checkable

from fonetic.domain.entities.phonetic_text import ProcessedText


@runtime_checkable
class TextProcessor(Protocol):
    """Protocol for text processing.

    Implementations handle text cleaning, normalization, and syllabification.
    """

    def process(self, text: str) -> ProcessedText:
        """Clean and process text into words and syllables."""
        ...

    def clean(self, text: str) -> str:
        """Clean text by removing special characters and normalizing."""
        ...

    def syllabify(self, word: str) -> list[str]:
        """Split a word into syllables."""
        ...
