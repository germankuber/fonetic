from typing import List, Dict, Callable, Tuple, Optional
from pydantic import BaseModel
import itertools
import pandas as pd
from termcolor import colored
import json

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
from utils_export import (
    export_all_results_to_excel,
    print_summary_line,
    save_structured_results_json,
    get_structured_results_for_json,
    export_threshold_groups_to_json,
    export_all_algorithms_to_json
)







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
            result_obj = ComparisonResult(
                    comparison=comparison,
                    threshold=threshold,
                    similarity=similarity,
                    should_be=comparison.comparison_should_be
                )
            threshold_results.append(result_obj)
            # Print result with color depending on match
            msg = f"Algorithm: {algorithm_name}, Threshold: {threshold}, Similarity: {similarity:.2f}, match: {result_obj.is_match}, should be: {comparison.comparison_should_be.name}"
            # if result_obj.is_match:
            #     print(colored(msg, 'green'))
            # else:
            #     print(colored(msg, 'red'))
        # Imprimir solo una línea de resumen por threshold y algoritmo, discriminando por positivos y negativos
        total = len(threshold_results)
        matches = sum(1 for r in threshold_results if r.is_match)
        non_matches = total - matches
        match_pct = (matches / total * 100) if total else 0.0
        non_match_pct = (non_matches / total * 100) if total else 0.0
        # Positivos
        positive_total = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive)
        positive_matches = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match)
        positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
        # Negativos
        negative_total = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Negative)
        negative_matches = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Negative and r.is_match)
        negative_pct = (negative_matches / negative_total * 100) if negative_total else 0.0
        print_summary_line(
            threshold,
            matches,
            total,
            match_pct,
            positive_matches,
            positive_total,
            positive_pct,
            negative_matches,
            negative_total,
            negative_pct,
            algorithm_name
        )
        # Imprimir positivos que no matchearon
        group_tmp = ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algorithm_name])
        # Positivos que NO matchearon
        pos_no_match = [[p.brand_1, p.brand_2] for p in group_tmp.positive_non_matches()]
        # Positivos que SÍ matchearon
        pos_yes_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                         for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match]
        # Negativos que NO matchearon (correctos)
        neg_no_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                        for r in threshold_results if r.should_be == ComparisonShouldBe.Negative and not r.is_match]
        # Negativos que SÍ matchearon (errores)
        neg_yes_match = [[p.brand_1, p.brand_2] for p in group_tmp.negative_non_matches()]
       
        all_results.append(ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algorithm_name]))
        # Guardar resultados estructurados para JSON final
        if 'all_structured_results' not in locals():
            all_structured_results = []
        all_structured_results.append({
            "threshold": threshold,
            "algorithm": algorithm_name,
            "total": total,
            "matches": matches,
            "match_pct": match_pct,
            "non_matches": non_matches,
            "non_match_pct": non_match_pct,
            "positive_total": positive_total,
            "positive_matches": positive_matches,
            "positive_pct": positive_pct,
            "negative_total": negative_total,
            "negative_matches": negative_matches,
            "negative_pct": negative_pct,
            "POS_NO_MATCH": pos_no_match,
            "POS_YES_MATCH": pos_yes_match,
            "NEG_NO_MATCH": neg_no_match,
            "NEG_YES_MATCH": neg_yes_match
        })
    # Al final de la función (después del loop de thresholds)
    if 'all_structured_results' in locals():
        save_structured_results_json(all_structured_results)
        # Ya no imprimir el JSON en pantalla
    return all_results


def compute_algorithm_results(comparisons: List[Comparison], algorithm_fn: Callable, thresholds: list) -> List[ThresholdResultsGroup]:
    # Calcula la similitud una sola vez por par
    results_per_pair = []
    for comparison in comparisons:
        result: PhoneticComparisonResult = algorithm_fn(comparison.brand_1.phonetic, comparison.brand_2.phonetic)
        similarity = result.get_similarity()
        results_per_pair.append((comparison, similarity))
    all_results = []
    for threshold in thresholds:
        threshold_results = []
        for comparison, similarity in results_per_pair:
            result_obj = ComparisonResult(
                comparison=comparison,
                threshold=threshold,
                similarity=similarity,
                should_be=comparison.comparison_should_be
            )
            threshold_results.append(result_obj)
        all_results.append(ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[getattr(algorithm_fn, '__name__', str(algorithm_fn))]))
    return all_results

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
        all_results_by_algo[algo_name] = all_results
    export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx")
    save_cache()


    best_option = None
    best_score = -float('inf')
    for algo_name, all_results in all_results_by_algo.items():
        for group in all_results:
            pos_pct = group.positive_percentage()
            neg_pct = group.negative_percentage()
            # Score: prioriza positivos cercanos a 100, pero penaliza negativos bajos
            score = pos_pct + 0.5 * neg_pct  # Puedes ajustar el peso de los negativos
            if score > best_score:
                best_score = score
                best_option = (algo_name, group.threshold, pos_pct, neg_pct)
    if best_option:
        print("\nBest option:")
        print(f"Algoritmo: {best_option[0]} | Threshold: {best_option[1]} | Positivos: {best_option[2]:.2f}% | Negativos: {best_option[3]:.2f}%")
        print(f"BEST OPTION | Algoritmo: {best_option[0]} | Threshold: {best_option[1]} | Positivos: {best_option[2]:.2f}% | Negativos: {best_option[3]:.2f}%\n")
        # Imprimir la línea de resumen completa de la best option
        best_algo, best_threshold, _, _ = best_option
        for group in all_results_by_algo[best_algo]:
            if group.threshold == best_threshold:
                matches = group.positive_match_count() + group.negative_match_count()
                total = group.positive_total() + group.negative_total()
                match_pct = (matches / total * 100) if total else 0.0
                positive_matches = group.positive_match_count()
                positive_total = group.positive_total()
                positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
                negative_matches = group.negative_match_count()
                negative_total = group.negative_total()
                negative_pct = (negative_matches / negative_total * 100) if negative_total else 0.0
                print_summary_line(
                    best_threshold,
                    matches,
                    total,
                    match_pct,
                    positive_matches,
                    positive_total,
                    positive_pct,
                    negative_matches,
                    negative_total,
                    negative_pct,
                    best_algo
                )
                break

    # Generar y guardar el JSON estructurado usando la nueva función
    structured_results = get_structured_results_for_json(comparisons, algorithms)
    save_structured_results_json(structured_results)

    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    all_results_by_algo = {}
    for algo_name, algo_fn in algorithms:
        groups = compute_algorithm_results(comparisons, algo_fn, thresholds)
        all_results_by_algo[algo_name] = groups
    export_all_algorithms_to_json(all_results_by_algo, "phonetic_structured_results.json")
    # Ejemplo de uso de las funciones exportadas:
    # export_all_results_to_excel(all_results_by_algo)
    # print_summary_line(...)
    # save_structured_results_json(...)
    # get_structured_results_for_json(...)
    # export_threshold_groups_to_json(...)
    # export_all_algorithms_to_json(...)

if __name__ == "__main__":
    main()

