from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.retrieval.semantic_retriever import SemanticResourceRetriever
from src.resource_recommender import ResourceRecommender
from src.learning_plan import LearningPlanBuilder


def main():

    print("=" * 70)
    print("SEQUENTIA COMPLETE LEARNING PLAN")
    print("=" * 70)

    graph = CareerGraph(
        "data/career_graphs/machine_learning_engineer.json"
    )

    ranker = SkillRanker(graph)

    path_builder = LearningPathBuilder(
        graph,
        ranker,
    )

    retriever = SemanticResourceRetriever.load(
        "models/semantic_retriever"
    )

    recommender = ResourceRecommender(
        retriever,
        graph,
    )

    planner = LearningPlanBuilder(
        path_builder,
        recommender,
    )

    plan = planner.build(
        known_skills=[
            "python",
            "numpy",
            "pandas",
            "git",
        ],
        resources_per_skill=3,
    )

    print()
    print(f"Career: {plan['career_name']}")
    print(f"Total steps: {plan['total_steps']}")

    for step in plan["steps"]:

        print()
        print("=" * 70)
        print(
            f"STEP {step['step']}: "
            f"{step['skill_name']}"
        )
        print("=" * 70)

        print(
            f"Priority: "
            f"{step['priority_score']}"
        )

        prerequisites = step[
            "required_prerequisites"
        ]

        print(
            "Prerequisites: "
            + (
                ", ".join(prerequisites)
                if prerequisites
                else "None"
            )
        )

        print(
            f"Why: {step['reason']}"
        )

        print()
        print("RESOURCES")

        for resource in step["resources"]:

            print(
                f"  {resource['rank']}. "
                f"{resource['course']}"
            )

            print(
                f"     Relationship: "
                f"{resource['relationship']}"
            )

            if resource["supporting_skill"]:
                print(
                    f"     Supporting skill: "
                    f"{resource['supporting_skill']}"
                )

            print(
                f"     Relevance: "
                f"{resource['relevance_score']}"
            )

            print(
                f"     Why: "
                f"{resource['reason']}"
            )


if __name__ == "__main__":
    main()