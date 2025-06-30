from typing import List
from pydantic import BaseModel


class WordWithSyllables(BaseModel):
    word: str
    syllables: List[str]

class ProcessedText(BaseModel):
    original: str
    cleaned: str
    words: List[WordWithSyllables]

class PhoneticWord(BaseModel):
    word: str
    phonetic_syllables: List[str]

class PhoneticText(BaseModel):
    original: str
    phonetic_words: List[PhoneticWord]
class PhoneticResult(BaseModel):
    processed: ProcessedText
    phonetic: PhoneticText



class PhoneticComparison(BaseModel):
    word_a: str
    word_b: str
    phonemes_a: str
    phonemes_b: str
    similarity: float

class PhoneticComparisonResult(BaseModel):
    comparisons: List[PhoneticComparison]