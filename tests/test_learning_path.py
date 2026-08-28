from src.career_graph import CareerGraph
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder


def main():

    print("=" * 70)
    print("SEQUENTIA LEARNING PATH")
    print("=" * 70)

    print("\nLoading career graph...")

    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    print(
        f"Career: {graph.career_name}"
    )

    print("\nInitializing skill ranker...")

    ranker = SkillRanker(
        graph
    )

    path_builder = LearningPathBuilder(
        graph,
        ranker,
    )

    known_skills = [
        "python",
        "numpy",
        "pandas",
        "git",
    ]

    print("\nKNOWN SKILLS")

    for skill_id in known_skills:

        skill = graph.get_skill(
            skill_id
        )

        if skill:
            print(
                f"  ✓ {skill['name']}"
            )

    print("\nCURRENTLY LEARNABLE")

    learnable = path_builder.get_currently_learnable(
        known_skills
    )

    ranked = ranker.rank(
        learnable
    )

    for index, item in enumerate(
        ranked,
        start=1,
    ):
        print(
            f"  {index}. "
            f"{item['skill_name']} "
            f"(priority="
            f"{item['priority_score']})"
        )

    print("\nBUILDING COMPLETE LEARNING PATH...")

    result = path_builder.build(
        known_skills
    )

    print("\n" + "=" * 70)
    print("LEARNING PATH")
    print("=" * 70)

    print(
        f"\nCareer: {result['career_name']}"
    )

    print(
        f"Total steps: "
        f"{result['total_steps']}"
    )

    for step in result["steps"]:

        print(
            f"\nSTEP {step['step']}"
        )

        print(
            f"  Skill: "
            f"{step['skill_name']}"
        )

        print(
            f"  Priority: "
            f"{step['priority_score']}"
        )

        prerequisites = step[
            "required_prerequisites"
        ]

        if prerequisites:

            prerequisite_names = []

            for prerequisite in prerequisites:

                skill = graph.get_skill(
                    prerequisite
                )

                if skill:
                    prerequisite_names.append(
                        skill["name"]
                    )

            print(
                "  Required prerequisites: "
                + ", ".join(
                    prerequisite_names
                )
            )
        else:

            print(
                "  Required prerequisites: None"
            )

        print(
            f"  Why: "
            f"{step['reason']}"
        )


if __name__ == "__main__":
    main()