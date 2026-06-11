# Informe de experimento - adult

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `adult` |
| Metodo | `OpenEvolve semantic` |
| Fecha de ejecucion | `2026-06-07T05:04:10` |
| Duracion del experimento | `3m 50.24s (230.24 segundos)` |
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
| Accuracy CV train del mejor | `0.873311` |
| BAC CV train del mejor | `0.801349` |
| Mejora absoluta de BAC CV train | `+0.301349` |
| Accuracy test final | `0.875940` |
| BAC test final | `0.804846` |
| Primera iteracion que alcanza el mejor BAC CV train | `30` |
| Propuestas evaluadas | `50` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `41` |
| Propuestas evaluadas invalidas | `9` |
| Configuraciones distintas + pipeline inicial | `26` |
| Propuestas que establecen nuevo mejor global | `6` |

## Pipeline Inicial

```python
# EVOLVE-BLOCK-START
def get_pipeline_config():
    return {
        "imputer": "median",
        "scaler": "none",
        "encoder": "ordinal",
        "transformation": "polynomial_features",
        "feature_selection": "select_k_best",
        "feature_selection_k": 3,
        "model": "mlp",
        "params": {
            'hidden_layer_sizes': (100, 50),
            'activation': 'tanh', 'alpha': 0.01,
            'learning_rate_init': 0.01,
            'max_iter': 300},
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
        "transformation": "quantile_uniform",
        "feature_selection": "none",
        "feature_selection_k": "all",
        "model": "xgboost",
        "params": {
            'n_estimators': 300,
            'max_depth': 5,
            'learning_rate': 0.1,
            'subsample': 1.0,
            'colsample_bytree': 0.8,
        },
    }
# EVOLVE-BLOCK-END
```
