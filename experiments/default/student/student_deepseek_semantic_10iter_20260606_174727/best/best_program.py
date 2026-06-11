# EVOLVE-BLOCK-START
def get_pipeline_config():
    # The top performer (0.6763) used random_forest with no transformation and no feature selection.
    # That suggests the dataset benefits from keeping all features and using a robust model.
    # However, our current XGBoost with quantile_uniform + select_k_best scored 0.6689, so adding
    # transformation and feature selection may have removed useful signal or added noise.
    # Let's try random_forest (which was best) but with a slightly different configuration:
    # - Keep quantile_uniform to handle skewed features (many are highly skewed)
    # - Remove feature selection to retain all features (like the top performer)
    # - Increase n_estimators to 100 for better stability
    # - Add min_samples_split=2 (default) and min_samples_leaf=1 (default) for full tree growth
    # - Use balanced class weights to handle the 3-class imbalance
    # - Use median imputer for safety with skewed features
    # This combines the best model from Program 1 with the transformation from Program 2.
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "random_forest",
        "params": {
            "n_estimators": 100,
            "max_depth": None,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "class_weight": "balanced"
        },
    }
# EVOLVE-BLOCK-END