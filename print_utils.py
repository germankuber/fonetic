from typing import List
from models import AlgorithmResults, ComparisonShouldBe


def print_summary_line(threshold, matches, total, match_pct, positive_matches, positive_total, positive_pct, negative_matches, negative_total, negative_pct, algorithm_name):
    from termcolor import colored
    matches_colored = colored(str(matches).rjust(2), 'green')
    total_str = str(total).ljust(2)
    match_pct_str = f"{match_pct:6.2f}%"
    positive_matches_colored = colored(str(positive_matches).rjust(2), 'green')
    positive_total_str = str(positive_total).ljust(2)
    positive_pct_str = f"{positive_pct:6.2f}%"
    negative_matches_colored = colored(str(negative_matches).rjust(2), 'cyan')
    negative_total_str = str(negative_total).ljust(2)
    negative_pct_str = f"{negative_pct:6.2f}%"
    resumen = (
        f"Resumen - Threshold: {str(threshold).ljust(4)} | "
        f"Total: Matches: {matches_colored}/{total_str} ({match_pct_str}) | "
        f"Positivos: {positive_matches_colored}/{positive_total_str} ({positive_pct_str}) | "
        f"Negativos: {negative_matches_colored}/{negative_total_str} ({negative_pct_str}) | "
        f"Algoritmo: {algorithm_name}"
    )
    print(resumen)
def print_all_algorithm_summaries(all_algorithm_results: List[AlgorithmResults]):
    all_algorithm_results = list(all_algorithm_results)
    # Usar el total de comparaciones del primer grupo de resultados
    if all_algorithm_results and all_algorithm_results[0].results:
        total = len(all_algorithm_results[0].results[0].results)
    else:
        total = 0
    for algo_results in all_algorithm_results:
        for group in algo_results.results:
            threshold = group.threshold
            # matches: cantidad de resultados donde is_match es True (igual que en el print manual)
            matches = sum(1 for r in group.results if r.is_match)
            # matches positivos: should_be==Positive and is_match==True
            positive_matches = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Positive and r.is_match)
            positive_total = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Positive)
            positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
            # matches negativos: should_be==Negative and is_match==True
            negative_matches = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Negative and r.is_match)
            negative_total = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Negative)
            negative_pct = (negative_matches / negative_total * 100) if negative_total else 0.0
            match_pct = (matches / total * 100) if total else 0.0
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
                algo_results.name
            )

def print_best_option_summary(all_algorithm_results):
    best_option = None
    best_score = -float('inf')
    # Usar el total de comparaciones del primer grupo de resultados
    if all_algorithm_results and all_algorithm_results[0].results:
        total = len(all_algorithm_results[0].results[0].results)
    else:
        total = 0
    for algo_results in all_algorithm_results:
        for group in algo_results.results:
            pos_pct = group.positive_percentage()
            neg_pct = group.negative_percentage()
            score = pos_pct + 0.5 * neg_pct
            if score > best_score:
                best_score = score
                best_option = (algo_results.name, group.threshold, pos_pct, neg_pct)
    if best_option:
        print("\nBest option:")
        best_algo, best_threshold, _, _ = best_option
        for algo_results in all_algorithm_results:
            if algo_results.name == best_algo:
                for group in algo_results.results:
                    if group.threshold == best_threshold:
                        # matches: cantidad de resultados donde is_match es True (igual que en el print manual)
                        matches = sum(1 for r in group.results if r.is_match)
                        # matches positivos: should_be==Positive and is_match==True
                        positive_matches = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Positive and r.is_match)
                        positive_total = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Positive)
                        positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
                        # matches negativos: should_be==Negative and is_match==True
                        negative_matches = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Negative and r.is_match)
                        negative_total = sum(1 for r in group.results if r.should_be == ComparisonShouldBe.Negative)
                        negative_pct = (negative_matches / negative_total * 100) if negative_total else 0.0
                        match_pct = (matches / total * 100) if total else 0.0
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

def print_summary(all_algorithm_results: List[AlgorithmResults]):
    print_all_algorithm_summaries(all_algorithm_results)
    print_best_option_summary(all_algorithm_results)