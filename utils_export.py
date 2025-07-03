import json
from typing import List
from models import AlgorithmResults

def export_algorithm_results_to_json(algorithm_results: List[AlgorithmResults], output_path: str):
    """
    Export a list of AlgorithmResults to a structured JSON file.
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
            })
        export_data.append(algo_dict)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)

