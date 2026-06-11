# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "none",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "logistic_regression",
        "params": {
            "C": 1.0,
            "max_iter": 1000,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END