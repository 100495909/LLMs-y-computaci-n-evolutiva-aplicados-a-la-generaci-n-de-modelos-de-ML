import importlib.util
import os

from src.data.datasets import dataset_required_message, load_dataset_split
from src.evaluation.evaluator import evaluate_pipeline
from src.pipeline.builder import build_pipeline
from src.pipeline.search_space import InvalidPipelineConfig


MODEL_IDS = {
    "logistic_regression": 0.0,
    "random_forest": 1.0,
    "svm": 2.0,
    "mlp": 3.0,
    "xgboost": 4.0,
}


def evaluate(program_path):
    config = None
    try:
        module = _load_program(program_path)
        config = module.get_pipeline_config()
        dataset_name = os.environ.get("AUTOML_DATASET")
        if dataset_name is None:
            raise ValueError(dataset_required_message())

        X_train, _, y_train, _, dataset_info, _ = load_dataset_split(dataset_name)
        pipeline = build_pipeline(config)
        metrics = evaluate_pipeline(pipeline, X_train, y_train)

        return {
            "combined_score": metrics["balanced_accuracy"],
            "accuracy": metrics["accuracy"],
            "accuracy_std": metrics["accuracy_std"],
            "balanced_accuracy": metrics["balanced_accuracy"],
            "balanced_accuracy_std": metrics["balanced_accuracy_std"],
            "valid_pipeline": 1.0,
            "model_id": MODEL_IDS[config["model"]],
            "n_samples": len(X_train),
            "n_features": dataset_info["n_features"],
        }
    except InvalidPipelineConfig as exc:
        return {
            "combined_score": 0.0,
            "balanced_accuracy": 0.0,
            "valid_pipeline": 0.0,
            "model_id": _get_model_id(config),
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "combined_score": 0.0,
            "balanced_accuracy": 0.0,
            "valid_pipeline": 0.0,
            "model_id": _get_model_id(config),
            "error": type(exc).__name__ + ": " + str(exc),
        }


def _get_model_id(config):
    if not isinstance(config, dict):
        return -1.0
    return MODEL_IDS.get(config.get("model"), -1.0)


def _load_program(program_path):
    spec = importlib.util.spec_from_file_location("candidate_pipeline", program_path)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load candidate program.")

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
