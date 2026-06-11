
# Pipeline = (P, T, S, M, H(M))
# P: Imputer, Scaler y Encoder
# S: Transformación.
# R: Selección de variables.
# M: Modelo.
# H(M): Hiperparámetros según el modelo.

SEARCH_SPACE = {
    "imputer": ["mean", "median"],
    "scaler": ["none", "standard", "minmax"],
    "encoder": ["onehot", "ordinal"],
    "transformation": ["none", "polynomial_features", "quantile_uniform"],
    "feature_selection": ["none", "select_k_best"],
    "feature_selection_k": [3, 5, 10, "all"],
    "models": {
        "logistic_regression": {
            "C": [0.01, 0.1, 1.0, 10.0, 100.0],
            "max_iter": [300, 500, 1000],
            "class_weight": [None, "balanced"],
        },
        "random_forest": {
            "n_estimators": [50, 100, 200, 300],
            "max_depth": [None, 3, 5, 10, 20],
            "min_samples_split": [2, 5, 10],
            "min_samples_leaf": [1, 2, 4],
            "class_weight": [None, "balanced"],
        },
        "svm": {
            "C": [0.01, 0.1, 1.0, 10.0, 100.0],
            "kernel": ["linear", "rbf"],
            "gamma": ["scale", "auto"],
            "class_weight": [None, "balanced"],
        },
        "mlp": {
            "hidden_layer_sizes": [(50,), (100,), (50, 50), (100, 50)],
            "activation": ["relu", "tanh"],
            "alpha": [0.0001, 0.001, 0.01],
            "learning_rate_init": [0.001, 0.01],
            "max_iter": [300, 500],
        },
        "xgboost": {
            "n_estimators": [50, 100, 200, 300],
            "max_depth": [3, 5, 7],
            "learning_rate": [0.01, 0.05, 0.1, 0.2],
            "subsample": [0.8, 1.0],
            "colsample_bytree": [0.8, 1.0],
        },
    },
}


class InvalidPipelineConfig(ValueError):
    pass


def validate_pipeline_config(config):
    if not isinstance(config, dict):
        raise InvalidPipelineConfig("Pipeline config must be a dictionary.")

    required_keys = {
        "imputer",
        "scaler",
        "encoder",
        "transformation",
        "feature_selection",
        "feature_selection_k",
        "model",
        "params",
    }
    missing = required_keys - set(config)
    if missing:
        raise InvalidPipelineConfig(f"Missing required keys: {sorted(missing)}")

    if config["imputer"] not in SEARCH_SPACE["imputer"]:
        raise InvalidPipelineConfig(f"Invalid imputer: {config['imputer']}")

    if config["scaler"] not in SEARCH_SPACE["scaler"]:
        raise InvalidPipelineConfig(f"Invalid scaler: {config['scaler']}")

    if config["encoder"] not in SEARCH_SPACE["encoder"]:
        raise InvalidPipelineConfig(f"Invalid encoder: {config['encoder']}")

    if config["transformation"] not in SEARCH_SPACE["transformation"]:
        raise InvalidPipelineConfig(
            f"Invalid transformation: {config['transformation']}"
        )

    if config["feature_selection"] not in SEARCH_SPACE["feature_selection"]:
        raise InvalidPipelineConfig(
            f"Invalid feature_selection: {config['feature_selection']}"
        )

    if config["feature_selection_k"] not in SEARCH_SPACE["feature_selection_k"]:
        raise InvalidPipelineConfig(
            f"Invalid feature_selection_k: {config['feature_selection_k']}"
        )

    model_name = config["model"]
    if model_name not in SEARCH_SPACE["models"]:
        raise InvalidPipelineConfig(f"Invalid model: {model_name}")

    if not isinstance(config["params"], dict):
        raise InvalidPipelineConfig("params must be a dictionary.")

    allowed_params = SEARCH_SPACE["models"][model_name]
    for param_name, param_value in config["params"].items():
        if param_name not in allowed_params:
            raise InvalidPipelineConfig(
                f"Invalid parameter for {model_name}: {param_name}"
            )
        if param_value not in allowed_params[param_name]:
            raise InvalidPipelineConfig(
                f"Invalid value for {model_name}.{param_name}: {param_value}"
            )

    return config
