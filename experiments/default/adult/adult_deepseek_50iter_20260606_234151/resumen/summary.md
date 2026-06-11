# Informe de experimento - adult

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `adult` |
| Metodo | `OpenEvolve base` |
| Fecha de ejecucion | `2026-06-06T23:41:51` |
| Duracion del experimento | `1h 8m 51.82s (4131.82 segundos)` |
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
| BAC inicial | `0.768854` |
| Accuracy CV train del mejor | `0.815686` |
| BAC CV train del mejor | `0.831154` |
| Mejora absoluta de BAC CV train | `+0.062300` |
| Accuracy test final | `0.812529` |
| BAC test final | `0.833207` |
| Primera iteracion que alcanza el mejor BAC CV train | `33` |
| Propuestas evaluadas | `46` |
| Propuestas no evaluadas | `4` |
| Propuestas evaluadas validas | `46` |
| Propuestas evaluadas invalidas | `0` |
| Configuraciones distintas + pipeline inicial | `23` |
| Propuestas que establecen nuevo mejor global | `6` |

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
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "random_forest",
        "params": {
            "n_estimators": 100,
            "max_depth": 20,
            "min_samples_split": 5,
            "min_samples_leaf": 2,
            "class_weight": "balanced"},
    }
# EVOLVE-BLOCK-END
```
