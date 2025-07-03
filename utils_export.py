# utils_export.py
# Utilidades para exportar y resumen de resultados fonéticos
from typing import List, Tuple, Callable
from models import Comparison, PhoneticComparisonResult, ComparisonResult, ComparisonShouldBe, ThresholdResultsGroup

def export_all_results_to_excel(all_results_by_algo, filename="phonetic_results.xlsx"):
    import pandas as pd
    with pd.ExcelWriter(filename) as writer:
        rows = []
        summary_rows = []
        for algo_name, all_results in all_results_by_algo.items():
            for group in all_results:
                incorrect_positives = sum(1 for r in group.results if r.should_be.name == 'Positive' and not r.is_match)
                incorrect_negatives = sum(1 for r in group.results if r.should_be.name == 'Negative' and not r.is_match)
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

def save_structured_results_json(all_structured_results, filename="phonetic_structured_results.json"):
    import json
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(all_structured_results, f, ensure_ascii=False)

def get_structured_results_for_json(comparisons: List[Comparison], algorithms: List[Tuple[str, Callable]]) -> list:
    structured_results = []
    for algo_name, algo_fn in algorithms:
        thresholds = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
        for threshold in thresholds:
            threshold_results = []
            for comparison in comparisons:
                result = algo_fn(comparison.brand_1.phonetic, comparison.brand_2.phonetic)
                similarity = result.get_similarity()
                result_obj = ComparisonResult(
                    comparison=comparison,
                    threshold=threshold,
                    similarity=similarity,
                    should_be=comparison.comparison_should_be
                )
                threshold_results.append(result_obj)
            total = len(threshold_results)
            matches = sum(1 for r in threshold_results if r.is_match)
            non_matches = total - matches
            match_pct = (matches / total * 100) if total else 0.0
            non_match_pct = (non_matches / total * 100) if total else 0.0
            positive_total = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive)
            positive_matches = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match)
            positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
            negative_total = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Negative)
            negative_matches = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Negative and r.is_match)
            negative_pct = (negative_matches / negative_total * 100) if negative_total else 0.0
            group_tmp = ThresholdResultsGroup(threshold=threshold, results=threshold_results, algorithms=[algo_name])
            pos_no_match = [[p.brand_1, p.brand_2] for p in group_tmp.positive_non_matches()]
            pos_yes_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                             for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match]
            neg_no_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                            for r in threshold_results if r.should_be == ComparisonShouldBe.Negative and not r.is_match]
            neg_yes_match = [[p.brand_1, p.brand_2] for p in group_tmp.negative_non_matches()]
            structured_results.append({
                "threshold": threshold,
                "algorithm": algo_name,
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
    return structured_results

def export_threshold_groups_to_json(groups: List[ThresholdResultsGroup], algorithm_name: str, filename: str):
    import json
    export = []
    for group in groups:
        pos_no_match = [[p.brand_1, p.brand_2] for p in group.positive_non_matches()]
        pos_yes_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                         for r in group.results if r.should_be == ComparisonShouldBe.Positive and r.is_match]
        neg_no_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                        for r in group.results if r.should_be == ComparisonShouldBe.Negative and not r.is_match]
        neg_yes_match = [[p.brand_1, p.brand_2] for p in group.negative_non_matches()]
        export.append({
            "threshold": group.threshold,
            "algorithm": algorithm_name,
            "total": len(group.results),
            "matches": sum(1 for r in group.results if r.is_match),
            "match_pct": group.positive_match_count() + group.negative_match_count() / len(group.results) * 100 if group.results else 0.0,
            "positive_total": group.positive_total(),
            "positive_matches": group.positive_match_count(),
            "positive_pct": group.positive_percentage(),
            "negative_total": group.negative_total(),
            "negative_matches": group.negative_match_count(),
            "negative_pct": group.negative_percentage(),
            "POS_NO_MATCH": pos_no_match,
            "POS_YES_MATCH": pos_yes_match,
            "NEG_NO_MATCH": neg_no_match,
            "NEG_YES_MATCH": neg_yes_match
        })
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False)

def export_all_algorithms_to_json(all_results_by_algo: dict, filename: str):
    import json
    export = []
    for algo_name, groups in all_results_by_algo.items():
        for group in groups:
            pos_no_match = [[p.brand_1, p.brand_2] for p in group.positive_non_matches()]
            pos_yes_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                             for r in group.results if r.should_be == ComparisonShouldBe.Positive and r.is_match]
            neg_no_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                            for r in group.results if r.should_be == ComparisonShouldBe.Negative and not r.is_match]
            neg_yes_match = [[p.brand_1, p.brand_2] for p in group.negative_non_matches()]
            export.append({
                "threshold": group.threshold,
                "algorithm": algo_name,
                "total": len(group.results),
                "matches": sum(1 for r in group.results if r.is_match),
                "match_pct": (group.positive_match_count() + group.negative_match_count()) / len(group.results) * 100 if group.results else 0.0,
                "positive_total": group.positive_total(),
                "positive_matches": group.positive_match_count(),
                "positive_pct": group.positive_percentage(),
                "negative_total": group.negative_total(),
                "negative_matches": group.negative_match_count(),
                "negative_pct": group.negative_percentage(),
                "POS_NO_MATCH": pos_no_match,
                "POS_YES_MATCH": pos_yes_match,
                "NEG_NO_MATCH": neg_no_match,
                "NEG_YES_MATCH": neg_yes_match
            })
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(export, f, ensure_ascii=False)
def print_algorithm_results_summary(
    threshold_groups: List[ThresholdResultsGroup],
    algorithm_name: str
):
    """
    Imprime el resumen y estructura los resultados para JSON.
    """
    all_structured_results = []
    for group in threshold_groups:
        threshold_results = group.results
        threshold = group.threshold
        total = len(threshold_results)
        matches = sum(1 for r in threshold_results if r.is_match)
        non_matches = total - matches
        match_pct = (matches / total * 100) if total else 0.0
        non_match_pct = (non_matches / total * 100) if total else 0.0
        positive_total = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive)
        positive_matches = sum(1 for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match)
        positive_pct = (positive_matches / positive_total * 100) if positive_total else 0.0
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
        group_tmp = group
        pos_no_match = [[p.brand_1, p.brand_2] for p in group_tmp.positive_non_matches()]
        pos_yes_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                         for r in threshold_results if r.should_be == ComparisonShouldBe.Positive and r.is_match]
        neg_no_match = [[r.comparison.brand_1.processed.original, r.comparison.brand_2.processed.original]
                        for r in threshold_results if r.should_be == ComparisonShouldBe.Negative and not r.is_match]
        neg_yes_match = [[p.brand_1, p.brand_2] for p in group_tmp.negative_non_matches()]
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
    save_structured_results_json(all_structured_results)

