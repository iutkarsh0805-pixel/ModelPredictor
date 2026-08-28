import json
from pathlib import Path


class TimeAwareLearningPlan:
    """
    Converts a dependency-aware learning path into a
    realistic time-based learning schedule.

    Inputs:
        - learning path
        - learner profile
        - skill metadata

    Output:
        - estimated hours per skill
        - weeks required per skill
        - cumulative timeline
        - total estimated duration
    """

    def __init__(self, metadata_path):
        self.metadata_path = Path(metadata_path)

        if not self.metadata_path.exists():
            raise FileNotFoundError(
                f"Skill metadata not found: {self.metadata_path}"
            )

        with open(
            self.metadata_path,
            "r",
            encoding="utf-8",
        ) as file:
            self.metadata = json.load(file)

    def build(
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

        planned_steps = []

        cumulative_hours = 0.0
        cumulative_weeks = 0.0

        for step in steps:
            skill_id = step["skill_id"]

            metadata = self.metadata.get(skill_id)

            if metadata is None:
                raise ValueError(
                    f"Missing estimated hours for skill: "
                    f"{skill_id}"
                )

            estimated_hours = float(
                metadata["estimated_hours"]
            )

            weeks = estimated_hours / hours_per_week

            cumulative_hours += estimated_hours
            cumulative_weeks += weeks

            planned_steps.append({
                "step": step["step"],
                "skill_id": skill_id,
                "skill_name": step["skill_name"],
                "estimated_hours": estimated_hours,
                "hours_per_week": hours_per_week,
                "estimated_weeks": round(
                    weeks,
                    2,
                ),
                "cumulative_hours": round(
                    cumulative_hours,
                    2,
                ),
                "cumulative_weeks": round(
                    cumulative_weeks,
                    2,
                ),
                "priority_score": step[
                    "priority_score"
                ],
                "required_prerequisites": step[
                    "required_prerequisites"
                ],
                "reason": step["reason"],
            })

        total_hours = cumulative_hours
        total_weeks = total_hours / hours_per_week

        return {
            "career_id": learning_path[
                "career_id"
            ],
            "career_name": learning_path[
                "career_name"
            ],
            "hours_per_week": hours_per_week,
            "total_hours": round(
                total_hours,
                2,
            ),
            "total_weeks": round(
                total_weeks,
                2,
            ),
            "steps": planned_steps,
        }

    def get_skill_estimated_hours(
        self,
        skill_id,
    ):
        metadata = self.metadata.get(skill_id)

        if metadata is None:
            raise ValueError(
                f"Unknown skill metadata: {skill_id}"
            )

        return float(
            metadata["estimated_hours"]
        )