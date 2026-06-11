

# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "none",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "random_forest",
        "params": {
            "n_estimators": 50,
            "max_depth": None},
    }
# EVOLVE-BLOCK-END
