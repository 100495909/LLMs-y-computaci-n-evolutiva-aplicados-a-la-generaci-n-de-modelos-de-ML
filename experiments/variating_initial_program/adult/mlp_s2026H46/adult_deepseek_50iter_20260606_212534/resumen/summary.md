# Informe de experimento - adult

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `adult` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-06T21:25:34` |
| Duracion del experimento | `3h 10m 38.86s (11438.86 segundos)` |
| Muestras | `32561` |
| Variables | `14` |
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
| BAC inicial | `0.501250` |
| Accuracy CV train del mejor | `0.872351` |
| BAC CV train del mejor | `0.797289` |
| Mejora absoluta de BAC CV train | `+0.296040` |
| Accuracy test final | `0.876401` |
| BAC test final | `0.804931` |
| Primera iteracion que alcanza el mejor BAC CV train | `15` |
| Propuestas evaluadas | `25` |
| Propuestas no evaluadas | `25` |
| Propuestas evaluadas validas | `24` |
| Propuestas evaluadas invalidas | `1` |
| Configuraciones distintas + pipeline inicial | `16` |
| Propuestas que establecen nuevo mejor global | `3` |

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
        "feature_selection_k": "all",
        "model": "mlp",
        "params": {
            "hidden_layer_sizes": (50, 50),
            "activation": "tanh",
            "alpha": 0.0001,
            "learning_rate_init": 0.01,
            "max_iter": 500,
        },
    }
# EVOLVE-BLOCK-END
```

## Mejor Pipeline

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "xgboost",
        "params": {
            "n_estimators": 200,
            "max_depth": 5,
            "learning_rate": 0.1,
            "subsample": 1.0,
            "colsample_bytree": 0.8,
        },
    }
# EVOLVE-BLOCK-END
```
