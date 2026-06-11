# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve semantic` |
| Fecha de ejecucion | `2026-06-07T10:01:19` |
| Duracion del experimento | `5m 36.13s (336.13 segundos)` |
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
| Accuracy CV train del mejor | `0.754726` |
| BAC CV train del mejor | `0.717093` |
| Mejora absoluta de BAC CV train | `+0.383760` |
| Accuracy test final | `0.748023` |
| BAC test final | `0.722001` |
| Primera iteracion que alcanza el mejor BAC CV train | `3` |
| Propuestas evaluadas | `50` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `50` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `18` |
| Propuestas que establecen nuevo mejor global | `2` |

## Pipeline Inicial

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "none",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "none",
        "feature_selection_k": 3,
        "model": "svm",
        "params": {
            "C": 10.0,
            "kernel": "rbf",
            "gamma": "auto",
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
        "imputer": "median",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "select_k_best",
        "feature_selection_k": "all",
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
