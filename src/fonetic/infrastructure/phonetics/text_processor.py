"""Text processor for cleaning and syllabification."""

import re

import pyphen

from fonetic.domain.entities.phonetic_text import ProcessedText, WordWithSyllables


class TextProcessor:
    """Processes text by cleaning and splitting into syllables.

    Implements the TextProcessor protocol.
    """

    def __init__(self, language: str = "es_ES") -> None:
        """Initialize with language for syllabification.

        Args:
            language: Pyphen language code for syllabification.
        """
        self._language = language
        self._hyphenator = pyphen.Pyphen(lang=language)

    def process(self, text: str) -> ProcessedText:
        """Clean and process text into words and syllables.

        Args:
            text: Raw input text.

        Returns:
            ProcessedText with cleaned text and syllables.
        """
        cleaned = self.clean(text)
        words = cleaned.split()
        word_objs = [
            WordWithSyllables(word=w, syllables=self.syllabify(w)) for w in words
        ]
        return ProcessedText(original=text, cleaned=cleaned, words=word_objs)

    def clean(self, text: str) -> str:
        """Clean text by removing special characters and normalizing.

        Args:
            text: Raw input text.

        Returns:
            Cleaned text.
        """
        # Replace hyphens with spaces
        text = text.replace("-", " ")

        # Extract content from parentheses
        paren_content = re.findall(r"\((.*?)\)", text)
        cleaned_paren_words = " ".join(paren_content)

        # Remove parentheses from main text
        text_without_parens = re.sub(r"\(.*?\)", "", text)

        # Combine
        combined = f"{text_without_parens} {cleaned_paren_words}"

        # Keep only letters (including Spanish accents) and spaces
        cleaned = re.sub(r"[^a-zA-ZáéíóúüñÁÉÍÓÚÜÑ ]+", "", combined)

        # Normalize whitespace
        return re.sub(r"\s+", " ", cleaned).strip()

    def syllabify(self, word: str) -> list[str]:
        """Split a word into syllables.

        Args:
            word: Word to syllabify.

        Returns:
            List of syllables.
        """
        return self._hyphenator.inserted(word).split("-")
