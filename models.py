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

    def get_similarity(self) -> float:
        """
        Returns the highest similarity of all comparisons, or 0.0 if none.
        """
        if not self.comparisons:
            return 0.0
        return max(c.similarity for c in self.comparisons)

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

class ComparisonResult(BaseModel):
    def is_correct(self) -> bool:
        """
        Returns True if the algorithm's match decision (is_match) matches the expected (should_match).
        """
        return self.should_match == self.is_match
    comparison: Comparison
    threshold: float
    similarity: float
    is_match: bool = False
    should_match: bool = False
    should_be: ComparisonShouldBe

    def __init__(self, **data):
        super().__init__(**data)
        # should_match: did the result match the expectation?
        if self.should_be == ComparisonShouldBe.Positive:
            self.should_match = self.similarity >= self.threshold
        else:  # Negative
            self.should_match = self.similarity < self.threshold
        self.is_match = self.similarity >= self.threshold
        

class BrandPairSimilarity(BaseModel):
    brand_1: str
    brand_2: str
    similarity: float

    is_match:bool

class BrandPair(BaseModel):
    brand_1: str
    brand_2: str

class ThresholdResultsGroup(BaseModel):
    threshold: float
    results: List[ComparisonResult]
    algorithms: List[str] = []  # List of algorithm names used

    def __init__(self, threshold: float, results: List[ComparisonResult], algorithms: List[str] = []):
        # Set is_match for each result according to the logic
        # for r in results:
        #     if r.should_be == ComparisonShouldBe.Positive:
        #         r.is_match = r.similarity >= threshold
        #     if r.should_be == ComparisonShouldBe.Negative:
        #         r.is_match =  r.similarity < threshold
        # Initialize the base class with the provided threshold, results, and algorithms
        super().__init__(threshold=threshold, results=results, algorithms=algorithms)

    def positive_percentage(self) -> float:
        positives = [r for r in self.results if r.should_be == ComparisonShouldBe.Positive]
        if not positives:
            return 0.0
        matches = sum(1 for r in positives if r.is_match)
        return matches / len(positives) * 100

    def negative_percentage(self) -> float:
        negatives = [r for r in self.results if r.should_be == ComparisonShouldBe.Negative]
        if not negatives:
            return 0.0
        matches = sum(1 for r in negatives if r.is_match)
        return matches / len(negatives) * 100

    def positive_match_count(self) -> int:
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.Positive and r.is_match)

    def positive_total(self) -> int:
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.Positive)

    def negative_match_count(self) -> int:
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.Negative and r.is_match)

    def negative_total(self) -> int:
        return sum(1 for r in self.results if r.should_be == ComparisonShouldBe.Negative)

    def positive_non_matches(self) -> List[BrandPair]:
        # Returns list of tuples (brand_1, brand_2) for positives that did NOT match
        return [
            BrandPair(
                brand_1=r.comparison.brand_1.processed.original,
                brand_2=r.comparison.brand_2.processed.original
            )
            for r in self.results
            if r.should_be == ComparisonShouldBe.Positive and not r.is_match
        ]

    def negative_non_matches(self) -> List[BrandPair]:
        # Returns list of tuples (brand_1, brand_2) for negatives that did NOT match (o sea, que sí machearon y no debían)
        return [
            BrandPair(
                brand_1=r.comparison.brand_1.processed.original,
                brand_2=r.comparison.brand_2.processed.original
            )
            for r in self.results
            if r.should_be == ComparisonShouldBe.Negative and r.is_match
        ]

    def positive_non_matches_with_similarity(self) -> List[BrandPairSimilarity]:
        # Returns list of tuples (brand_1, brand_2, similarity) for positives that did NOT match
        return [
            BrandPairSimilarity(
                brand_1=r.comparison.brand_1.processed.original,
                brand_2=r.comparison.brand_2.processed.original,
                similarity=r.similarity,
                is_match=r.is_match
            )
            for r in self.results
            if r.should_be == ComparisonShouldBe.Positive and not r.is_match
        ]

    def negative_corrects(self) -> list:
        # Returns list of tuples (brand_1, brand_2) for negatives que NO machearon (aciertos)
        return [
            (r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original)
            for r in self.results
            if r.should_be == ComparisonShouldBe.Negative and not r.is_match
        ]

    def negative_corrects_with_similarity(self) -> List[BrandPairSimilarity]:
        # Returns list of tuples (brand_1, brand_2, similarity) for negatives que NO machearon (aciertos)
        return [
            BrandPairSimilarity(
                brand_1=r.comparison.brand_1.processed.original,
                brand_2=r.comparison.brand_2.processed.original,
                similarity=r.similarity,
                                is_match=r.is_match
            )
            for r in self.results
            if r.should_be == ComparisonShouldBe.Negative and not r.is_match
        ]



class AlgorithmResults(BaseModel):
    name: str
    results: List[ThresholdResultsGroup]

