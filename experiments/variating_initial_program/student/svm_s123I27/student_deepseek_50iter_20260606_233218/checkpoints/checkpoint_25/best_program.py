# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": 5,
        "model": "svm",
        "params": {
            "C": 10.0,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END