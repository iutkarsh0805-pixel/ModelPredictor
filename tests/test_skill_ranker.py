from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker


def main():
    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    # Same currently-learnable skills produced
    # by your existing skill-gap test.
    learnable_skills = [
        "linear_algebra",
        "probability",
        "sql",
        "calculus",
    ]

    ranker = SkillRanker(graph)

    ranked = ranker.rank(learnable_skills)

    print("=" * 70)
    print("SEQUENTIA SKILL RANKING")
    print("=" * 70)

    print(f"\nCareer: {graph.career_name}")

    print("\nCURRENTLY LEARNABLE")

    for item in ranked:
        print(f"\n{item['rank']}. {item['skill_name']}")
        print(f"   Priority score: {item['priority_score']}")
        print(f"   Career importance: {item['career_importance']}")
        print(f"   Unlock value: {item['unlock_value']}")
        print(f"   Centrality: {item['centrality']}")
        print(f"   Why: {item['reason']}")

    if ranked:
        best = ranked[0]

        print("\n" + "=" * 70)
        print("NEXT RECOMMENDATION")
        print("=" * 70)

        print(f"\n→ {best['skill_name']}")
        print(f"Priority score: {best['priority_score']}")
        print(f"Why: {best['reason']}")


if __name__ == "__main__":
    main()