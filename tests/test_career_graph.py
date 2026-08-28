from src.career_graph import CareerGraph


def main():
    graph = CareerGraph(
        "data/career_graphs/"
        "machine_learning_engineer.json"
    )

    print("=" * 70)
    print("CAREER GRAPH")
    print("=" * 70)

    print(
        f"Career: {graph.career_name}"
    )

    print(
        f"Version: {graph.version}"
    )

    print(
        f"Skills: {len(graph.get_all_skills())}"
    )

    print("\nMachine Learning prerequisites:")

    prerequisites = graph.get_prerequisites(
        "machine_learning"
    )

    for prerequisite in prerequisites:
        skill = graph.get_skill(
            prerequisite["skill"]
        )

        print(
            f"  - {skill['name']}"
            f" [{prerequisite['type']}]"
        )

    print(
        "\nRequired Machine Learning prerequisites:"
    )

    for skill_id in graph.get_required_prerequisites(
        "machine_learning"
    ):
        skill = graph.get_skill(skill_id)

        print(
            f"  - {skill['name']}"
        )

    print(
        "\nRecommended Machine Learning prerequisites:"
    )

    for skill_id in graph.get_recommended_prerequisites(
        "machine_learning"
    ):
        skill = graph.get_skill(skill_id)

        print(
            f"  - {skill['name']}"
        )

    print(
        "\nSkills unlocked by Machine Learning:"
    )

    for skill in graph.get_dependents(
        "machine_learning"
    ):
        print(
            f"  - {skill['name']}"
        )


if __name__ == "__main__":
    main()