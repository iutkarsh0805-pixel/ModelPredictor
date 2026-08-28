from src.career_graph import CareerGraph
from src.skill_gap import SkillGapEngine


def main():
    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    engine = SkillGapEngine(graph)

    current_skills = [
        "python",
        "numpy",
        "pandas",
        "git"
    ]

    result = engine.analyze(current_skills)

    print("=" * 70)
    print("SEQUENTIA SKILL GAP ANALYSIS")
    print("=" * 70)

    print(
        f"\nCareer: {result['career']}"
    )

    print("\nKNOWN SKILLS")

    for skill in result["known_skills"]:
        print(f"  ✓ {skill['name']}")

    print("\nCURRENTLY LEARNABLE")

    for skill in result["next_skills"]:
        print(
            f"  → {skill['name']}"
            f" | importance={skill['importance']}"
        )

    print("\nRECOMMENDED PREREQUISITES")

    for skill in result["recommended_skills"]:
        missing = [
            graph.get_skill(
                prerequisite
            )["name"]
            for prerequisite
            in skill["recommended_missing"]
        ]

        print(
            f"  ○ {skill['name']}"
            f" | recommended: {', '.join(missing)}"
        )

    print("\nBLOCKED SKILLS")

    for skill in result["blocked_skills"]:

        required = [
            graph.get_skill(
                prerequisite
            )["name"]
            for prerequisite
            in skill["required_missing"]
        ]

        print(
            f"  🔒 {skill['name']}"
        )

        print(
            f"     Required: {', '.join(required)}"
        )

    print("\nSUMMARY")

    print(
        f"  Total skills: "
        f"{result['skill_count']['total']}"
    )

    print(
        f"  Known: "
        f"{result['skill_count']['known']}"
    )

    print(
        f"  Missing: "
        f"{result['skill_count']['missing']}"
    )

    print(
        f"  Blocked: "
        f"{result['skill_count']['blocked']}"
    )

    print(
        f"  Currently learnable: "
        f"{result['skill_count']['next']}"
    )


if __name__ == "__main__":
    main()