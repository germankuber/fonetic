import json
from typing import List
from models import AlgorithmResults

def export_algorithm_results_to_json(algorithm_results: List[AlgorithmResults], output_path: str):
    """
    Export a list of AlgorithmResults to a structured JSON file, including details of positive/negative matches and non-matches.
    """
    export_data = []
    for algo in algorithm_results:
        algo_dict = {
            "algorithm": algo.name,
            "thresholds": []
        }
        for group in algo.results:
            total = len(group.results)
            positives = group.positive_total()
            negatives = group.negative_total()
            positive_matches = group.positive_match_count()
            negative_matches = group.negative_match_count()
            # List of positives that matched
            positives_matched = [
                {
                    "brand_1": r.comparison.brand_1.processed.original,
                    "brand_2": r.comparison.brand_2.processed.original,
                    "similarity": r.similarity
                }
                for r in group.results if r.should_be.name == "Positive" and r.is_match
            ]
            # List of positives that did NOT match
            positives_not_matched = [
                {
                    "brand_1": r.comparison.brand_1.processed.original,
                    "brand_2": r.comparison.brand_2.processed.original,
                    "similarity": r.similarity
                }
                for r in group.results if r.should_be.name == "Positive" and not r.is_match
            ]
            # List of negatives that matched (should not match)
            negatives_matched = [
                {
                    "brand_1": r.comparison.brand_1.processed.original,
                    "brand_2": r.comparison.brand_2.processed.original,
                    "similarity": r.similarity
                }
                for r in group.results if r.should_be.name == "Negative" and r.is_match
            ]
            # List of negatives that did NOT match (correct)
            negatives_not_matched = [
                {
                    "brand_1": r.comparison.brand_1.processed.original,
                    "brand_2": r.comparison.brand_2.processed.original,
                    "similarity": r.similarity
                }
                for r in group.results if r.should_be.name == "Negative" and not r.is_match
            ]
            algo_dict["thresholds"].append({
                "threshold": group.threshold,
                "total": total,
                "matches": positive_matches + negative_matches,
                "positives": positive_matches,
                "positives_total": positives,
                "positives_percent": round(group.positive_percentage(), 2),
                "negatives": negative_matches,
                "negatives_total": negatives,
                "negatives_percent": round(group.negative_percentage(), 2),
                "positives_matched": positives_matched,
                "positives_not_matched": positives_not_matched,
                "negatives_matched": negatives_matched,
                "negatives_not_matched": negatives_not_matched
            })
        export_data.append(algo_dict)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)

