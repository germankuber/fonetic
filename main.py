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
    AlgorithmComparison,
    BatchPhoneticComparison,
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
            similarity = result.get_similarity()  # Usar el método de la clase

            threshold_results.append(ComparisonResult(
                comparison=comparison,
                threshold=threshold,
                similarity=similarity,
                should_be=comparison.comparison_should_be
            ))
        all_results.append(ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algorithm_name]))
    return all_results



def export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx"):
    rows = []
    for algo_name, all_results in all_results_by_algo.items():
        for group in all_results:
            for pair in group.positive_non_matches_with_similarity():
                rows.append({
                    'brand_1': pair.brand_1,
                    'brand_2': pair.brand_2,
                    'algorithm': algo_name,
                    'threshold': group.threshold,
                    'similarity': pair.similarity,
                    'should_be': 'Positive',
                    'match': False
                })
            for pair in group.negative_corrects_with_similarity():
                rows.append({
                    'brand_1': pair.brand_1,
                    'brand_2': pair.brand_2,
                    'algorithm': algo_name,
                    'threshold': group.threshold,
                    'similarity': pair.similarity,
                    'should_be': 'Negative',
                    'match': False
                })
            # También agrego los que sí machearon correctamente (True Positives y False Positives)
            for r in group.results:
                if r.is_match:
                    rows.append({
                        'brand_1': r.comparison.brand_1.processed.original,
                        'brand_2': r.comparison.brand_2.processed.original,
                        'algorithm': algo_name,
                        'threshold': group.threshold,
                        'similarity': r.similarity,
                        'should_be': 'Positive' if r.should_be.name == 'Positive' else 'Negative',
                        'match': True
                    })
    df = pd.DataFrame(rows)
    df.to_excel(filename, index=False)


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
        if all_results:
            print(colored(f"\n=== Algorithm: {all_results[0].algorithms[0]} ===", 'cyan', attrs=['bold']))
        for group in all_results:
            pos_pct = group.positive_percentage()
            neg_pct = group.negative_percentage()
            pos_count = group.positive_match_count()
            pos_total = group.positive_total()
            neg_count = group.negative_match_count()
            neg_total = group.negative_total()
            pos_color = 'green' if pos_pct >= 80 else 'yellow' if pos_pct >= 50 else 'red'
            neg_color = 'green' if neg_pct >= 80 else 'yellow' if neg_pct >= 50 else 'red'
            pos_count_color = 'green' if pos_count == pos_total and pos_total > 0 else 'red' if pos_count == 0 and pos_total > 0 else 'yellow'
            neg_count_color = 'green' if neg_count == neg_total and neg_total > 0 else 'red' if neg_count == 0 and neg_total > 0 else 'yellow'
            pos_non_matches = group.positive_non_matches()
            neg_corrects = group.negative_corrects()
            pos_non_matches_with_sim = group.positive_non_matches_with_similarity()
            neg_corrects_with_sim = group.negative_corrects_with_similarity()
            pos_non_matches_pct = (len(pos_non_matches_with_sim) / pos_total * 100) if pos_total else 0.0
            neg_corrects_pct = (len(neg_corrects_with_sim) / neg_total * 100) if neg_total else 0.0
            # Visual separator
            print(colored("-"*80, 'white', attrs=['dark']))
            print(colored(f"Threshold: {group.threshold}", 'magenta', attrs=['bold']) +
                  f" | " +
                  colored(f"Positives: {pos_count}/{pos_total} ({pos_pct:.2f}%)", pos_color, attrs=['bold']) +
                  f" | " +
                  colored(f"Negatives: {neg_count}/{neg_total} ({neg_pct:.2f}%)", neg_color, attrs=['bold']))
            if pos_non_matches_with_sim:
                print(colored(f"    False Negatives (should match, but didn't): [{len(pos_non_matches_with_sim)}/{pos_total} = {pos_non_matches_pct:.2f}%]", 'yellow', attrs=['bold']))
                for pair in pos_non_matches_with_sim:
                    print(colored(f"        - {pair.brand_1} <-> {pair.brand_2} | similarity: {pair.similarity:.2f}", 'yellow'))
            else:
                print(colored("    All positives matched!", 'green'))
            if neg_corrects_with_sim:
                print(colored(f"    True Negatives (should NOT match, and didn't): [{len(neg_corrects_with_sim)}/{neg_total} = {neg_corrects_pct:.2f}%]", 'green', attrs=['bold']))
                for pair in neg_corrects_with_sim:
                    print(colored(f"        - {pair.brand_1} <-> {pair.brand_2} | similarity: {pair.similarity:.2f}", 'green'))
            else:
                print(colored("    No correct negatives!", 'red'))
        all_results_by_algo[algo_name] = all_results
    export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx")
    save_cache()

if __name__ == "__main__":
    main()
