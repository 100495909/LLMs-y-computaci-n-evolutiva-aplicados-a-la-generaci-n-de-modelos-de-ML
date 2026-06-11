# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve semantic` |
| Fecha de ejecucion | `2026-06-06T17:49:55` |
| Duracion del experimento | `1m 9.88s (69.88 segundos)` |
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
| Accuracy CV train del mejor | `0.763771` |
| BAC CV train del mejor | `0.708982` |
| Mejora absoluta de BAC CV train | `+0.032705` |
| Accuracy test final | `0.758192` |
| BAC test final | `0.714695` |
| Primera iteracion que alcanza el mejor BAC CV train | `7` |
| Propuestas evaluadas | `10` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `10` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `6` |
| Propuestas que establecen nuevo mejor global | `2` |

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
            "max_depth": 20,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "class_weight": "balanced"},
    }
# EVOLVE-BLOCK-END
```
