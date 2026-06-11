# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "select_k_best",
        "feature_selection_k": "all",
        "model": "random_forest",
        "params": {
            "n_estimators": 200,
            "max_depth": 10,
            "min_samples_split": 2,
            "min_samples_leaf": 4,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END