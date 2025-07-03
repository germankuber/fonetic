from typing import List, Dict, Callable, Tuple, Optional
from pydantic import BaseModel
import itertools
import pandas as pd
from termcolor import colored

from compare_phonetic import (
    compare_phonetic_texts,
    compare_phonetic_texts_combined,
    compare_phonetic_texts_damerau_levenshtein,
    compare_phonetic_texts_jaro_winkler,
    compare_phonetic_texts_levenshtein,
)
from models import (
    PhoneticComparisonResult,
    PhoneticResult,
    PhoneticText,
    Comparison,
    ComparisonShouldBe,
    ThresholdResultsGroup,
    ComparisonResult,  # Importo ComparisonResult desde models.py
)
from process import convert_array_to_phonetic_results, load_cache, save_cache
from values import (fail_1, fail_2, success_1, success_2)







# Wrapper functions for algorithms
def compare_seq_matcher(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    return compare_phonetic_texts(a, b)

def compare_levenshtein(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    return compare_phonetic_texts_levenshtein(a, b)

def compare_jaro_winkler(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    return compare_phonetic_texts_jaro_winkler(a, b)

def compare_damerau_levenshtein(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    return compare_phonetic_texts_damerau_levenshtein(a, b)

def compare_combined(a: PhoneticText, b: PhoneticText) -> PhoneticComparisonResult:
    return compare_phonetic_texts_combined(a, b)


def apply_algorithm_with_thresholds(
    comparisons: List[Comparison],
    algorithm_fn: Callable
) -> List[ThresholdResultsGroup]:
    """
    For each threshold from 0.1 to 0.8 (inclusive), apply the algorithm to all comparisons and group results by threshold.
    Returns a list of ThresholdResultsGroup objects, each containing ComparisonResult objects.
    """
    thresholds = [ 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    algorithm_name = getattr(algorithm_fn, '__name__', str(algorithm_fn))
    all_results = []
    for threshold in thresholds:
        threshold_results = []
        for comparison in comparisons:

            result: PhoneticComparisonResult = algorithm_fn(comparison.brand_1.phonetic, comparison.brand_2.phonetic)
            similarity = result.get_similarity()  
            is_match = (similarity >= threshold) if comparison.comparison_should_be == ComparisonShouldBe.Positive else (similarity < threshold)
            print(f"Algorithm: {algorithm_name}, Threshold: {threshold}, Similarity: {similarity}, match: {is_match},  should be: {comparison.comparison_should_be.name}")

            threshold_results.append(ComparisonResult(
                comparison=comparison,
                threshold=threshold,
                similarity=similarity,
                should_be=comparison.comparison_should_be
            ))
        all_results.append(ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algorithm_name]))
    return all_results



def export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx"):
    import pandas as pd
    with pd.ExcelWriter(filename) as writer:
        rows = []
        summary_rows = []
        # all_results_by_algo: Dict[str, List[ThresholdResultsGroup]]
        for algo_name, all_results in all_results_by_algo.items():
            algo_name: str
            all_results: List[ThresholdResultsGroup]
            for group in all_results:
                group: ThresholdResultsGroup

                incorrect_positives: int = sum(1 for r in group.results if r.should_be.name == 'Positive' and not r.is_match)
                incorrect_negatives: int = sum(1 for r in group.results if r.should_be.name == 'Negative' and not r.is_match)

                summary_rows.append({
                    'algorithm': algo_name,
                    'threshold': group.threshold,
                    'positive_%': group.positive_percentage(),
                    'negative_%': group.negative_percentage(),
                    'positive_matches': group.positive_match_count(),
                    'positive_total': group.positive_total(),
                    'negative_matches': group.negative_match_count(),
                    'negative_total': group.negative_total(),
                    'incorrect_positives': incorrect_positives,
                    'incorrect_negatives': incorrect_negatives
                })
                for pair in group.positive_non_matches_with_similarity():
                    rows.append({
                        'brand_1': pair.brand_1,
                        'brand_2': pair.brand_2,
                        'algorithm': algo_name,
                        'threshold': group.threshold,
                        'similarity': pair.similarity,
                        'should_be': 'Positive',
                        'is_correct': False
                    })
                for pair in group.negative_corrects_with_similarity():
                    rows.append({
                        'brand_1': pair.brand_1,
                        'brand_2': pair.brand_2,
                        'algorithm': algo_name,
                        'threshold': group.threshold,
                        'similarity': pair.similarity,
                        'should_be': 'Negative',
                        'is_correct': True
                    })
                for r in group.results:
                    if r.is_match:
                        rows.append({
                            'brand_1': r.comparison.brand_1.processed.original,
                            'brand_2': r.comparison.brand_2.processed.original,
                            'algorithm': algo_name,
                            'threshold': group.threshold,
                            'similarity': r.similarity,
                            'should_be': 'Positive' if r.should_be.name == 'Positive' else 'Negative',
                            'is_correct': True
                        })
        df = pd.DataFrame(rows)
        df.to_excel(writer, sheet_name="results", index=False)
        summary_df = pd.DataFrame(summary_rows)
        summary_df.to_excel(writer, sheet_name="summary", index=False)


def main():
    load_cache()

    algorithms = [
        ("sequence_matcher", compare_seq_matcher),
        ("levenshtein", compare_levenshtein),
        ("jaro_winkler", compare_jaro_winkler),
        ("damerau_levenshtein", compare_damerau_levenshtein),
        ("combined", compare_combined),
    ]

    print("Loading phonetic cache and processing lists...")

    success_results_1: List[PhoneticResult] = convert_array_to_phonetic_results(success_1)
    success_results_2: List[PhoneticResult] = convert_array_to_phonetic_results(success_2)
    fail_results_1: List[PhoneticResult] = convert_array_to_phonetic_results(fail_1)
    fail_results_2: List[PhoneticResult] = convert_array_to_phonetic_results(fail_2)

    comparisons = []
    for b1, b2 in zip(success_results_1, success_results_2):
        comparisons.append(Comparison(brand_1=b1, brand_2=b2, comparison_should_be=ComparisonShouldBe.Positive))
    for b1, b2 in zip(fail_results_1, fail_results_2):
        comparisons.append(Comparison(brand_1=b1, brand_2=b2, comparison_should_be=ComparisonShouldBe.Negative))
    print(f"Total comparisons: {len(comparisons)}")
        
    all_results_by_algo = {}
    for algo_name, algo_fn in algorithms:
        all_results = apply_algorithm_with_thresholds(
            comparisons=comparisons,
            algorithm_fn=algo_fn
        )
      
    export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx")
    save_cache()

if __name__ == "__main__":
    main()
