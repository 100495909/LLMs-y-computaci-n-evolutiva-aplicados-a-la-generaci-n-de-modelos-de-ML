

# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "none",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": 5,
        "model": "svm",
        "params": {
            "C": 0.01,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": None,
        },
    }
# EVOLVE-BLOCK-END
