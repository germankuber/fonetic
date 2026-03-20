"""Phonetic converter protocol."""

from typing import Protocol, runtime_checkable

from fonetic.domain.entities.phonetic_text import PhoneticResult


@runtime_checkable
class PhoneticConverter(Protocol):
    """Protocol for phonetic conversion.

    Implementations convert text to phonetic representations using
    various phonetic engines (e.g., eSpeak, Festival).
    """

    def convert(self, text: str) -> PhoneticResult:
        """Convert text to full phonetic result including processed text and phonetics."""
        ...

    def convert_syllable(self, syllable: str) -> str:
        """Convert a single syllable to its phonetic representation."""
        ...
