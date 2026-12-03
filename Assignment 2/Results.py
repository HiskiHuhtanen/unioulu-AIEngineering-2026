import json
import math
from pathlib import Path


RESULTS_PATH = Path(__file__).with_name("results.jsonl")
METRICS = (
    "context_precision",
    "faithfulness",
    "answer_accuracy",
    "summary_score",
)


def dataset_for(result):
    if "question_type" in result:
        return "Manual"
    if "query_style" in result:
        return "Ragas-generated"
    return "Unclassified"


def question_group_for(result):
    if dataset_for(result) == "Manual":
        return result.get("question_type", "unspecified")
    if dataset_for(result) == "Ragas-generated":
        return result.get("query_style", "unspecified")
    return "unspecified"


def load_results():
    results = []
    with RESULTS_PATH.open(encoding="utf-8") as results_file:
        for line_number, line in enumerate(results_file, start=1):
            if not line.strip():
                continue
            try:
                result = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on line {line_number} of {RESULTS_PATH}"
                ) from error
            if not isinstance(result, dict):
                raise ValueError(
                    f"Expected a JSON object on line {line_number} of {RESULTS_PATH}"
                )
            results.append(result)
    return results


def metric_values(results):
    values = {metric: [] for metric in METRICS}
    for result in results:
        scores = result.get("ragas_scores", {})
        if not isinstance(scores, dict):
            continue
        for metric in METRICS:
            score = scores.get(metric)
            value = score.get("value") if isinstance(score, dict) else None
            if (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
            ):
                values[metric].append(value)
    return values


def print_analysis(title, results):
    print(f"\n{title} (n={len(results)})")
    values = metric_values(results)
    for metric, scores in values.items():
        if scores:
            print(
                f"  {metric}: average={sum(scores) / len(scores):.3f} "
                f"({len(scores)} scored)"
            )
        else:
            print(f"  {metric}: n=0/{len(results)} scored")

    latencies = [
        result["latency_ms"]
        for result in results
        if isinstance(result.get("latency_ms"), (int, float))
        and not isinstance(result["latency_ms"], bool)
        and math.isfinite(result["latency_ms"])
    ]
    if latencies:
        print(
            f"  Latency: n={len(latencies)}, "
            f"average={sum(latencies) / len(latencies):.1f} ms"
        )


def main():
    results = load_results()
    if not results:
        raise ValueError(f"No results found in {RESULTS_PATH}")

    print(f"Loaded {len(results)} results from {RESULTS_PATH.name}")
    for dataset in ("Manual", "Ragas-generated", "Unclassified"):
        dataset_results = [
            result for result in results if dataset_for(result) == dataset
        ]
        if not dataset_results:
            continue
        print_analysis(dataset, dataset_results)
        groups = sorted(
            {question_group_for(result) for result in dataset_results},
            key=str.casefold,
        )
        for group in groups:
            group_results = [
                result
                for result in dataset_results
                if question_group_for(result) == group
            ]
            print_analysis(f"{dataset} / {group}", group_results)


if __name__ == "__main__":
    main()
