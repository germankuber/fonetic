from typing import List, Optional
from pydantic import BaseModel
from enum import Enum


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

class AlgorithmComparison(BaseModel):
    algorithm_name: str
    result: Optional[PhoneticComparisonResult] = None
    
    def __init__(self, algorithm_name: str, result: Optional[PhoneticComparisonResult] = None):
        super().__init__(algorithm_name=algorithm_name, result=result)

class BatchPhoneticComparison(BaseModel):
    brand_1: PhoneticResult
    brand_2: PhoneticResult
    comparisons: List[AlgorithmComparison]

class ComparisonShouldBe(Enum):
    Positive = "Positive"
    Negative = "Negative"

class Comparison(BaseModel):
    brand_1: PhoneticResult
    brand_2: PhoneticResult
    comparison_should_be: ComparisonShouldBe


