

# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "minmax",
        "encoder": "ordinal",
        "transformation": "none",
        "feature_selection": "none",
        "feature_selection_k": 10,
        "model": "svm",
        "params": {
            "C": 0.1,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": None,
        },
    }
# EVOLVE-BLOCK-END
