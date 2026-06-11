# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "logistic_regression",
        "params": {
            "C": 10.0,
            "max_iter": 1000,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END