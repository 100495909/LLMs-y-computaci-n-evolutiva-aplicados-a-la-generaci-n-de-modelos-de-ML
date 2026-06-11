# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-06T22:44:16` |
| Duracion del experimento | `47m 38.45s (2858.45 segundos)` |
| Muestras | `4424` |
| Variables | `36` |
| Modelo LLM | `deepseek-chat` |
| Iteraciones solicitadas | `50` |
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
| BAC inicial | `0.333333` |
| Accuracy CV train del mejor | `0.779882` |
| BAC CV train del mejor | `0.700024` |
| Mejora absoluta de BAC CV train | `+0.366691` |
| Accuracy test final | `0.766102` |
| BAC test final | `0.696484` |
| Primera iteracion que alcanza el mejor BAC CV train | `7` |
| Propuestas evaluadas | `46` |
| Propuestas no evaluadas | `4` |
| Propuestas evaluadas validas | `45` |
| Propuestas evaluadas invalidas | `1` |
| Configuraciones distintas + pipeline inicial | `21` |
| Propuestas que establecen nuevo mejor global | `4` |

## Pipeline Inicial

```python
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
```

## Mejor Pipeline

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": 5,
        "model": "xgboost",
        "params": {
            "n_estimators": 200,
            "max_depth": 5,
            "learning_rate": 0.1,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
        },
    }
# EVOLVE-BLOCK-END
```
