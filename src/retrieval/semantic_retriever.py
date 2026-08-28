from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import torch

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class SemanticResourceRetriever:
    """
    Semantic resource retrieval using sentence embeddings.

    Training:
        Reviews
            ↓
        Sentence Transformer
            ↓
        Embeddings
            ↓
        Save to disk

    Retrieval:
        Query
            ↓
        Query embedding
            ↓
        Cosine similarity
            ↓
        Unique courses
            ↓
        Top-K resources
    """

    def __init__(
        self,
        model_name="all-MiniLM-L6-v2",
        device=None,
    ):
        if device is None:
            if torch.backends.mps.is_available():
                device = "mps"
            else:
                device = "cpu"

        self.device = device
        self.model_name = model_name

        print(
            f"Loading embedding model on: {self.device}"
        )

        self.model = SentenceTransformer(
            model_name,
            device=self.device,
        )

        self.train_reviews = None
        self.train_courses = None
        self.train_embeddings = None

    def fit(self, train_df: pd.DataFrame):
        """
        Generate embeddings for training reviews.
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

        print(
            f"Encoding {len(self.train_reviews):,} reviews..."
        )

        self.train_embeddings = self.model.encode(
            self.train_reviews.tolist(),
            batch_size=32,
            show_progress_bar=True,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        return self

    def retrieve(self, query: str, top_k: int = 10):
        """
        Retrieve unique courses semantically related
        to the query.
        """

        if self.train_embeddings is None:
            raise RuntimeError(
                "Retriever has not been fitted or loaded."
            )

        if not isinstance(query, str) or not query.strip():
            raise ValueError(
                "Query must be a non-empty string."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k must be greater than 0."
            )

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        similarities = cosine_similarity(
            query_embedding,
            self.train_embeddings,
        ).flatten()

        ranked_indices = np.argsort(similarities)[::-1]

        course_results = {}

        for index in ranked_indices:

            course = self.train_courses.iloc[index]
            score = float(similarities[index])

            if course not in course_results:
                course_results[course] = {
                    "course": course,
                    "score": score,
                    "review": self.train_reviews.iloc[index],
                }

            if len(course_results) >= top_k:
                break

        return list(course_results.values())

    def save(self, directory="models/semantic_retriever"):
        """
        Save embeddings and metadata to disk.
        """

        if self.train_embeddings is None:
            raise RuntimeError(
                "Cannot save an unfitted retriever."
            )

        directory = Path(directory)
        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        np.save(
            directory / "embeddings.npy",
            self.train_embeddings,
        )

        metadata = {
            "model_name": self.model_name,
            "reviews": self.train_reviews.tolist(),
            "courses": self.train_courses.tolist(),
        }

        joblib.dump(
            metadata,
            directory / "metadata.pkl",
        )

        print(
            f"Saved semantic retriever to: {directory}"
        )

    @classmethod
    def load(
        cls,
        directory="models/semantic_retriever",
        device=None,
    ):
        """
        Load previously generated embeddings.
        """

        directory = Path(directory)

        embeddings_path = directory / "embeddings.npy"
        metadata_path = directory / "metadata.pkl"

        if not embeddings_path.exists():
            raise FileNotFoundError(
                f"Missing embeddings file: {embeddings_path}"
            )

        if not metadata_path.exists():
            raise FileNotFoundError(
                f"Missing metadata file: {metadata_path}"
            )

        metadata = joblib.load(metadata_path)

        retriever = cls(
            model_name=metadata["model_name"],
            device=device,
        )

        retriever.train_embeddings = np.load(
            embeddings_path,
            mmap_mode="r",
        )

        retriever.train_reviews = pd.Series(
            metadata["reviews"]
        )

        retriever.train_courses = pd.Series(
            metadata["courses"]
        )

        print(
            f"Loaded {len(retriever.train_reviews):,} embeddings."
        )

        return retriever