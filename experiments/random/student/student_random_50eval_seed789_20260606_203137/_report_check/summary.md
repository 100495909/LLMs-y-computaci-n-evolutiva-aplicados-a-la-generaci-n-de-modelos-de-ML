# Informe de experimento - student

Este informe se ha generado automaticamente a partir de los artefactos guardados del
experimento. Presenta resultados descriptivos.

## Configuracion

| Elemento | Valor |
|---|---|
| Dataset | `student` |
| Metodo | `random_search` |
| Fecha de ejecucion | `2026-06-06T20:31:37` |
| Duracion del experimento | `21m 39.15s (1299.15 segundos)` |
| Muestras | `4424` |
| Variables | `36` |
| Modelo LLM | `N/A` |
| Iteraciones solicitadas | `50` |
| Semilla | `789` |
| Temperatura | `N/A` |
| max_tokens | `N/A` |
| Tamano de poblacion | `N/A` |
| Tamano de archivo | `N/A` |
| Islas | `N/A` |
| feature_dimensions | `N/A` |
| diff_based_evolution | `N/A` |

## Resultados

| Medida | Valor |
|---|---:|
| BAC inicial | `0.645695` |
| Accuracy CV train del mejor | `0.751335` |
| BAC CV train del mejor | `0.719060` |
| Mejora absoluta de BAC CV train | `+0.073364` |
| Accuracy test final | `0.738983` |
| BAC test final | `0.711605` |
| Primera iteracion que alcanza el mejor BAC CV train | `28` |
| Propuestas evaluadas | `50` |
| Propuestas no evaluadas | `0` |
| Propuestas evaluadas validas | `47` |
| Propuestas evaluadas invalidas | `3` |
| Configuraciones distintas + pipeline inicial | `50` |
| Propuestas que establecen nuevo mejor global | `6` |

## Pipeline Inicial

```python
{'imputer': 'mean', 'scaler': 'standard', 'encoder': 'onehot', 'transformation': 'polynomial_features', 'feature_selection': 'select_k_best', 'feature_selection_k': 10, 'model': 'mlp', 'params': {'hidden_layer_sizes': (100,), 'activation': 'tanh', 'alpha': 0.01, 'learning_rate_init': 0.01, 'max_iter': 500}}
```

## Mejor Pipeline

```python
{
  "imputer": "median",
  "scaler": "standard",
  "encoder": "ordinal",
  "transformation": "quantile_uniform",
  "feature_selection": "none",
  "feature_selection_k": "all",
  "model": "random_forest",
  "params": {
    "n_estimators": 50,
    "max_depth": 10,
    "min_samples_split": 2,
    "min_samples_leaf": 4,
    "class_weight": "balanced"
  }
}
```
