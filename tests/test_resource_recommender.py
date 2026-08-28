from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)

from src.resource_recommender import (
    ResourceRecommender,
)

from src.career_graph import (
    CareerGraph,
)


def main():

    print("Loading saved semantic retriever...")

    retriever = SemanticResourceRetriever.load(
        "models/semantic_retriever"
    )

    print("Loading career graph...")

    graph = CareerGraph(
    "data/career_graphs/machine_learning_engineer.json"
)
    recommender = ResourceRecommender(
        retriever,
        graph,
    )

    skills = [
        "Probability",
        "Linear Algebra",
        "Machine Learning",
    ]

    for skill in skills:

        print("\n" + "=" * 70)
        print(f"SKILL: {skill}")
        print("=" * 70)

        recommendations = recommender.recommend(
            skill_name=skill,
            top_k=5,
            candidate_k=20,
        )

        for item in recommendations:

            print(
                f"\n{item['rank']}. "
                f"{item['course']}"
            )

            print(
                f"   Relationship: "
                f"{item['relationship']}"
            )

            if item["supporting_skill"]:
                print(
                    f"   Supporting skill: "
                    f"{item['supporting_skill']}"
                )

            print(
                f"   Semantic score: "
                f"{item['semantic_score']}"
            )

            print(
                f"   Title match: "
                f"{item['title_match_score']}"
            )

            print(
                f"   Relevance score: "
                f"{item['relevance_score']}"
            )

            print(
                f"   Why: "
                f"{item['reason']}"
            )


if __name__ == "__main__":
    main()