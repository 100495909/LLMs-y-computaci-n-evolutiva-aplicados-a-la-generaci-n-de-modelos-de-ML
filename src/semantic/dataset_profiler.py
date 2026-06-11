import math

import numpy as np
import pandas as pd


# Umbrales
HIGH_CARDINALITY_MIN_VALUES = 20
HIGH_CARDINALITY_MIN_RATE = 0.2
ENCODED_CATEGORICAL_MAX_VALUES = 20
DATASETS_WITH_ENCODED_CATEGORICALS = {"student"}
SKEW_THRESHOLD = 1.0
OUTLIER_MIN_RATE = 0.01


def build_dataset_profile(X, y, dataset_info):
    """ Construye un resumen descriptivo del dataset para pasarselo al LLM """
    numeric_columns = get_numeric_columns(X)
    categorical_columns = get_categorical_columns(X)

    dataset_profile = {
        "dataset": dataset_info["dataset"],
        "target": dataset_info["target"],
        "n_samples": int(len(X)),
        "n_features": int(X.shape[1]),
        "feature_types": {
            "numeric": len(numeric_columns),
            "categorical": len(categorical_columns),
        },
        "numeric_columns": numeric_columns,
        "categorical_columns": categorical_columns,
        "class_balance": describe_class_balance(y),
        "missing_values": describe_missing_values(X),
        "categorical_cardinality": describe_categorical_cardinality(
            X,
            categorical_columns,
        ),
        "high_cardinality_categorical_features": find_high_cardinality_features(
            X,
            categorical_columns,
        ),
        "numeric_skew": describe_numeric_skew(X, numeric_columns),
        "skewed_numeric_features": find_skewed_numeric_features(X, numeric_columns),
        "possible_outlier_features": find_possible_outlier_features(
            X,
            numeric_columns,
        ),
    }

    if dataset_info["dataset"] in DATASETS_WITH_ENCODED_CATEGORICALS:
        dataset_profile["possible_encoded_categorical_features"] = (
            find_possible_encoded_categorical_features(X, numeric_columns)
        )

    return dataset_profile


def get_numeric_columns(X):
    """ Columnas que pandas considera numericas """
    return list(X.select_dtypes(include="number").columns)


def get_categorical_columns(X):
    """ Columnas que pandas no considera numericas """
    return list(X.select_dtypes(exclude="number").columns)


def describe_class_balance(y):
    """ Cuenta cuantas muestras hay de cada clase y su proporcion """
    target_values = pd.Series(y)
    class_counts = target_values.value_counts(dropna=False).sort_index()
    total_samples = len(target_values)

    balance = {}
    for class_label, count in class_counts.items():
        balance[str(class_label)] = {
            "count": int(count),
            "rate": round_float(count / total_samples),
        }

    return balance


def describe_missing_values(X):
    """ Calcula la tasa global de nulos y las columnas que tienen algun nulo """
    missing_rate_by_column = X.isna().mean()
    columns_with_missing_values = {}

    for column, missing_rate in missing_rate_by_column.items():
        if missing_rate > 0:
            columns_with_missing_values[column] = round_float(missing_rate)

    return {
        "global_rate": round_float(X.isna().to_numpy().mean()),
        "columns": sort_dict_by_value_desc(columns_with_missing_values),
    }


def describe_categorical_cardinality(X, categorical_columns):
    """ Devuelve cuantos valores distintos tiene cada columna categorica """
    cardinality_by_column = {}

    for column in categorical_columns:
        cardinality_by_column[column] = int(X[column].nunique(dropna=True))

    return cardinality_by_column


def find_high_cardinality_features(X, categorical_columns):
    """
    Busca categoricas con muchos valores distintos.

    Esto ayuda al LLM a saber si one-hot encoding podria generar muchas columnas.
    """
    high_cardinality_features = []
    total_samples = max(len(X), 1)

    for column in categorical_columns:
        unique_values = X[column].nunique(dropna=True)
        unique_rate = unique_values / total_samples

        has_many_unique_values = unique_values >= HIGH_CARDINALITY_MIN_VALUES
        has_high_unique_rate = unique_rate >= HIGH_CARDINALITY_MIN_RATE

        if has_many_unique_values or has_high_unique_rate:
            high_cardinality_features.append(
                {
                    "column": column,
                    "unique_values": int(unique_values),
                    "unique_rate": round_float(unique_rate),
                }
            )

    return high_cardinality_features


def find_possible_encoded_categorical_features(X, numeric_columns):
    """ Busca columnas numericas que son categoricos SOLO PARA student_dropout """
    possible_encoded_features = []
    total_samples = max(len(X), 1)

    for column in numeric_columns:
        unique_values = X[column].nunique(dropna=True)

        if unique_values <= ENCODED_CATEGORICAL_MAX_VALUES:
            possible_encoded_features.append(
                {
                    "column": column,
                    "unique_values": int(unique_values),
                    "unique_rate": round_float(unique_values / total_samples),
                }
            )

    return possible_encoded_features


def describe_numeric_skew(X, numeric_columns):
    """
    Calcula la asimetria de las columnas numericas

    Un valor cercano a 0 indica una distribucion mas simetrica
    Un valor alto positivo o negativo indica una distribucion mas sesgada
    """
    if not numeric_columns:
        return {}

    skew_by_column = X[numeric_columns].skew(numeric_only=True)
    clean_skew_values = {}

    for column, skew_value in skew_by_column.items():
        if not math.isnan(skew_value):
            clean_skew_values[column] = round_float(skew_value)

    return clean_skew_values


def find_skewed_numeric_features(X, numeric_columns):
    """ Lista numericas con asimetria alta """
    skew_by_column = describe_numeric_skew(X, numeric_columns)
    skewed_columns = []

    for column, skew_value in skew_by_column.items():
        if abs(skew_value) >= SKEW_THRESHOLD:
            skewed_columns.append(column)

    return skewed_columns


def find_possible_outlier_features(X, numeric_columns):
    """ Detecta columnas numericas con posibles outliers usando el criterio IQR """
    outlier_features = []

    for column in numeric_columns:
        values_without_missing = X[column].dropna()
        if values_without_missing.empty:
            continue

        outlier_rate = calculate_iqr_outlier_rate(values_without_missing)
        if outlier_rate >= OUTLIER_MIN_RATE:
            outlier_features.append(
                {
                    "column": column,
                    "outlier_rate": round_float(outlier_rate),
                }
            )

    return sorted(outlier_features, key=lambda item: item["outlier_rate"], reverse=True)


def calculate_iqr_outlier_rate(values):
    """Calcula que proporcion de valores cae fuera de Q1 - 1.5*IQR y Q3 + 1.5*IQR"""
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1

    if iqr == 0 or np.isnan(iqr):
        return 0.0

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr
    outliers = (values < lower_limit) | (values > upper_limit)

    return float(outliers.mean())


def sort_dict_by_value_desc(values):
    """Ordena un diccionario de mayor a menor valor"""
    return dict(sorted(values.items(), key=lambda item: item[1], reverse=True))


def round_float(value):
    """Redondea numeros"""
    return round(float(value), 4)
