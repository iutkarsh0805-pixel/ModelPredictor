import pandas as pd

from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)


QUERIES = [
    "machine learning",
    "python for data science",
    "natural language processing",
    "deep learning",
    "data analysis",
    "web development",
]


def main():
    print("Loading dataset...")

    train_df = pd.read_csv("data/train.csv")

    print(
        f"Training rows: {len(train_df):,}"
    )

    print("\nInitializing semantic retriever...")

    retriever = SemanticResourceRetriever()

    print("\nGenerating embeddings...")

    retriever.fit(train_df)

    print("\nSemantic retriever ready.")

    for query in QUERIES:

        print("\n" + "=" * 70)
        print(f"QUERY: {query}")
        print("=" * 70)

        results = retriever.retrieve(
            query,
            top_k=10,
        )

        for i, result in enumerate(
            results,
            start=1,
        ):
            print(
                f"{i:2}. "
                f"{result['course']:<45} "
                f"score={result['score']:.4f}"
            )


if __name__ == "__main__":
    main()