# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "svm",
        "params": {
            "C": 1.0,
            "kernel": "rbf",
            "gamma": "scale",
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END