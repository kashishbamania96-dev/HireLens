from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
from scipy.sparse import hstack
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
from sklearn.utils.validation import check_is_fitted


MODEL_PATH = Path(__file__).with_name("resume_fit_model.joblib")


class ResumeJobPairFeatures(BaseEstimator, TransformerMixin):
    """Create shared-vocabulary and overlap features for resume/job pairs."""

    def __init__(
        self,
        ngram_range=(1, 2),
        min_df=2,
        max_features=100_000,
        stop_words="english",
    ):
        self.ngram_range = ngram_range
        self.min_df = min_df
        self.max_features = max_features
        self.stop_words = stop_words

    @staticmethod
    def _split_pairs(pairs):
        if not pairs:
            raise ValueError("At least one resume and job-description pair is required.")

        resumes = []
        job_descriptions = []

        for pair in pairs:
            if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                raise ValueError(
                    "Each model input must be a (resume_text, job_description) pair."
                )
            resume, job_description = pair
            resumes.append(str(resume or ""))
            job_descriptions.append(str(job_description or ""))

        return resumes, job_descriptions

    def fit(self, pairs, y=None):
        resumes, job_descriptions = self._split_pairs(pairs)
        self.vectorizer_ = TfidfVectorizer(
            ngram_range=self.ngram_range,
            min_df=self.min_df,
            max_features=self.max_features,
            sublinear_tf=True,
            stop_words=self.stop_words,
        )
        self.vectorizer_.fit(resumes + job_descriptions)
        return self

    def transform(self, pairs):
        check_is_fitted(self, "vectorizer_")
        resumes, job_descriptions = self._split_pairs(pairs)
        resume_vectors = self.vectorizer_.transform(resumes)
        job_vectors = self.vectorizer_.transform(job_descriptions)
        overlap = normalize(
            resume_vectors.multiply(job_vectors),
            norm="l2",
        )
        similarity = np.asarray(
            resume_vectors.multiply(job_vectors).sum(axis=1)
        ).reshape(-1, 1) * 10.0

        return hstack(
            [resume_vectors, job_vectors, overlap, similarity],
            format="csr",
        )


@lru_cache(maxsize=1)
def load_resume_fit_model():
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Resume fit model is missing: {MODEL_PATH}. "
            "Run train_resume_fit_model.py to create it."
        )
    return joblib.load(MODEL_PATH)


def predict_resume_fit(resume_text, job_description):
    """Return the predicted fit class and per-class probabilities."""
    model = load_resume_fit_model()
    pair = (str(resume_text or ""), str(job_description or ""))
    probabilities = model.predict_proba([pair])[0]
    classes = model.named_steps["classifier"].classes_
    probability_by_class = {
        label: float(probability)
        for label, probability in zip(classes, probabilities)
    }

    return {
        "label": max(probability_by_class, key=probability_by_class.get),
        "probabilities": probability_by_class,
        "confidence": max(probability_by_class.values()),
    }
