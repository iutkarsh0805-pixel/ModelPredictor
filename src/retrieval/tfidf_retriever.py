from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TfidfResourceRetriever:
    """
    TF-IDF based resource retrieval engine.

    Current behavior:
        Review/query
            ↓
        TF-IDF representation
            ↓
        Cosine similarity
            ↓
        Top-K similar training reviews
            ↓
        Corresponding courses
    """

    def __init__(
        self,
        ngram_range=(1, 2),
        min_df=2,
        max_df=0.95,
        max_features=None,
    ):
        self.vectorizer = TfidfVectorizer(
            ngram_range=ngram_range,
            min_df=min_df,
            max_df=max_df,
            max_features=max_features,
            lowercase=True,
            stop_words="english",
        )

        self.train_vectors = None
        self.train_reviews = None
        self.train_courses = None

    def fit(self, train_df: pd.DataFrame):
        """
        Fit TF-IDF on the training reviews.
        """

        required_columns = {"Reviews", "Course"}

        missing = required_columns - set(train_df.columns)

        if missing:
            raise ValueError(
                f"Missing required columns: {sorted(missing)}"
            )

        self.train_reviews = (
            train_df["Reviews"]
            .fillna("")
            .astype(str)
            .reset_index(drop=True)
        )

        self.train_courses = (
            train_df["Course"]
            .fillna("")
            .astype(str)
            .reset_index(drop=True)
        )

        self.train_vectors = self.vectorizer.fit_transform(
            self.train_reviews
        )

        return self

    def retrieve(self, query: str, top_k: int = 10):
        """
        Retrieve unique courses ranked by their best
        similarity score among matching reviews.
        """

        if self.train_vectors is None:
            raise RuntimeError(
                "Retriever has not been fitted. Call fit() first."
            )

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Query must be a non-empty string.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than 0.")

        query_vector = self.vectorizer.transform([query])

        similarities = cosine_similarity(
            query_vector,
            self.train_vectors,
        ).flatten()

        ranked_indices = similarities.argsort()[::-1]

        course_results = {}

        for index in ranked_indices:
            course = self.train_courses.iloc[index]
            score = float(similarities[index])
            review = self.train_reviews.iloc[index]

            if course not in course_results:
                course_results[course] = {
                    "course": course,
                    "score": score,
                    "review": review,
                }

            if len(course_results) >= top_k:
                break

        return list(course_results.values())
    def save(self, path: str):
        """
        Save the fitted retriever to disk.
        """

        if self.train_vectors is None:
            raise RuntimeError(
                "Cannot save an unfitted retriever."
            )

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)

        joblib.dump(self, path)

    @classmethod
    def load(cls, path: str):
        """
        Load a previously saved retriever.
        """

        return joblib.load(path)