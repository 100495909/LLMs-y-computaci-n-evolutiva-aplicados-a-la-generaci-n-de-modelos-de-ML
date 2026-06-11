import argparse
import importlib.util
import json
import logging
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from openevolve.api import run_evolution

from src.data.datasets import (
    available_datasets,
    dataset_required_message,
    load_dataset_split,
    normalize_dataset_name,
)
from src.evaluation.evaluator import evaluate_pipeline_on_test
from src.pipeline.builder import build_pipeline
from src.pipeline.search_space import SEARCH_SPACE
from src.semantic.dataset_profiler import build_dataset_profile
from src.semantic.semantic_prior import generate_semantic_prior
from src.semantic.semantic_prompt_builder import build_semantic_config


def main():
    configure_console_encoding()
    logging.raiseExceptions = False

    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="evolve/configs/config.deepseek.yaml")
    parser.add_argument("--iterations", type=int, default=None)
    parser.add_argument("--dataset", default=None)
    parser.add_argument("--output-dir", default=None)
    parser.add_argument(
        "--create-run-dir",
        action="store_true",
        help="Crea una subcarpeta automatica dentro de --output-dir para esta ejecucion.",
    )
    parser.add_argument("--initial-program", default="evolve/initial_program.py")
    parser.add_argument(
        "--semantic",
        action="store_true",
    )
    args = parser.parse_args()
    args.dataset = normalize_dataset_name(args.dataset)
    if args.dataset not in available_datasets():
        raise SystemExit(dataset_required_message())
    if args.iterations is not None and args.iterations < 1:
        raise SystemExit("--iterations debe ser >= 1")

    load_dotenv()
    os.environ["AUTOML_DATASET"] = args.dataset

    X_train, X_test, y_train, y_test, dataset_info, split_info = load_dataset_split(args.dataset)
    output_dir = build_output_dir(args)
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    config_to_use = args.config

    if args.semantic:
        config_to_use = prepare_semantic_config(
            base_config_path=args.config,
            output_dir=output_dir,
            X=X_train,
            y=y_train,
            dataset_info=dataset_info,
        )

    write_experiment_metadata(output_dir, args, dataset_info, split_info, config_to_use)

    start_time = time.perf_counter()
    result = run_evolution(
        initial_program=args.initial_program,
        evaluator="evolve/evaluator.py",
        config=config_to_use,
        iterations=args.iterations,
        output_dir=output_dir,
        cleanup=False,
    )
    elapsed_seconds = time.perf_counter() - start_time
    update_experiment_duration(output_dir, elapsed_seconds)
    update_experiment_train_metrics(output_dir, result)
    test_metrics = evaluate_best_program_on_test(
        output_dir=result.output_dir,
        X_train=X_train,
        y_train=y_train,
        X_test=X_test,
        y_test=y_test,
    )
    update_experiment_test_metrics(output_dir, test_metrics)

    print("Best score:", result.best_score)
    print("Best metrics:", result.metrics)
    print("Test metrics:", test_metrics)
    print("Results directory:", result.output_dir)
    print("Experiment duration:", format_duration(elapsed_seconds))


def build_output_dir(args):
    if args.output_dir and not args.create_run_dir:
        return args.output_dir

    base_dir = Path(args.output_dir) if args.output_dir else Path("experiments")
    config_name = Path(args.config).stem.replace("config.", "")
    if args.semantic:
        config_name = f"{config_name}_semantic"
    iterations_label = args.iterations or read_config_max_iterations(args.config) or "config"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_name = f"{args.dataset}_{config_name}_{iterations_label}iter_{timestamp}"
    return str(base_dir / run_name)


def read_config_max_iterations(config_path):
    path = Path(config_path)
    if not path.exists():
        return None

    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("max_iterations:"):
            return stripped.split(":", 1)[1].strip()

    return None


def prepare_semantic_config(base_config_path, output_dir, X, y, dataset_info):
    semantic_output_path = Path(output_dir) / "semantic"
    semantic_output_path.mkdir(parents=True, exist_ok=True)

    dataset_profile = build_dataset_profile(X, y, dataset_info)
    write_json(semantic_output_path / "dataset_profile.json", dataset_profile)

    semantic_prior = generate_semantic_prior(
        dataset_profile=dataset_profile,
        search_space=SEARCH_SPACE,
        config_path=base_config_path,
    )
    write_json(semantic_output_path / "semantic_prior.json", semantic_prior)

    return build_semantic_config(
        base_config_path=base_config_path,
        output_dir=semantic_output_path,
        dataset_profile=dataset_profile,
        semantic_prior=semantic_prior,
    )


def write_json(path, data):
    with Path(path).open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def write_experiment_metadata(output_dir, args, dataset_info, split_info, config_to_use):
    output_path = Path(output_dir)
    config_path = Path(args.config)
    effective_config_path = Path(config_to_use)

    metadata = {
        "dataset": dataset_info,
        "split": split_info,
        "config": str(config_path),
        "effective_config": str(effective_config_path),
        "semantic": args.semantic,
        "iterations": args.iterations,
        "output_dir": str(output_path),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    write_json(output_path / "experiment_metadata.json", metadata)

    if config_path.exists() and config_path.resolve() != (output_path / config_path.name).resolve():
        shutil.copy2(config_path, output_path / config_path.name)


def evaluate_best_program_on_test(output_dir, X_train, y_train, X_test, y_test):
    best_program_path = Path(output_dir) / "best" / "best_program.py"
    module = load_program(best_program_path)
    config = module.get_pipeline_config()
    pipeline = build_pipeline(config)
    return evaluate_pipeline_on_test(pipeline, X_train, y_train, X_test, y_test)


def load_program(program_path):
    spec = importlib.util.spec_from_file_location("best_program", program_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"No se pudo cargar {program_path}")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def update_experiment_duration(output_dir, elapsed_seconds):
    metadata_path = Path(output_dir) / "experiment_metadata.json"
    if metadata_path.exists():
        with metadata_path.open() as f:
            metadata = json.load(f)
    else:
        metadata = {}

    metadata["duration_seconds"] = elapsed_seconds
    metadata["duration"] = format_duration(elapsed_seconds)

    with metadata_path.open("w") as f:
        json.dump(metadata, f, indent=2)


def update_experiment_train_metrics(output_dir, result):
    metadata_path = Path(output_dir) / "experiment_metadata.json"
    if metadata_path.exists():
        with metadata_path.open() as f:
            metadata = json.load(f)
    else:
        metadata = {}

    metrics = result.metrics or {}
    metadata["train_metrics"] = metrics

    with metadata_path.open("w") as f:
        json.dump(metadata, f, indent=2)


def update_experiment_test_metrics(output_dir, test_metrics):
    metadata_path = Path(output_dir) / "experiment_metadata.json"
    if metadata_path.exists():
        with metadata_path.open() as f:
            metadata = json.load(f)
    else:
        metadata = {}

    metadata["test_metrics"] = test_metrics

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


def configure_console_encoding():
    """ Corrige errores de logs de warnings que saltan por la configuración de la consola """
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


if __name__ == "__main__":
    main()
