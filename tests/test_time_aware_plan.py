from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.time_aware_plan import TimeAwareLearningPlan


def main():

    print("=" * 70)
    print("SEQUENTIA TIME-AWARE LEARNING PLAN")
    print("=" * 70)

    print("\nLoading career graph...")

    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    ranker = SkillRanker(graph)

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

    print("\nBuilding learning path...")

    learning_path = builder.build(
        known_skills=known_skills
    )

    planner = TimeAwareLearningPlan(
        "data/skill_metadata.json"
    )

    hours_per_week = 12

    plan = planner.build(
        learning_path=learning_path,
        hours_per_week=hours_per_week,
    )

    print("\n" + "=" * 70)
    print("TIME-AWARE PLAN")
    print("=" * 70)

    print(
        f"\nCareer: {plan['career_name']}"
    )

    print(
        f"Hours/week: {plan['hours_per_week']}"
    )

    print(
        f"Total estimated hours: "
        f"{plan['total_hours']}"
    )

    print(
        f"Estimated duration: "
        f"{plan['total_weeks']} weeks"
    )

    print("\n" + "=" * 70)
    print("TIMELINE")
    print("=" * 70)

    for step in plan["steps"]:

        print(
            f"\nSTEP {step['step']}"
        )

        print(
            f"  Skill: {step['skill_name']}"
        )

        print(
            f"  Estimated hours: "
            f"{step['estimated_hours']}"
        )

        print(
            f"  Estimated weeks: "
            f"{step['estimated_weeks']}"
        )

        print(
            f"  Cumulative weeks: "
            f"{step['cumulative_weeks']}"
        )


if __name__ == "__main__":
    main()