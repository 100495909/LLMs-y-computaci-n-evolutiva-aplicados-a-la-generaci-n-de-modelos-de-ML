from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

ADULT_COLUMNS = [
    "age",
    "workclass",
    "fnlwgt",
    "education",
    "education_num",
    "marital_status",
    "occupation",
    "relationship",
    "race",
    "sex",
    "capital_gain",
    "capital_loss",
    "hours_per_week",
    "native_country",
    "target",
]

DATASETS_VALIDOS = ["adult", "student"]
DATASET_ALIASES = {
    "student_dropout": "student",
}



def available_datasets():
    return DATASETS_VALIDOS


def normalize_dataset_name(name):
    return DATASET_ALIASES.get(name, name)


def dataset_required_message():
    return f"\n--dataset debe de estar especificado y tomar uno de estos valores {available_datasets()}\n"


def load_dataset(name):
    name = normalize_dataset_name(name)
    if name not in available_datasets():
        raise ValueError(dataset_required_message())


    if name == "adult":
        return load_adult_dataset()
    if name == "student":
        return load_student_dataset()

    raise ValueError(dataset_required_message())


def load_dataset_split(name, test_size=0.2, random_state=42):
    X, y, dataset_info = load_dataset(name)
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y,
    )
    split_info = {
        "test_size": test_size,
        "random_state": random_state,
        "stratified": True,
        "n_train_samples": len(X_train),
        "n_test_samples": len(X_test),
    }
    return X_train, X_test, y_train, y_test, dataset_info, split_info


def load_adult_dataset():
    dataset_path = find_adult_dataset()

    df = pd.read_csv(
        dataset_path,
        header=None,
        names=ADULT_COLUMNS,
        skipinitialspace=True,
        na_values="?",
    )

    target = df["target"].astype(str).str.strip().str.replace(".", "", regex=False) # <=50K: 0 y >50K: 1
    X = df.drop(columns=["target"])
    y = LabelEncoder().fit_transform(target)

    return X, y, {
        "dataset": "adult",
        "target": "target",
        "source": str(dataset_path),
        "n_samples": len(X),
        "n_features": X.shape[1],
    }


def load_student_dataset():
    csv_path = find_student_csv()
    df = pd.read_csv(csv_path, sep=";")

    target = df["Target"]
    X = df.drop(columns=["Target"])
    y = LabelEncoder().fit_transform(target)

    return X, y, {
        "dataset": "student",
        "target": "Target",
        "source": str(csv_path),
        "n_samples": len(X),
        "n_features": X.shape[1],
    }


def find_adult_dataset():
    adult_data = DATA_DIR / "adult/adult.data"
    if adult_data.exists():
        return adult_data

    raise FileNotFoundError("No se ha encontrado adult.data en la carpeta data.")


def find_student_csv():
    student_data = DATA_DIR / "student_dropout.csv"
    if student_data.exists():
        return student_data

    raise FileNotFoundError(
        "No se ha encontrado el CSV de student_dropout en la carpeta data."
    )
