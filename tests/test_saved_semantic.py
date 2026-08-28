from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)


def main():
    retriever = SemanticResourceRetriever.load(
        "models/semantic_retriever"
    )

    query = "machine learning"

    results = retriever.retrieve(
        query,
        top_k=10,
    )

    print()
    print("=" * 70)
    print(f"QUERY: {query}")
    print("=" * 70)

    for i, result in enumerate(results, start=1):
        print(
            f"{i:2}. "
            f"{result['course']:<45} "
            f"score={result['score']:.4f}"
        )


if __name__ == "__main__":
    main()