# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve semantic` |
| Fecha de ejecucion | `2026-06-06T17:47:32` |
| Duracion del experimento | `1m 21.21s (81.21 segundos)` |
| Muestras | `4424` |
| Variables | `36` |
| Modelo LLM | `deepseek-chat` |
| Iteraciones solicitadas | `10` |
| Semilla | `42` |
| Temperatura | `0.7` |
| max_tokens | `1200` |
| Tamano de poblacion | `20` |
| Tamano de archivo | `32` |
| Islas | `2` |
| feature_dimensions | `model_id, diversity, balanced_accuracy` |
| diff_based_evolution | `False` |

## Resultados

| Medida | Valor |
|---|---:|
| BAC inicial | `0.676277` |
| Accuracy CV train del mejor | `0.765467` |
| BAC CV train del mejor | `0.712632` |
| Mejora absoluta de BAC CV train | `+0.036355` |
| Accuracy test final | `0.751412` |
| BAC test final | `0.702955` |
| Primera iteracion que alcanza el mejor BAC CV train | `5` |
| Propuestas evaluadas | `10` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `10` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `10` |
| Propuestas que establecen nuevo mejor global | `1` |

## Pipeline Inicial

```python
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
```

## Mejor Pipeline

```python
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
```
