

# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "none",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": 3,
        "model": "svm",
        "params": {
            "C": 10.0,
            "kernel": "rbf",
            "gamma": "auto",
            "class_weight": None,
        },
    }
# EVOLVE-BLOCK-END
