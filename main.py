from typing import List, Dict, Callable, Tuple, Optional
from pydantic import BaseModel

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

def cascading_combine(
    b1: PhoneticResult,
    b2: PhoneticResult,
    algos: List[Tuple[str, Callable[[PhoneticText, PhoneticText], PhoneticComparisonResult]]],
    thresholds: List[float],
) -> BatchPhoneticComparison:
    """
    Aplica cada algoritmo en cascada con su threshold,
    solo pasando los pares que fallaron al siguiente algoritmo.
    """
    assert len(algos) == len(thresholds), "algorithms and thresholds must be same length"

    current_passed = True  # al inicio, consideramos el par a evaluar
    comparisons: List[AlgorithmComparison] = []
    passed_all = True

    for (name, func), thresh in zip(algos, thresholds):
        if not current_passed:
            # Si ya falló en un paso previo, lo pasamos igual con None o vacío para registro
            comparisons.append(AlgorithmComparison(algorithm_name=name, result=None))
            continue
        result = func(b1.phonetic, b2.phonetic)
        # Check si pasa el threshold (al menos un similarity >= thresh)
        passed = any(c.similarity >= thresh for c in result.comparisons)
        comparisons.append(AlgorithmComparison(algorithm_name=name, result=result))
        if not passed:
            passed_all = False
            current_passed = False  # no pasa, no seguimos aplicando más algoritmos

    return BatchPhoneticComparison(brand_1=b1, brand_2=b2, comparisons=comparisons), passed_all

def run_all_cascading_combinations(
    results_1: List[PhoneticResult],
    results_2: List[PhoneticResult],
    algorithms: List[Tuple[str, Callable[[PhoneticText, PhoneticText], PhoneticComparisonResult]]],
    thresholds: List[float],
):
    print("\nRunning cascading algorithm combinations on all pairs...\n")
    total_pairs = len(results_1)
    overall_stats = {
        "true_positive": 0,
        "false_negative": 0,
        "false_positive": 0,
        "true_negative": 0,
    }

    batches = []

    for b1, b2 in zip(results_1, results_2):
        batch, passed = cascading_combine(b1, b2, algorithms, thresholds)
        batches.append(batch)

        # Decide categoría para métricas (tú defines la lógica aquí):
        # Para ejemplo: success_1 vs success_2 => positive pair, fail_1 vs fail_2 => negative pair
        # El caller debe manejar qué tipo es cada lista y ajustar aquí si quieres medir bien.
        # Por simplicidad, aquí consideramos:
        is_positive_pair = True  # deberías parametrizar según la llamada

        if is_positive_pair:
            if passed:
                overall_stats["true_positive"] += 1
            else:
                overall_stats["false_negative"] += 1
        else:
            if passed:
                overall_stats["false_positive"] += 1
            else:
                overall_stats["true_negative"] += 1

    # Imprimir resumen
    print(f"Total pairs: {total_pairs}")
    for k, v in overall_stats.items():
        print(f"{k}: {v} ({(v / total_pairs * 100):.2f}%)")

    return batches, overall_stats

def main():
    load_cache()

    algorithms = [
        ("sequence_matcher", compare_seq_matcher),
        ("levenshtein", compare_levenshtein),
        ("jaro_winkler", compare_jaro_winkler),
        ("damerau_levenshtein", compare_damerau_levenshtein),
        # ("combined", compare_combined),
    ]

    thresholds = [0.4, 0.3, 0.3, 0.3 ]

    print("Loading phonetic cache and processing lists...")

    success_results_1 = convert_array_to_phonetic_results(success_1)
    success_results_2 = convert_array_to_phonetic_results(success_2)
    fail_results_1 = convert_array_to_phonetic_results(fail_1)
    fail_results_2 = convert_array_to_phonetic_results(fail_2)

    print("== Testing Success List ==")
    success_batches, success_stats = run_all_cascading_combinations(
        success_results_1, success_results_2, algorithms, thresholds
    )

    print("== Testing Fail List ==")
    fail_batches, fail_stats = run_all_cascading_combinations(
        fail_results_1, fail_results_2, algorithms, thresholds
    )

    save_cache()

if __name__ == "__main__":
    main()
