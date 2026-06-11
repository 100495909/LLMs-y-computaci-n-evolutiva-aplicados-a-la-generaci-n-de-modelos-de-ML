# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "mlp",
        "params": {
            "hidden_layer_sizes": (100, 50),
            "activation": "tanh",
            "alpha": 0.0001,
            "learning_rate_init": 0.001,
            "max_iter": 500,
        },
    }
# EVOLVE-BLOCK-END