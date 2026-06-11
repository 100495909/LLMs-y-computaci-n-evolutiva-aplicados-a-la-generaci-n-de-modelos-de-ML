# Informe de experimento - adult

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `adult` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-07T03:05:15` |
| Duracion del experimento | `1h 7m 30.94s (4050.94 segundos)` |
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
| BAC inicial | `0.500000` |
| Accuracy CV train del mejor | `0.808239` |
| BAC CV train del mejor | `0.830548` |
| Mejora absoluta de BAC CV train | `+0.330548` |
| Accuracy test final | `0.807769` |
| BAC test final | `0.832032` |
| Primera iteracion que alcanza el mejor BAC CV train | `38` |
| Propuestas evaluadas | `48` |
| Propuestas no evaluadas | `2` |
| Propuestas evaluadas validas | `48` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `18` |
| Propuestas que establecen nuevo mejor global | `5` |

## Pipeline Inicial

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "none",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "select_k_best",
        "feature_selection_k": 3,
        "model": "mlp",
        "params": {
            "hidden_layer_sizes": (100,),
            "activation": "tanh",
            "alpha": 0.01,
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
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "random_forest",
        "params": {
            "n_estimators": 300,
            "max_depth": 10,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END
```
