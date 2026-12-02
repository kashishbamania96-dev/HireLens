
import re
import math
from collections import Counter


def tokenize(text):
    """Convert text into lowercase word tokens."""
    if text is None:
        return []

    return re.findall(r"(?u)\b\w\w+\b", str(text).lower())


def calculate_similarity(resume_text, jd_text):
    """
    Calculate TF-IDF cosine similarity between a resume
    and a job description without using scikit-learn.
    Returns a score between 0 and 1.
    """
    documents = [
        tokenize(resume_text),
        tokenize(jd_text)
    ]

    if not documents[0] or not documents[1]:
        return 0.0

    # Calculate term frequency for each document.
    term_counts = [Counter(doc) for doc in documents]

    # Find the number of documents containing each term.
    vocabulary = set(documents[0]) | set(documents[1])

    document_frequency = {
        term: sum(term in counts for counts in term_counts)
        for term in vocabulary
    }

    # Smooth inverse document frequency, as in TF-IDF.
    idf = {
        term: math.log(
            (1 + len(documents)) /
            (1 + document_frequency[term])
        ) + 1
        for term in vocabulary
    }

    # Create TF-IDF vectors.
    vectors = []

    for counts in term_counts:
        vector = {
            term: frequency * idf[term]
            for term, frequency in counts.items()
        }

        # L2 normalization.
        magnitude = math.sqrt(
            sum(value ** 2 for value in vector.values())
        )

        if magnitude:
            vector = {
                term: value / magnitude
                for term, value in vector.items()
            }

        vectors.append(vector)

    # Calculate cosine similarity.
    similarity = sum(
        vectors[0].get(term, 0.0) *
        vectors[1].get(term, 0.0)
        for term in vocabulary
    )

    return max(0.0, min(1.0, similarity))
