from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline

from utils.resume_fit_model import MODEL_PATH, ResumeJobPairFeatures


ROOT = Path(__file__).resolve().parent
TRAIN_PATH = ROOT / "resume_job_train.csv"
TEST_PATH = ROOT / "resume_job_test.csv"


def load_pairs(path):
    frame = pd.read_csv(path).dropna(
        subset=["resume_text", "job_description_text", "label"]
    )
    pairs = list(zip(
        frame["resume_text"].astype(str),
        frame["job_description_text"].astype(str),
    ))
    labels = frame["label"].astype(str).to_numpy()
    groups = frame["job_description_text"].astype(str).to_numpy()
    return pairs, labels, groups


def make_model(c):
    return Pipeline([
        ("features", ResumeJobPairFeatures()),
        ("classifier", LogisticRegression(C=c, max_iter=500)),
    ])


def main():
    if not TRAIN_PATH.is_file():
        raise FileNotFoundError(
            f"Training data not found: {TRAIN_PATH}. "
            "Place the labeled resume_job_train.csv file in the project root."
        )

    pairs, labels, groups = load_pairs(TRAIN_PATH)
    split = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    train_indices, validation_indices = next(
        split.split(pairs, labels, groups)
    )
    train_pairs = [pairs[index] for index in train_indices]
    validation_pairs = [pairs[index] for index in validation_indices]
    train_labels = labels[train_indices]
    validation_labels = labels[validation_indices]

    best_c = None
    best_accuracy = -1.0
    for c in (1.0, 5.0):
        model = make_model(c)
        model.fit(train_pairs, train_labels)
        predictions = model.predict(validation_pairs)
        accuracy = accuracy_score(validation_labels, predictions)
        macro_f1 = f1_score(
            validation_labels,
            predictions,
            average="macro",
            zero_division=0,
        )
        print(
            f"Job-description-grouped validation C={c:g}: "
            f"accuracy={accuracy:.4f}, macro F1={macro_f1:.4f}"
        )
        if accuracy > best_accuracy:
            best_accuracy = accuracy
            best_c = c

    model = make_model(best_c)
    model.fit(pairs, labels)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH, compress=3)
    print(f"Saved fit model to {MODEL_PATH}")

    if TEST_PATH.is_file():
        test_pairs, test_labels, _ = load_pairs(TEST_PATH)
        predictions = model.predict(test_pairs)
        print(f"Test accuracy: {accuracy_score(test_labels, predictions):.4f}")
        print(
            "Test macro F1: "
            f"{f1_score(test_labels, predictions, average='macro', zero_division=0):.4f}"
        )
        print(classification_report(test_labels, predictions, zero_division=0))


if __name__ == "__main__":
    main()
