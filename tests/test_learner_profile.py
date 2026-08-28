from src.learner_profile import LearnerProfile


def main():

    print("=" * 70)
    print("SEQUENTIA LEARNER PROFILE")
    print("=" * 70)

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

    print("\nCareer:")
    print(profile.career_id)

    print("\nKnown skills:")

    for skill in profile.get_known_skills():
        print(f"  ✓ {skill}")

    print("\nHours per week:")
    print(profile.hours_per_week)

    print("\nProfile:")

    print(profile.to_dict())


if __name__ == "__main__":
    main()