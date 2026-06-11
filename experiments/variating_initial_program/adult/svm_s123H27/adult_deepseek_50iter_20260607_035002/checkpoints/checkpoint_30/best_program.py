# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "random_forest",
        "params": {
            "n_estimators": 200,
            "max_depth": 10,
            "min_samples_split": 5,
            "min_samples_leaf": 2,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END