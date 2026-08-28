from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.learner_profile import LearnerProfile
from src.llm_planner import LLMPlanner


def main():

    print("=" * 70)
    print("SEQUENTIA LLM PERSONALIZATION")
    print("=" * 70)

    print("\nLoading career graph...")

    graph = CareerGraph(
        "data/career_graphs/machine_learning_engineer.json"
    )

    ranker = SkillRanker(graph)

    builder = LearningPathBuilder(
        graph,
        ranker,
    )

    profile = LearnerProfile(
        career_id="machine_learning_engineer",
        known_skills=[
            "python",
            "numpy",
            "pandas",
            "git",
        ],
        hours_per_week=12,
    )

    print("\nBuilding deterministic learning path...")

    learning_path = builder.build(
        known_skills=profile.get_known_skills(),
        target_skills=profile.get_target_skills(),
    )

    print(
        f"Generated {learning_path['total_steps']} steps."
    )

    print("\nCalling Gemini...")

    planner = LLMPlanner()

    explanation = planner.explain_plan(
        learner_profile=profile.to_dict(),
        learning_path=learning_path,
    )

    print("\n" + "=" * 70)
    print("PERSONALIZED EXPLANATION")
    print("=" * 70)

    print(
        f"\nSummary:\n{explanation['summary']}"
    )

    print(
        f"\nWhy this order:\n"
        f"{explanation['why_this_order']}"
    )

    print(
        f"\nWeekly strategy:\n"
        f"{explanation['weekly_strategy']}"
    )

    print(
        f"\nFirst skill:\n"
        f"{explanation['first_skill']}"
    )

    print(
        f"\nMotivation:\n"
        f"{explanation['motivation']}"
    )

    print("\nImportant notes:")

    for note in explanation["important_notes"]:
        print(f"  • {note}")


if __name__ == "__main__":
    main()