import pandas as pd

from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)


def main():

    print("Loading dataset...")

    train_df = pd.read_csv("data/train.csv")

    print(
        f"Full dataset: {len(train_df):,} rows"
    )

    # Temporary sample.
    # We are NOT encoding the full dataset yet.
    sample_df = train_df.head(1000).copy()

    print(
        f"Testing with: {len(sample_df):,} rows"
    )

    retriever = SemanticResourceRetriever()

    retriever.fit(sample_df)

    query = "machine learning"

    print()
    print("=" * 70)
    print(f"QUERY: {query}")
    print("=" * 70)

    results = retriever.retrieve(
        query,
        top_k=10,
    )

    for i, result in enumerate(results, start=1):

        print(
            f"{i:2}. "
            f"{result['course']:<45} "
            f"score={result['score']:.4f}"
        )


if __name__ == "__main__":
    main()