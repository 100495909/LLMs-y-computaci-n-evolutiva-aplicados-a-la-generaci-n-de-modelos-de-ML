# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "svm",
        "params": {
            "C": 100.0,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END