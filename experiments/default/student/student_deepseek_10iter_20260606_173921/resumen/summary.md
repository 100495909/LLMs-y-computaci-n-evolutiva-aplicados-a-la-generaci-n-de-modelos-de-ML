# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-06T17:39:21` |
| Duracion del experimento | `1m 12.34s (72.34 segundos)` |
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
| Accuracy CV train del mejor | `0.724495` |
| BAC CV train del mejor | `0.681617` |
| Mejora absoluta de BAC CV train | `+0.005340` |
| Accuracy test final | `0.716384` |
| BAC test final | `0.682176` |
| Primera iteracion que alcanza el mejor BAC CV train | `6` |
| Propuestas evaluadas | `10` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `10` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `8` |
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
        "imputer": "mean",
        "scaler": "standard",
        "encoder": "onehot",
        "transformation": "none",
        "feature_selection": "select_k_best",
        "feature_selection_k": 10,
        "model": "random_forest",
        "params": {
            "n_estimators": 300,
            "max_depth": 10,
            "min_samples_split": 2,
            "min_samples_leaf": 1,
            "class_weight": "balanced"},
    }
# EVOLVE-BLOCK-END
```
