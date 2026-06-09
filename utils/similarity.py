from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def create_tfidf_vectors(resume_text, jd_text):
    documents = [resume_text, jd_text]

    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform(documents)

    return vectors

    from sklearn.metrics.pairwise import cosine_similarity


def calculate_similarity(resume_text, jd_text):

    documents = [resume_text, jd_text]

    vectorizer = TfidfVectorizer()

    vectors = vectorizer.fit_transform(documents)

    similarity_score = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )

    return similarity_score[0][0]