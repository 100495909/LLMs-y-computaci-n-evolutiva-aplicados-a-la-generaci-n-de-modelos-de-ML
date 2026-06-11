# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "mlp",
        "params": {
            "hidden_layer_sizes": (100, 50),
            "activation": "relu",
            "alpha": 0.0001,
            "learning_rate_init": 0.01,
            "max_iter": 500,
        },
    }
# EVOLVE-BLOCK-END