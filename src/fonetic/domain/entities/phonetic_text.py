"""Phonetic text entities."""

from __future__ import annotations

from pydantic import BaseModel


class WordWithSyllables(BaseModel):
    """A word broken down into syllables."""

    word: str
    syllables: list[str]

    model_config = {"frozen": True}

    def syllable_count(self) -> int:
        """Return the number of syllables."""
        return len(self.syllables)


class ProcessedText(BaseModel):
    """Text that has been cleaned and processed into words and syllables."""

    original: str
    cleaned: str
    words: list[WordWithSyllables]

    model_config = {"frozen": True}

    def word_count(self) -> int:
        """Return the number of words."""
        return len(self.words)

    def total_syllables(self) -> int:
        """Return the total number of syllables across all words."""
        return sum(w.syllable_count() for w in self.words)


class PhoneticWord(BaseModel):
    """A word with its phonetic representation."""

    word: str
    phonetic_syllables: list[str]

    model_config = {"frozen": True}

    def phonetic_string(self) -> str:
        """Return concatenated phonetic syllables."""
        return "".join(self.phonetic_syllables)

    def syllable_count(self) -> int:
        """Return the number of phonetic syllables."""
        return len(self.phonetic_syllables)


class PhoneticText(BaseModel):
    """Text with phonetic representation for each word."""

    original: str
    phonetic_words: list[PhoneticWord]

    model_config = {"frozen": True}

    def word_count(self) -> int:
        """Return the number of words."""
        return len(self.phonetic_words)

    def all_phonemes(self) -> list[str]:
        """Return all phonetic strings for comparison."""
        return [w.phonetic_string() for w in self.phonetic_words]


class PhoneticResult(BaseModel):
    """Complete phonetic processing result combining processed text and phonetic representation."""

    processed: ProcessedText
    phonetic: PhoneticText

    model_config = {"frozen": True}

    @property
    def original(self) -> str:
        """Get the original text."""
        return self.processed.original


class PhoneticComparison(BaseModel):
    """Comparison between two words with phonetic details."""

    word_a: str
    word_b: str
    phonemes_a: str
    phonemes_b: str
    similarity: float

    model_config = {"frozen": True}


class PhoneticComparisonResult(BaseModel):
    """Result of comparing two phonetic texts."""

    comparisons: list[PhoneticComparison]

    model_config = {"frozen": True}

    def get_similarity(self) -> float:
        """Return the highest similarity among all comparisons, or 0.0 if none."""
        if not self.comparisons:
            return 0.0
        return max(c.similarity for c in self.comparisons)

    def get_best_comparison(self) -> PhoneticComparison | None:
        """Return the comparison with the highest similarity."""
        if not self.comparisons:
            return None
        return max(self.comparisons, key=lambda c: c.similarity)
