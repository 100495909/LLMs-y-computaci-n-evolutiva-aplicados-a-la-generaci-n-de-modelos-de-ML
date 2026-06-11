from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.preprocessing import (
    MinMaxScaler,
    OneHotEncoder,
    OrdinalEncoder,
    PolynomialFeatures,
    QuantileTransformer,
    StandardScaler,
)
from sklearn.svm import SVC

from src.pipeline.search_space import validate_pipeline_config


def build_pipeline(config):
    config = validate_pipeline_config(config)

    steps = [
        ("preprocessor", _build_preprocessor(config)),
    ]

    feature_reduction = _build_feature_reduction(config)
    if feature_reduction is not None:
        steps.append(("feature_reduction", feature_reduction))

    steps.append(("model", _build_model(config["model"], config["params"])))
    return Pipeline(steps)


def _build_preprocessor(config):
    numeric_steps = [
        ("imputer", SimpleImputer(strategy=config["imputer"])),
    ]

    scaler = _build_scaler(config["scaler"])
    if scaler is not None:
        numeric_steps.append(("scaler", scaler))

    transformation = _build_transformation(config["transformation"])
    if transformation is not None:
        numeric_steps.append(("transformation", transformation))

    categorical_steps = [
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", _build_encoder(config["encoder"])),
    ]

    return ColumnTransformer(
        transformers=[
            (
                "numeric",
                Pipeline(numeric_steps),
                make_column_selector(dtype_include="number"),
            ),
            (
                "categorical",
                Pipeline(categorical_steps),
                make_column_selector(dtype_exclude="number"),
            ),
        ],
        remainder="drop",
    )


def _build_scaler(name):
    if name == "none":
        return None
    if name == "standard":
        return StandardScaler()
    if name == "minmax":
        return MinMaxScaler()
    raise ValueError(f"Unknown scaler: {name}")


def _build_encoder(name):
    if name == "onehot":
        return OneHotEncoder(handle_unknown="ignore")
    if name == "ordinal":
        return OrdinalEncoder(
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        )
    raise ValueError(f"Unknown encoder: {name}")


def _build_transformation(name):
    if name == "none":
        return None
    if name == "polynomial_features":
        return PolynomialFeatures(degree=2, include_bias=False)
    if name == "quantile_uniform":
        return QuantileTransformer(
            n_quantiles=100,
            output_distribution="uniform",
            random_state=42,
        )
    raise ValueError(f"Unknown transformation: {name}")


def _build_feature_reduction(config):
    feature_selection = config["feature_selection"]
    k = config["feature_selection_k"]

    if feature_selection == "none":
        return None
    if feature_selection == "select_k_best":
        return SelectKBest(score_func=f_classif, k=k)
    raise ValueError(f"Unknown feature_selection: {feature_selection}")


def _build_model(name, params):
    if name == "logistic_regression":
        return LogisticRegression(**params, random_state=42)
    if name == "random_forest":
        return RandomForestClassifier(**params, random_state=42)
    if name == "svm":
        return SVC(**params, random_state=42)
    if name == "mlp":
        return MLPClassifier(**params, random_state=42)
    if name == "xgboost":
        from xgboost import XGBClassifier

        return XGBClassifier(
            **params,
            random_state=42,
            eval_metric="logloss",
            n_jobs=1,
        )
    raise ValueError(f"Unknown model: {name}")
