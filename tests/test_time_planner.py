import json

from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.time_planner import TimePlanner


def main():

    print("=" * 70)
    print("SEQUENTIA TIME-AWARE LEARNING PLAN")
    print("=" * 70)

    print("\nLoading career graph...")

    graph = CareerGraph(
        "data/career_graphs/machine_learning_engineer.json"
    )

    print(
        f"Career: {graph.career_name}"
    )

    print("\nInitializing skill ranker...")

    ranker = SkillRanker(graph)

    print("\nBuilding learning path...")

    builder = LearningPathBuilder(
        graph,
        ranker,
    )

    known_skills = {
        "python",
        "numpy",
        "pandas",
        "git",
    }

    learning_path = builder.build(
        known_skills=known_skills
    )

    print(
        f"Learning steps: "
        f"{learning_path['total_steps']}"
    )

    print("\nLoading skill metadata...")

    with open(
        "data/skill_metadata.json",
        "r",
        encoding="utf-8",
    ) as file:
        skill_metadata = json.load(file)

    planner = TimePlanner(
        skill_metadata
    )

    hours_per_week = 12

    print(
        f"Learner availability: "
        f"{hours_per_week} hours/week"
    )

    schedule = planner.build_schedule(
        learning_path,
        hours_per_week,
    )

    print("\n" + "=" * 70)
    print("TIME-AWARE LEARNING PLAN")
    print("=" * 70)

    print(
        f"\nTotal learning hours: "
        f"{schedule['total_hours']}"
    )

    print(
        f"Hours per week: "
        f"{schedule['hours_per_week']}"
    )

    print(
        f"Estimated duration: "
        f"{schedule['estimated_weeks']} weeks"
    )

    for week in schedule["weeks"]:

        print(
            f"\nWEEK {week['week']}"
        )

        print(
            f"Total hours: "
            f"{week['hours']}"
        )

        for item in week["skills"]:

            print(
                f"  → {item['skill_name']}"
                f" | {item['hours']}h"
            )


if __name__ == "__main__":
    main()