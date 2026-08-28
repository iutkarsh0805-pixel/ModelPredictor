import pandas as pd

from src.retrieval.tfidf_retriever import TfidfResourceRetriever


def main():
    print("Loading dataset...")

    train_df = pd.read_csv("data/train.csv")

    print(f"Training rows: {len(train_df):,}")

    print("\nFitting TF-IDF retriever...")

    retriever = TfidfResourceRetriever()
    retriever.fit(train_df)

    print("Retriever ready.")

    query = "machine learning"

    print(f"\nQuery: {query}")
    print("\nTop recommendations:\n")

    results = retriever.retrieve(query, top_k=10)

    for i, result in enumerate(results, start=1):
        print(
            f"{i:2}. "
            f"{result['course']} "
            f"(score={result['score']:.4f})"
        )


if __name__ == "__main__":
    main()