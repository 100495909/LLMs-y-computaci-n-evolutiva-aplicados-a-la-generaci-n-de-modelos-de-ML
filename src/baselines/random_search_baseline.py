import argparse
import csv
import json
import multiprocessing
import queue
import random
import sys
import time
from datetime import datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.datasets import (
    available_datasets,
    dataset_required_message,
    load_dataset_split,
    normalize_dataset_name,
)
from src.evaluation.evaluator import evaluate_pipeline, evaluate_pipeline_on_test
from src.pipeline.builder import build_pipeline
from src.pipeline.search_space import SEARCH_SPACE


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", default=None)
    parser.add_argument("--evaluations", type=int, default=50)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument(
        "--create-run-dir",
        action="store_true",
        help="Crea una subcarpeta automatica dentro de --output-dir para esta ejecucion.",
    )
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    args.dataset = normalize_dataset_name(args.dataset)
    if args.dataset not in available_datasets():
        raise SystemExit(dataset_required_message())
    if args.evaluations < 1:
        raise SystemExit("--evaluations debe ser >= 1")
    if args.timeout < 1:
        raise SystemExit("--timeout debe ser >= 1")

    random.seed(args.seed)
    _, _, _, _, dataset_info, split_info = load_dataset_split(args.dataset)

    output_dir = build_output_dir(args)
    output_dir.mkdir(parents=True, exist_ok=True)
    created_at = datetime.now().isoformat(timespec="seconds")

    rows = []
    best = None
    best_config = None
    best_bac_accumulated = 0.0

    start_time = time.perf_counter()
    for iteration in range(args.evaluations):
        print(f"Evaluation {iteration + 1}/{args.evaluations}", flush=True)
        config = sample_pipeline_config()
        eval_start = time.perf_counter()
        metrics, status, error = evaluate_config_with_timeout(
            config=config,
            dataset_name=args.dataset,
            timeout_seconds=args.timeout,
        )
        eval_seconds = time.perf_counter() - eval_start
        current_bac = metrics.get("balanced_accuracy", 0.0)
        best_bac_accumulated = max(best_bac_accumulated, current_bac)

        row = {
            "iteration": iteration,
            "combined_score": current_bac,
            "accuracy": metrics.get("accuracy", 0.0),
            "accuracy_std": metrics.get("accuracy_std", 0.0),
            "balanced_accuracy": current_bac,
            "balanced_accuracy_std": metrics.get("balanced_accuracy_std", 0.0),
            "best_bac_accumulated": best_bac_accumulated,
            "status": status,
            "error": error,
            "eval_seconds": eval_seconds,
            "config": repr(config),
        }
        rows.append(row)

        if status == "ok" and (
            best is None or row["combined_score"] > best["combined_score"]
        ):
            best = row
            best_config = config
    elapsed_seconds = time.perf_counter() - start_time
    test_metrics = evaluate_best_config_on_test(args.dataset, best_config) if best_config else None

    summary_path = output_dir / "summary.csv"
    with summary_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    write_experiment_metadata(
        output_dir=output_dir,
        args=args,
        dataset_info=dataset_info,
        created_at=created_at,
        elapsed_seconds=elapsed_seconds,
        best=best,
        best_config=best_config,
        split_info=split_info,
        test_metrics=test_metrics,
    )

    print(f"Saved summary to {summary_path}")
    print("Best candidate:")
    print(best)
    print("Test metrics:", test_metrics)
    print("Experiment duration:", format_duration(elapsed_seconds))


def build_output_dir(args):
    if args.output_dir and not args.create_run_dir:
        return Path(args.output_dir)

    base_dir = Path(args.output_dir) if args.output_dir else Path("experiments")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_name = f"{args.dataset}_random_{args.evaluations}eval_seed{args.seed}_{timestamp}"
    return base_dir / run_name


def write_experiment_metadata(
    output_dir,
    args,
    dataset_info,
    created_at,
    elapsed_seconds,
    best,
    best_config,
    split_info,
    test_metrics,
):
    metadata = {
        "method": "random_search",
        "dataset": dataset_info,
        "split": split_info,
        "config": None,
        "iterations": args.evaluations,
        "evaluations": args.evaluations,
        "seed": args.seed,
        "timeout_seconds": args.timeout,
        "output_dir": str(output_dir),
        "created_at": created_at,
        "duration_seconds": elapsed_seconds,
        "duration": format_duration(elapsed_seconds),
        "train_metrics": (
            {
                "combined_score": best["combined_score"],
                "accuracy": best["accuracy"],
                "accuracy_std": best["accuracy_std"],
                "balanced_accuracy": best["balanced_accuracy"],
                "balanced_accuracy_std": best["balanced_accuracy_std"],
            }
            if best
            else None
        ),
        "best_config": best_config,
        "test_metrics": test_metrics,
    }

    metadata_path = output_dir / "experiment_metadata.json"
    with metadata_path.open("w") as f:
        json.dump(metadata, f, indent=2)


def format_duration(seconds):
    minutes, remaining_seconds = divmod(seconds, 60)
    hours, minutes = divmod(int(minutes), 60)

    if hours:
        return f"{hours}h {minutes}m {remaining_seconds:.2f}s"
    if minutes:
        return f"{minutes}m {remaining_seconds:.2f}s"
    return f"{remaining_seconds:.2f}s"


def sample_pipeline_config():
    model_name = random.choice(list(SEARCH_SPACE["models"]))
    model_space = SEARCH_SPACE["models"][model_name]

    return {
        "imputer": random.choice(SEARCH_SPACE["imputer"]),
        "scaler": random.choice(SEARCH_SPACE["scaler"]),
        "encoder": random.choice(SEARCH_SPACE["encoder"]),
        "transformation": random.choice(SEARCH_SPACE["transformation"]),
        "feature_selection": random.choice(SEARCH_SPACE["feature_selection"]),
        "feature_selection_k": random.choice(SEARCH_SPACE["feature_selection_k"]),
        "model": model_name,
        "params": {
            param_name: random.choice(values)
            for param_name, values in model_space.items()
        },
    }


def evaluate_config_with_timeout(config, dataset_name, timeout_seconds):
    ctx = multiprocessing.get_context("spawn")
    result_queue = ctx.Queue()
    process = ctx.Process(
        target=_evaluate_config_worker,
        args=(config, dataset_name, result_queue),
    )

    process.start()
    process.join(timeout_seconds)

    if process.is_alive():
        process.terminate()
        process.join()
        return {}, "timeout", f"Evaluation exceeded {timeout_seconds}s"

    try:
        result = result_queue.get(timeout=5)
    except queue.Empty:
        return {}, "error", "Evaluation process finished without returning metrics"

    if result["status"] != "ok":
        return {}, result["status"], result["error"]

    return result["metrics"], "ok", ""


def _evaluate_config_worker(config, dataset_name, queue):
    try:
        X_train, _, y_train, _, _, _ = load_dataset_split(dataset_name)
        pipeline = build_pipeline(config)
        metrics = evaluate_pipeline(pipeline, X_train, y_train)
        queue.put({"status": "ok", "metrics": metrics, "error": ""})
    except Exception as exc:
        queue.put(
            {
                "status": "error",
                "metrics": {},
                "error": f"{type(exc).__name__}: {exc}",
            }
        )


def evaluate_best_config_on_test(dataset_name, config):
    X_train, X_test, y_train, y_test, _, _ = load_dataset_split(dataset_name)
    pipeline = build_pipeline(config)
    return evaluate_pipeline_on_test(pipeline, X_train, y_train, X_test, y_test)


if __name__ == "__main__":
    main()
