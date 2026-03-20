"""eSpeak-based phonetic converter."""

import logging
import subprocess
from typing import TYPE_CHECKING

from fonetic.domain.entities.phonetic_text import (
    PhoneticResult,
    PhoneticText,
    PhoneticWord,
)
from fonetic.domain.exceptions import PhoneticConversionError

if TYPE_CHECKING:
    from fonetic.infrastructure.cache.json_cache import JsonPhoneticCache
    from fonetic.infrastructure.phonetics.text_processor import TextProcessor

logger = logging.getLogger(__name__)


class EspeakPhoneticConverter:
    """Phonetic converter using eSpeak for IPA transcription.

    Implements the PhoneticConverter protocol.
    """

    def __init__(
        self,
        cache: "JsonPhoneticCache",
        text_processor: "TextProcessor",
        voice: str = "es",
    ) -> None:
        """Initialize converter with dependencies.

        Args:
            cache: Cache for phonetic conversions.
            text_processor: Processor for text cleaning and syllabification.
            voice: eSpeak voice to use (e.g., "es" for Spanish).
        """
        self._cache = cache
        self._text_processor = text_processor
        self._voice = voice

    def convert(self, text: str) -> PhoneticResult:
        """Convert text to full phonetic result.

        Args:
            text: Raw input text.

        Returns:
            PhoneticResult with processed text and phonetics.
        """
        processed = self._text_processor.process(text)
        phonetic_words: list[PhoneticWord] = []

        for word_obj in processed.words:
            phonetic_syllables = [
                self.convert_syllable(syllable) for syllable in word_obj.syllables
            ]
            phonetic_words.append(
                PhoneticWord(word=word_obj.word, phonetic_syllables=phonetic_syllables)
            )

        phonetic_text = PhoneticText(original=text, phonetic_words=phonetic_words)
        return PhoneticResult(processed=processed, phonetic=phonetic_text)

    def convert_syllable(self, syllable: str) -> str:
        """Convert a single syllable to phonetic representation.

        Args:
            syllable: Syllable to convert.

        Returns:
            IPA phonetic representation.
        """
        syllable_lower = syllable.lower()

        # Check cache first
        cached = self._cache.get(syllable_lower)
        if cached is not None:
            return cached

        # Call eSpeak
        try:
            result = subprocess.run(
                ["espeak", "-v", self._voice, "-q", "--ipa=3", syllable_lower],
                capture_output=True,
                text=True,
                check=False,
            )
            ipa = result.stdout.strip()
            simplified = self._simplify_ipa(ipa)

            # Cache the result
            self._cache.set(syllable_lower, simplified)

            return simplified

        except FileNotFoundError:
            logger.warning("eSpeak not found, returning original syllable")
            return syllable_lower
        except Exception as e:
            logger.warning("Failed to convert syllable '%s': %s", syllable, e)
            return syllable_lower

    @staticmethod
    def _simplify_ipa(ipa: str) -> str:
        """Simplify IPA output by removing stress markers.

        Args:
            ipa: Raw IPA string from eSpeak.

        Returns:
            Simplified IPA string.
        """
        return ipa.replace("_", "").replace("ˈ", "").replace("ˌ", "").strip()

    def convert_batch(self, texts: list[str]) -> list[PhoneticResult]:
        """Convert multiple texts to phonetic results.

        Args:
            texts: List of texts to convert.

        Returns:
            List of PhoneticResults.
        """
        return [self.convert(text) for text in texts]
