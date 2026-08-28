import json

from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.time_planner import TimePlanner
from src.resource_recommender import ResourceRecommender
from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)
from src.learner_profile import LearnerProfile
from src.personalized_plan import PersonalizedPlan


def main():

    print("=" * 70)
    print("SEQUENTIA PERSONALIZED LEARNING PLAN")
    print("=" * 70)

    # --------------------------------------------------
    # Career graph
    # --------------------------------------------------

    print("\nLoading career graph...")

    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    print(
        f"Career: {graph.career_name}"
    )

    # --------------------------------------------------
    # Skill ranking
    # --------------------------------------------------

    print("\nInitializing skill ranker...")

    ranker = SkillRanker(graph)

    # --------------------------------------------------
    # Learning path
    # --------------------------------------------------

    print("\nInitializing learning path builder...")

    path_builder = LearningPathBuilder(
        graph,
        ranker,
    )

    # --------------------------------------------------
    # Skill metadata
    # --------------------------------------------------

    print("\nLoading skill metadata...")

    with open(
        "data/skill_metadata.json",
        "r",
        encoding="utf-8",
    ) as file:

        skill_metadata = json.load(file)

    # --------------------------------------------------
    # Time planner
    # --------------------------------------------------

    print("\nInitializing time planner...")

    time_planner = TimePlanner(
        skill_metadata
    )

    # --------------------------------------------------
    # Semantic retriever
    # --------------------------------------------------

    print(
        "\nLoading saved semantic retriever..."
    )

    retriever = SemanticResourceRetriever.load(
        "models/semantic_retriever"
    )

    # --------------------------------------------------
    # Resource recommender
    # --------------------------------------------------

    print(
        "\nInitializing resource recommender..."
    )

    resource_recommender = ResourceRecommender(
        retriever,
        graph,
    )

    # --------------------------------------------------
    # Learner profile
    # --------------------------------------------------

    print("\nCreating learner profile...")

    profile = LearnerProfile(
        career_id="machine_learning_engineer",

        known_skills={
            "python",
            "numpy",
            "pandas",
            "git",
        },

        target_skills=None,

        hours_per_week=12,
    )

    # --------------------------------------------------
    # Personalized plan
    # --------------------------------------------------

    print(
        "\nBuilding personalized plan..."
    )

    planner = PersonalizedPlan(
        career_graph=graph,
        learning_path_builder=path_builder,
        time_planner=time_planner,
        resource_recommender=resource_recommender,
    )

    plan = planner.build(
        learner_profile=profile,
        top_resources_per_skill=3,
    )

    # --------------------------------------------------
    # Output
    # --------------------------------------------------

    print("\n")
    print("=" * 70)
    print("PERSONALIZED PLAN")
    print("=" * 70)

    print(
        f"\nCareer: "
        f"{plan['career']['name']}"
    )

    print(
        f"Known skills: "
        f"{len(plan['learner']['known_skills'])}"
    )

    print(
        f"Learning skills: "
        f"{plan['summary']['total_skills']}"
    )

    print(
        f"Total hours: "
        f"{plan['summary']['total_hours']}"
    )

    print(
        f"Hours/week: "
        f"{plan['learner']['hours_per_week']}"
    )

    print(
        f"Estimated duration: "
        f"{plan['summary']['estimated_weeks']} weeks"
    )

    # --------------------------------------------------
    # Weekly plan
    # --------------------------------------------------

    print("\n")
    print("=" * 70)
    print("WEEKLY PLAN")
    print("=" * 70)

    for week in plan["weekly_plan"]:

        print(
            f"\nWEEK {week['week']}"
            f"  ({week['hours']}h)"
        )

        for item in week["skills"]:

            print(
                f"\n  → {item['skill_name']}"
                f" | {item['hours']}h"
            )

            resources = item["resources"]

            for resource in resources:

                print(
                    f"      • "
                    f"{resource['course']}"
                    f" | "
                    f"{resource['relationship']}"
                    f" | "
                    f"{resource['relevance_score']}"
                )


if __name__ == "__main__":
    main()