import json
from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.learner_profile import LearnerProfile
from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)
from src.resource_recommender import (
    ResourceRecommender,
)
from src.llm_planner import LLMPlanner
from src.learning_plan_service import (
    LearningPlanService,
)
from src.progress_tracker import ProgressTracker


def main():

    print("=" * 70)
    print("SEQUENTIA COMPLETE LEARNING PLAN")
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
    # Learner
    # --------------------------------------------------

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

    print("\nLearner:")
    print(profile.to_dict())

    # --------------------------------------------------
    # Skill ranker
    # --------------------------------------------------

    print("\nInitializing skill ranker...")

    ranker = SkillRanker(
        graph
    )

    # --------------------------------------------------
    # Learning path
    # --------------------------------------------------

    print(
        "Initializing learning path builder..."
    )

    path_builder = LearningPathBuilder(
        graph,
        ranker,
    )

    # --------------------------------------------------
    # Semantic retriever
    # --------------------------------------------------

    print(
        "\nLoading semantic retriever..."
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
    # Skill metadata
    # --------------------------------------------------

    print(
        "\nLoading skill metadata..."
    )

    with open(
        "data/skill_metadata.json",
        "r",
        encoding="utf-8",
    ) as f:
        skill_metadata = json.load(f)

    print(
        f"Loaded metadata for "
        f"{len(skill_metadata)} skills."
    )

    # --------------------------------------------------
    # Gemini
    # --------------------------------------------------

    print(
        "\nInitializing Gemini..."
    )

    llm_planner = LLMPlanner(
        model="gemini-3.6-flash"
    )

    # --------------------------------------------------
    # Complete service
    # --------------------------------------------------

    print(
        "\nInitializing learning plan service..."
    )

    service = LearningPlanService(
    career_graph=graph,
    skill_ranker=ranker,
    learning_path_builder=path_builder,
    resource_recommender=resource_recommender,
    progress_tracker=None,
    llm_planner=llm_planner,
    skill_metadata=skill_metadata,
)

    # --------------------------------------------------
    # Generate
    # --------------------------------------------------

    print(
        "\nGenerating complete plan..."
    )

    plan = service.generate_plan(
        profile
    )

    # --------------------------------------------------
    # Print summary
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("PLAN SUMMARY")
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
        f"Learning steps: "
        f"{plan['learning_path']['total_steps']}"
    )

    print(
        f"Hours/week: "
        f"{plan['weekly_plan']['hours_per_week']}"
    )

    print(
        f"Total weeks: "
        f"{plan['weekly_plan']['total_weeks']}"
    )

    # --------------------------------------------------
    # Progress
    # --------------------------------------------------

    print("\nPROGRESS")
    print("-" * 70)

    progress = plan.get(
        "progress"
    )

    if progress:

        print(
            f"Completed skills: "
            f"{progress.get('completed_skills', 0)}"
        )

        print(
            f"In-progress skills: "
            f"{progress.get('in_progress_skills', 0)}"
        )

        print(
            f"Remaining skills: "
            f"{progress.get('remaining_skills', 0)}"
        )

        print(
            f"Hours spent: "
            f"{progress.get('hours_spent', 0)}"
        )

        print(
            f"Remaining hours: "
            f"{progress.get('remaining_hours', 0)}"
        )

        print(
            f"Progress: "
            f"{progress.get('progress_percentage', 0)}%"
        )

        current_skill = progress.get(
            "current_skill"
        )

        if current_skill:

            print(
                f"Current skill: "
                f"{current_skill['skill_name']}"
            )

    else:

        print(
            "Progress tracker unavailable."
        )

    # --------------------------------------------------
    # First steps
    # --------------------------------------------------

    print("\nFIRST 5 STEPS")
    print("-" * 70)

    for step in plan[
        "learning_path"
    ]["steps"][:5]:

        print(
            f"{step['step']}. "
            f"{step['skill_name']}"
        )

        print(
            f"   Priority: "
            f"{step['priority_score']}"
        )

        print(
            f"   Estimated hours: "
            f"{step.get('estimated_hours', 0)}"
        )

        print(
            f"   Resources: "
            f"{len(step['resources'])}"
        )

    # --------------------------------------------------
    # Weekly plan
    # --------------------------------------------------

    print("\nWEEKLY PLAN")
    print("-" * 70)

    for week in plan[
        "weekly_plan"
    ]["weeks"][:5]:

        print(
            f"\nWeek {week['week']} "
            f"({week['total_hours']} hours)"
        )

        for skill in week["skills"]:

            print(
                f"  - "
                f"{skill['skill_name']}: "
                f"{skill['hours']}h"
            )
        # --------------------------------------------------
    # Test progress persistence
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print("PROGRESS PERSISTENCE TEST")
    print("=" * 70)

    progress_tracker = service.progress_tracker

    print("\nStarting Probability...")
    progress_tracker.start_skill("probability")

    print("Adding 5 hours...")
    progress_tracker.add_hours(
        "probability",
        5,
    )

    print("\nProgress before save:")
    print(
        progress_tracker.get_skill_progress(
            "probability"
        )
    )

    progress_path = "data/progress.json"

    progress_tracker.save(
        progress_path
    )
    print("\nCreating fresh progress tracker...")

    fresh_tracker = ProgressTracker(
        learning_path=plan["learning_path"],
        learner_profile=profile,
    )

    fresh_tracker.load(
        progress_path
    )

    print("\nLoaded progress:")
    print(
        fresh_tracker.get_skill_progress(
            "probability"
        )
    )

    print(
        f"\nProgress saved to: "
        f"{progress_path}"
    )
    # --------------------------------------------------
    # AI guidance
    # --------------------------------------------------

    print("\nAI GUIDANCE")
    print("-" * 70)

    ai = plan.get(
        "ai_guidance"
    )

    if ai:

        print(
            f"\nSummary:\n"
            f"{ai.get('summary', '')}"
        )

        print(
            f"\nWhy this order:\n"
            f"{ai.get('why_this_order', '')}"
        )

        print(
            f"\nWeekly strategy:\n"
            f"{ai.get('weekly_strategy', '')}"
        )

        print(
            f"\nFirst skill:\n"
            f"{ai.get('first_skill', '')}"
        )

        important_notes = ai.get(
            "important_notes"
        )

        if important_notes:

            print(
                "\nImportant notes:"
            )

            if isinstance(
                important_notes,
                list,
            ):
                for note in important_notes:
                    print(
                        f"  - {note}"
                    )
            else:
                print(
                    f"  {important_notes}"
                )

    else:

        print(
            "LLM guidance disabled."
        )


if __name__ == "__main__":
    main()
