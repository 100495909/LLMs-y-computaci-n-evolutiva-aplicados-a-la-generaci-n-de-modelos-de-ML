# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-06T17:36:15` |
| Duracion del experimento | `2h 13m 41.87s (8021.87 segundos)` |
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
| Accuracy CV train del mejor | `0.782144` |
| BAC CV train del mejor | `0.702354` |
| Mejora absoluta de BAC CV train | `+0.369020` |
| Accuracy test final | `0.777401` |
| BAC test final | `0.712080` |
| Primera iteracion que alcanza el mejor BAC CV train | `12` |
| Propuestas evaluadas | `38` |
| Propuestas no evaluadas | `12` |
| Propuestas evaluadas validas | `38` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `18` |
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
        "scaler": "none",
        "encoder": "onehot",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "xgboost",
        "params": {
            "n_estimators": 300,
            "max_depth": 5,
            "learning_rate": 0.05,
            "subsample": 0.8,
            "colsample_bytree": 1.0,
        },
    }
# EVOLVE-BLOCK-END
```
