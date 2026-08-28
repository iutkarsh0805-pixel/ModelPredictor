class TimePlanner:
    """
    Converts a dependency-aware learning path into
    a time-aware learning schedule.

    Example:

        Probability = 12 hours
        Learner = 12 hours/week

        Week 1:
            Probability: 12h

        Week 2:
            Statistics: 12h

        Week 3:
            Statistics: 2h
            Data Analysis: 10h

    The planner respects the ordering produced by
    LearningPathBuilder.
    """

    def __init__(self, skill_metadata):
        self.skill_metadata = skill_metadata

    def build_schedule(
        self,
        learning_path,
        hours_per_week,
    ):
        if hours_per_week <= 0:
            raise ValueError(
                "hours_per_week must be greater than 0."
            )

        if not learning_path:
            raise ValueError(
                "learning_path must not be empty."
            )

        steps = learning_path["steps"]

        weeks = []
        current_week = []
        remaining_hours = hours_per_week

        week_number = 1

        for step in steps:

            skill_id = step["skill_id"]

            estimated_hours = self._get_estimated_hours(
                skill_id
            )

            remaining_skill_hours = estimated_hours

            while remaining_skill_hours > 0:

                allocated_hours = min(
                    remaining_skill_hours,
                    remaining_hours,
                )

                current_week.append({
                    "skill_id": skill_id,
                    "skill_name": step["skill_name"],
                    "hours": allocated_hours,
                    "step": step["step"],
                })

                remaining_skill_hours -= allocated_hours
                remaining_hours -= allocated_hours

                if remaining_hours == 0:

                    weeks.append({
                        "week": week_number,
                        "hours": hours_per_week,
                        "skills": current_week,
                    })

                    week_number += 1
                    current_week = []
                    remaining_hours = hours_per_week

        if current_week:
            weeks.append({
                "week": week_number,
                "hours": round(
                    sum(
                        item["hours"]
                        for item in current_week
                    ),
                    2,
                ),
                "skills": current_week,
            })

        total_hours = sum(
            self._get_estimated_hours(
                step["skill_id"]
            )
            for step in steps
        )

        return {
            "total_hours": total_hours,
            "hours_per_week": hours_per_week,
            "estimated_weeks": len(weeks),
            "weeks": weeks,
        }

    def _get_estimated_hours(self, skill_id):
        metadata = self.skill_metadata.get(skill_id)

        if metadata is None:
            raise ValueError(
                f"No time estimate found for skill: "
                f"{skill_id}"
            )

        if isinstance(metadata, dict):
            hours = metadata.get(
                "estimated_hours"
            )
        else:
            hours = metadata

        if hours is None:
            raise ValueError(
                f"No estimated_hours for skill: "
                f"{skill_id}"
            )

        return float(hours)