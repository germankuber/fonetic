from typing import List,  Callable, Tuple, Any

from compare_phonetic import (
    compare_phonetic_texts,
    compare_phonetic_texts_combined,
    compare_phonetic_texts_damerau_levenshtein,
    compare_phonetic_texts_jaro_winkler,
    compare_phonetic_texts_levenshtein,
)
from models import (
    AlgorithmResults,
    PhoneticComparisonResult,
    PhoneticResult,
    PhoneticText,
    Comparison,
    ComparisonShouldBe,
    ThresholdResultsGroup,
    ComparisonResult,  
)
from print_utils import print_summary
from process import convert_array_to_phonetic_results, load_cache, save_cache
from utils_export import export_algorithm_results_to_json
from values import (fail_1, fail_2, success_1, success_2)
# from rich import print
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


def get_threshold_results(comparisons: List[Comparison], algorithm_fn: Callable, threshold: float) -> ThresholdResultsGroup:
    """
    Aplica el algoritmo a todos los pares para un threshold específico y devuelve un ThresholdResultsGroup.
    """
    threshold_results = []
    algo_name_inner = getattr(algorithm_fn, '__name__', str(algorithm_fn))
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
    return ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algo_name_inner])


def apply_algorithm_with_thresholds(
    comparisons: List[Comparison],
    algorithm_fn: Callable,
    algo_name: str = None
) -> AlgorithmResults:
    thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    all_results = []
    for threshold in thresholds:
        all_results.append(get_threshold_results(comparisons, algorithm_fn, threshold))
    return build_algorithm_results_from_groups(all_results, algorithm_fn)


def compute_algorithm_results(comparisons: List[Comparison], algorithm_fn: Callable, thresholds: list) -> List[ThresholdResultsGroup]:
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



def build_algorithm_results_from_groups(groups: List[ThresholdResultsGroup], algorithm_fn: Callable) -> AlgorithmResults:
    algo_name = getattr(algorithm_fn, '__name__', str(algorithm_fn))
    return AlgorithmResults(name=algo_name, results=groups)



def split_matches_from_algorithm_results(algorithm_results: List[ThresholdResultsGroup]) -> Tuple[List[ComparisonResult], List[ComparisonResult]]:
    """
    Dada una instancia de AlgorithmResults, retorna una tupla con dos listas:
    - La primera lista contiene los ComparisonResult que hicieron match (is_match=True)
    - La segunda lista contiene los que no hicieron match (is_match=False)
    """
    matches: List[ComparisonResult] = []
    non_matches: List[ComparisonResult] = []
    for group in algorithm_results:
        for result in group.results:
            if result.is_match:
                matches.append(result)
            else:
                non_matches.append(result)
    return matches, non_matches



def main():
    load_cache()

    algorithms = [
        ("sequence_matcher", compare_seq_matcher),
        ("levenshtein", compare_levenshtein),
        ("jaro_winkler", compare_jaro_winkler),
        ("damerau_levenshtein", compare_damerau_levenshtein),
        ("combined", compare_combined),
    ]

    # print("Loading phonetic cache and processing lists...")

    success_results_1: List[PhoneticResult] = convert_array_to_phonetic_results(success_1)
    success_results_2: List[PhoneticResult] = convert_array_to_phonetic_results(success_2)
    fail_results_1: List[PhoneticResult] = convert_array_to_phonetic_results(fail_1)
    fail_results_2: List[PhoneticResult] = convert_array_to_phonetic_results(fail_2)

    comparisons : List[Comparison]= []
    for b1, b2 in zip(success_results_1, success_results_2):
        comparisons.append(Comparison(brand_1=b1, brand_2=b2, comparison_should_be=ComparisonShouldBe.Positive))
    for b1, b2 in zip(fail_results_1, fail_results_2):
        comparisons.append(Comparison(brand_1=b1, brand_2=b2, comparison_should_be=ComparisonShouldBe.Negative))
    # print(f"Total comparisons: {len(comparisons)}")
    positive_total = sum(1 for c in comparisons if c.comparison_should_be == ComparisonShouldBe.Positive)
    negative_total = sum(1 for c in comparisons if c.comparison_should_be == ComparisonShouldBe.Negative)

    result_group = get_threshold_results(comparisons=comparisons, algorithm_fn=compare_seq_matcher, threshold=0.5)
    result_to_print = [build_algorithm_results_from_groups([result_group], compare_combined)]

    first_success_match = get_results(result_to_print, is_match=True)
    first_fail_match = get_results(result_to_print, is_match=False)
    print_summary(result_to_print)
    export_algorithm_results_to_json(result_to_print, "phonetic_structured_results.json") 

    print("**********************************************************************************************************************")


    matches_results , not_matches_results = split_matches_from_algorithm_results([result_group])


    match_result_group_comparison = [success_results.comparison for success_results in matches_results ]
    not_matches_results_comparison = [fail_results.comparison for fail_results in not_matches_results ]


    result_group_first = get_threshold_results(comparisons=match_result_group_comparison, algorithm_fn=compare_levenshtein, threshold=0.4)
    result_to_print = [build_algorithm_results_from_groups([result_group_first], compare_combined)]

    middle_fail_match = get_results(result_to_print, is_match=False)
    print_summary(result_to_print)
    export_algorithm_results_to_json(result_to_print, "phonetic_structured_results.json") 

    print("**********************************************************************************************************************") 

    result_group = get_threshold_results(comparisons=not_matches_results_comparison, algorithm_fn=compare_levenshtein, threshold=0.3)
    result_to_print = [build_algorithm_results_from_groups([result_group], compare_combined)]
    middle_success_match = get_results(result_to_print, is_match=True)
    print_summary(result_to_print)
    export_algorithm_results_to_json(result_to_print, "phonetic_structured_results.json") 


    print("**********************************************************************************************************************") 
    

    matches_results , _ = split_matches_from_algorithm_results([result_group])

    result_group = get_threshold_results(comparisons=[success_results.comparison for success_results in matches_results ], algorithm_fn=compare_jaro_winkler, threshold=0.7)
    result_to_print = [build_algorithm_results_from_groups([result_group], compare_combined)]
    print_summary(result_to_print)
    export_algorithm_results_to_json(result_to_print, "phonetic_structured_results.json") 



    print("**********************************************************************************************************************") 
    _ , no_match_results = split_matches_from_algorithm_results([result_group_first])

    # combine  =[success_results.comparison for success_results in no_match_results ]
    result_group = get_threshold_results(comparisons=[success_results.comparison for success_results in no_match_results ], algorithm_fn=compare_levenshtein, threshold=0.3)
    result_to_print = [build_algorithm_results_from_groups([result_group], compare_combined)]
    final_success_match = get_results(result_to_print, is_match=True)
    final_fail_match = get_results(result_to_print, is_match=False)
    print_summary(result_to_print)
    export_algorithm_results_to_json(result_to_print, "phonetic_structured_results.json") 


    find_match_results(first_success_match, middle_fail_match, final_success_match)

    find_no_match_results(first_fail_match, middle_success_match, final_fail_match)

    # all_algorithm_results: List[AlgorithmResults] = []
    # for algo_name, algo_fn in algorithms:
    #     algo_results = apply_algorithm_with_thresholds(
    #         comparisons=combine,
    #         algorithm_fn=algo_fn,
    #         algo_name=algo_name
    #     )
    #     all_algorithm_results.append(algo_results)



    # print_summary(all_algorithm_results)
    # export_algorithm_results_to_json(all_algorithm_results, "phonetic_structured_results.json")

    # print("====================================================================================================================================================")
    # print_summary(all_algorithm_results)
    # export_algorithm_results_to_json(all_algorithm_results, "phonetic_structured_results.json") 
def get_results(results: List[AlgorithmResults], is_match:bool) -> List[Comparison]:
    return [result for result in results[0].results[0].results if result.is_match == is_match]

def find_no_match_results(
    first_fail_match: List[ComparisonResult],
    middle_success_match: List[ComparisonResult],
    final_fail_match: List[ComparisonResult]
) -> Tuple[List[ComparisonResult], List[ComparisonResult]]:
    """
    Filters the first_fail_match list by removing comparisons that appear in 
    middle_success_match (after filtering out final_fail_match).
    Prints the complete list with color coding and returns filtered results.
    """
    from termcolor import colored
    
    # Lo que aparece en final_fail_match sácalo de middle_success_match
    final_fail_comparisons = {(m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original) for m in final_fail_match}
    middle_success_filtered = [m for m in middle_success_match if (m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original) not in final_fail_comparisons]

    # Los que quedan en middle_success_filtered los saco de first_fail_match
    middle_success_filtered_comparisons = {(m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original) for m in middle_success_filtered}
    first_fail_filtered = [m for m in first_fail_match if (m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original) not in middle_success_filtered_comparisons]

    # Imprimir toda la lista de first_fail_match con colores
    first_fail_filtered_set = {(m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original) for m in first_fail_filtered}
    
    print("\n=== FIRST FAIL MATCH COMPLETE LIST ===")
    for m in first_fail_match:
        comparison_tuple = (m.comparison.brand_1.processed.original, m.comparison.brand_2.processed.original)
        text = f"{m.comparison.brand_1.processed.original} vs {m.comparison.brand_2.processed.original}"
        if comparison_tuple not in first_fail_filtered_set:
            # Verde para los que están en first_fail_match pero NO en first_fail_filtered (fueron removidos)
            print(colored(text, 'green'))
        else:
            # Rojo para los que quedaron en first_fail_filtered
            print(colored(text, 'red'))
    
    print(f"\nTotal: {len(first_fail_match)} | Kept (red): {len(first_fail_filtered)} | Removed (green): {len(first_fail_match) - len(first_fail_filtered)}")
    
    return middle_success_filtered, first_fail_filtered

def find_match_results(
    first_success_match: List[ComparisonResult],
    middle_fail_match: List[ComparisonResult],
    final_success_match: List[ComparisonResult]
) -> Tuple[List[ComparisonResult], List[ComparisonResult]]:
    from termcolor import colored
    # Crear sets para identificar las comparaciones a excluir
    # final_comparisons = {(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in final_success_match}
    # print(len(first_success_match)), print(len(middle_fail_match)), print(len(final_success_match))
    # print([(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in first_success_match])
    # print(len(first_success_match))
    # print([(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in middle_fail_match])
    # print(len(middle_fail_match))
    # print([(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in final_success_match])
    # print(len(final_success_match))
    # Paso 1: Filtrar middle_fail_match (quitar las que están en final)
    middle_filtered = [match for match in middle_fail_match 
                      if (match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) ]
    # Paso 2: Crear set de las que quedaron en middle después del filtrado
    middle_filtered_comparisons = {(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in middle_filtered}
    # Paso 3: Filtrar first_success_match (quitar las que quedaron en middle filtrado)
    first_filtered = [match for match in first_success_match 
                     if (match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) not in middle_filtered_comparisons]
    # Crear set de las comparaciones que quedaron en first_filtered para colorear
    first_filtered_set = {(match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original) for match in first_filtered}

    print("\n\n=== FIRST SUCCESS MATCH COMPLETE LIST (green=kept, red=removed) ===")
    for match in first_success_match:
        comparison_tuple = (match.comparison.brand_1.processed.original, match.comparison.brand_2.processed.original)
        text = f"{match.comparison.brand_1.processed.original} vs {match.comparison.brand_2.processed.original}"
        if comparison_tuple in first_filtered_set:
            print(colored(text, 'green'))
        else:
            print(colored(text, 'red'))
    print(f"\nTotal: {len(first_success_match)} | Kept: {len(first_filtered)} | Removed: {len(first_success_match) - len(first_filtered)}")
if __name__ == "__main__":
    main()

