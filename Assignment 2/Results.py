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


def dataset_for(result):
    if "question_type" in result:
        return "Premade"
    if "query_style" in result:
        return "Generated"
    return "Unclassified"


def question_group_for(result):
    if dataset_for(result) == "Premade":
        return result.get("question_type", "unspecified")
    if dataset_for(result) == "Generated":
        return result.get("query_style", "unspecified")
    return "unspecified"


def metric_values(results):
    values = {metric: [] for metric in METRICS}
    for result in results:
        scores = result.get("ragas_scores", {})
        if not isinstance(scores, dict):
            continue
        for metric in METRICS:
            score = scores.get(metric)
            value = score.get("value") if isinstance(score, dict) else None
            if isinstance(value, (int, float)) and math.isfinite(value):
                values[metric].append(value)
    return values


def short_query(result, max_length=100):
    query = " ".join(str(result.get("query", "")).split())
    if len(query) > max_length:
        return query[: max_length - 3] + "..."
    return query


def print_analysis(title, results, show_examples=False):
    print(f"\n{title} (n={len(results)})")
    values = metric_values(results)
    averages = {}
    for metric, scores in values.items():
        if scores:
            averages[metric] = sum(scores) / len(scores)
            print(
                f"  {metric}: average={averages[metric]:.3f} "
                f"({len(scores)} scored)"
            )
        else:
            print(f"  {metric}: no scores")

    if averages:
        strongest = max(averages, key=averages.get)
        weakest = min(averages, key=averages.get)
        print(
            f"  Highest metric average: {strongest} ({averages[strongest]:.3f})"
        )
        print(f"  Lowest metric average: {weakest} ({averages[weakest]:.3f})")

    latencies = [
        result["latency_ms"]
        for result in results
        if isinstance(result.get("latency_ms"), (int, float))
        and math.isfinite(result["latency_ms"])
    ]
    if latencies:
        print(f"  Average latency: {sum(latencies) / len(latencies):.1f} ms")

    if show_examples and values["answer_accuracy"]:
        scored_results = [
            (result["ragas_scores"]["answer_accuracy"]["value"], result)
            for result in results
            if isinstance(result.get("ragas_scores"), dict)
            and isinstance(result["ragas_scores"].get("answer_accuracy"), dict)
            and isinstance(
                result["ragas_scores"]["answer_accuracy"].get("value"),
                (int, float),
            )
        ]
        lowest_score, lowest_result = min(scored_results, key=lambda item: item[0])
        highest_score, highest_result = max(scored_results, key=lambda item: item[0])
        print(
            f"  Lowest answer-accuracy example ({lowest_score:.3f}): "
            f"{short_query(lowest_result)}"
        )
        print(
            f"  Highest answer-accuracy example ({highest_score:.3f}): "
            f"{short_query(highest_result)}"
        )


def main():
    results = load_results()
    if not results:
        raise ValueError(f"No results found in {RESULTS_PATH}")

    print(f"Loaded {len(results)} results from {RESULTS_PATH.name}")
    for dataset in ("Premade", "Generated", "Unclassified"):
        dataset_results = [
            result for result in results if dataset_for(result) == dataset
        ]
        if not dataset_results:
            continue

        print_analysis(dataset, dataset_results, show_examples=True)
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