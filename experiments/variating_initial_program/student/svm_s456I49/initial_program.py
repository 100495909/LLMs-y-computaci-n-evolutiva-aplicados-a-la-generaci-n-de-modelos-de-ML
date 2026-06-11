

# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "none",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "svm",
        "params": {
            "C": 0.1,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END
