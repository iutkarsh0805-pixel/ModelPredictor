from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.time_aware_plan import TimeAwareLearningPlan
from src.progress_tracker import ProgressTracker


def main():

    print("=" * 70)
    print("SEQUENTIA PROGRESS TRACKER")
    print("=" * 70)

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

    learning_path = builder.build(
        known_skills=known_skills
    )

    planner = TimeAwareLearningPlan(
        "data/skill_metadata.json"
    )

    plan = planner.build(
        learning_path=learning_path,
        hours_per_week=12,
    )

    tracker = ProgressTracker(plan)

    print("\nINITIAL STATE")

    print(
        tracker.summary()
    )

    current = tracker.get_current_skill()

    print(
        f"\nCurrent skill: "
        f"{current['skill_name']}"
    )

    print("\nStarting Probability...")

    tracker.start_skill(
        "probability"
    )

    tracker.add_hours(
        "probability",
        6,
    )

    print(
        tracker.get_skill_progress(
            "probability"
        )
    )

    print("\nCompleting Probability...")

    tracker.complete_skill(
        "probability"
    )

    print(
        tracker.summary()
    )

    current = tracker.get_current_skill()

    print(
        f"\nNext skill: "
        f"{current['skill_name']}"
    )

    print("\nAdding 7 hours to Statistics...")

    tracker.add_hours(
        "statistics",
        7,
    )

    print(
        tracker.get_skill_progress(
            "statistics"
        )
    )

    print("\nFINAL SUMMARY")

    summary = tracker.summary()

    print(
        f"Completed: "
        f"{summary['completed_skills']}"
    )

    print(
        f"In progress: "
        f"{summary['in_progress_skills']}"
    )

    print(
        f"Remaining: "
        f"{summary['remaining_skills']}"
    )

    print(
        f"Hours spent: "
        f"{summary['hours_spent']}"
    )

    print(
        f"Remaining hours: "
        f"{summary['remaining_hours']}"
    )

    print(
        f"Progress: "
        f"{summary['progress_percentage']}%"
    )


if __name__ == "__main__":
    main()