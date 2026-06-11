# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve semantic` |
| Fecha de ejecucion | `2026-06-07T10:00:15` |
| Duracion del experimento | `5m 10.57s (310.57 segundos)` |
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
| Accuracy CV train del mejor | `0.754445` |
| BAC CV train del mejor | `0.722076` |
| Mejora absoluta de BAC CV train | `+0.388742` |
| Accuracy test final | `0.732203` |
| BAC test final | `0.708422` |
| Primera iteracion que alcanza el mejor BAC CV train | `10` |
| Propuestas evaluadas | `50` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `50` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `19` |
| Propuestas que establecen nuevo mejor global | `2` |

## Pipeline Inicial

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "mean",
        "scaler": "none",
        "encoder": "onehot",
        "transformation": "none",
        "feature_selection": "none",
        "feature_selection_k": 10,
        "model": "svm",
        "params": {
            "C": 0.01,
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
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "ordinal",
        "transformation": "quantile_uniform",
        "feature_selection": "select_k_best",
        "feature_selection_k": "all",
        "model": "random_forest",
        "params": {
            "n_estimators": 200,
            "max_depth": 10,
            "min_samples_split": 2,
            "min_samples_leaf": 4,
            "class_weight": "balanced",
        },
    }
# EVOLVE-BLOCK-END
```
