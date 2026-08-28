import pandas as pd

from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)


def main():
    print("Loading training dataset...")

    train_df = pd.read_csv("data/train.csv")

    print(
        f"Training rows: {len(train_df):,}"
    )

    retriever = SemanticResourceRetriever()

    retriever.fit(train_df)

    retriever.save(
        "models/semantic_retriever"
    )

    print("\nSemantic index created successfully.")


if __name__ == "__main__":
    main()