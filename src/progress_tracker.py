
import json
from pathlib import Path
class ProgressTracker:
    """
    Tracks learner progress through a career learning plan.

    The tracker is initialized from:

        CareerGraph
            +
        LearnerProfile
            +
        LearningPathBuilder

    and maintains runtime progress for each skill.

    Responsibilities:
        - Build the learner's learning path
        - Track skill status
        - Track hours spent
        - Mark skills as in-progress/completed
        - Calculate progress
        - Calculate remaining hours
        - Identify current skill
        - Expose learner progress summary
    """

    VALID_STATUSES = {
        "not_started",
        "in_progress",
        "completed",
    }

    def __init__(
        self,
        career_graph=None,
        learner_profile=None,
        learning_path=None,
        skill_metadata=None,
    ):
        """
        Initialize progress tracking.

        Preferred usage:

            ProgressTracker(
                career_graph=graph,
                learner_profile=profile,
                learning_path=learning_path,
            )

        `learning_path` may be supplied directly when it has
        already been built by LearningPathBuilder.
        """

        if learning_path is None:
            raise ValueError(
                "learning_path must be provided."
            )

        if not learning_path.get("steps"):
            raise ValueError(
                "learning_path must contain steps."
            )

        self.plan = learning_path
        self.career_graph = career_graph
        self.learner_profile = learner_profile

        self.skills = {}

        skill_metadata = skill_metadata or {}

        for step in learning_path["steps"]:
            skill_id = step["skill_id"]

            estimated_hours = step.get(
                "estimated_hours"
            )

            # Allow metadata to provide estimated hours.
            if estimated_hours is None:
                metadata = skill_metadata.get(
                    skill_id,
                    {},
                )

                estimated_hours = metadata.get(
                    "estimated_hours",
                    0,
                )

            self.skills[skill_id] = {
                "skill_id": skill_id,
                "skill_name": step["skill_name"],
                "estimated_hours": float(
                    estimated_hours
                ),
                "hours_spent": 0.0,
                "status": "not_started",
                "step": step["step"],
            }

        # Skills already known by the learner should
        # not appear as unfinished work.
        if learner_profile is not None:
            known_skills = set(
                learner_profile.get_known_skills()
            )

            for skill_id in known_skills:
                if skill_id in self.skills:
                    self.skills[skill_id][
                        "status"
                    ] = "completed"

                    self.skills[skill_id][
                        "hours_spent"
                    ] = self.skills[skill_id][
                        "estimated_hours"
                    ]

    # ---------------------------------------------------------
    # Skill state
    # ---------------------------------------------------------

    def start_skill(self, skill_id):
        self._validate_skill(skill_id)

        skill = self.skills[skill_id]

        if skill["status"] == "completed":
            return self._snapshot(skill)

        skill["status"] = "in_progress"

        return self._snapshot(skill)

    def add_hours(self, skill_id, hours):
        self._validate_skill(skill_id)

        if hours <= 0:
            raise ValueError(
                "hours must be greater than 0."
            )

        skill = self.skills[skill_id]

        if skill["status"] == "completed":
            return self._snapshot(skill)

        skill["status"] = "in_progress"

        skill["hours_spent"] += float(hours)

        if (
            skill["hours_spent"]
            >= skill["estimated_hours"]
        ):
            skill["hours_spent"] = min(
                skill["hours_spent"],
                skill["estimated_hours"],
            )

            skill["status"] = "completed"

        return self._snapshot(skill)

    def complete_skill(self, skill_id):
        self._validate_skill(skill_id)

        skill = self.skills[skill_id]

        skill["hours_spent"] = (
            skill["estimated_hours"]
        )

        skill["status"] = "completed"

        return self._snapshot(skill)

    # ---------------------------------------------------------
    # Current / completed / remaining
    # ---------------------------------------------------------

    def get_current_skill(self):
        """
        Return the first incomplete skill in
        learning-path order.
        """

        ordered = sorted(
            self.skills.values(),
            key=lambda item: item["step"],
        )

        for skill in ordered:
            if skill["status"] != "completed":
                return self._snapshot(skill)

        return None

    def get_completed_skills(self):
        return [
            self._snapshot(skill)
            for skill in sorted(
                self.skills.values(),
                key=lambda item: item["step"],
            )
            if skill["status"] == "completed"
        ]

    def get_remaining_skills(self):
        return [
            self._snapshot(skill)
            for skill in sorted(
                self.skills.values(),
                key=lambda item: item["step"],
            )
            if skill["status"] != "completed"
        ]

    # ---------------------------------------------------------
    # Progress calculations
    # ---------------------------------------------------------

    def get_progress_percentage(self):
        total_hours = sum(
            skill["estimated_hours"]
            for skill in self.skills.values()
        )

        if total_hours == 0:
            return 100.0

        completed_hours = sum(
            min(
                skill["hours_spent"],
                skill["estimated_hours"],
            )
            for skill in self.skills.values()
        )

        return round(
            (completed_hours / total_hours) * 100,
            2,
        )

    def get_remaining_hours(self):
        return round(
            sum(
                max(
                    skill["estimated_hours"]
                    - skill["hours_spent"],
                    0,
                )
                for skill in self.skills.values()
            ),
            2,
        )

    def get_total_hours_spent(self):
        return round(
            sum(
                skill["hours_spent"]
                for skill in self.skills.values()
            ),
            2,
        )

    # ---------------------------------------------------------
    # Individual skill information
    # ---------------------------------------------------------

    def get_status(self, skill_id):
        self._validate_skill(skill_id)

        return self.skills[skill_id]["status"]

    def get_skill_progress(self, skill_id):
        self._validate_skill(skill_id)

        skill = self.skills[skill_id]

        percentage = (
            skill["hours_spent"]
            / skill["estimated_hours"]
            * 100
            if skill["estimated_hours"] > 0
            else 100
        )

        return {
            **self._snapshot(skill),
            "progress_percentage": round(
                min(percentage, 100),
                2,
            ),
        }

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    def summary(self):
        total_skills = len(self.skills)

        completed = sum(
            1
            for skill in self.skills.values()
            if skill["status"] == "completed"
        )

        in_progress = sum(
            1
            for skill in self.skills.values()
            if skill["status"] == "in_progress"
        )

        return {
            "career_id": self.plan["career_id"],
            "career_name": self.plan["career_name"],
            "total_skills": total_skills,
            "completed_skills": completed,
            "in_progress_skills": in_progress,
            "remaining_skills": (
                total_skills - completed
            ),
            "total_hours": self.plan.get(
                "total_hours",
                0,
            ),
            "hours_spent": self.get_total_hours_spent(),
            "remaining_hours": self.get_remaining_hours(),
            "progress_percentage": (
                self.get_progress_percentage()
            ),
            "current_skill": (
                self.get_current_skill()
            ),
        }

    # ---------------------------------------------------------
    # Internal helpers
    # ---------------------------------------------------------

    def _validate_skill(self, skill_id):
        if skill_id not in self.skills:
            raise ValueError(
                f"Unknown skill in learning plan: "
                f"{skill_id}"
            )

    def _snapshot(self, skill):
        return {
            "skill_id": skill["skill_id"],
            "skill_name": skill["skill_name"],
            "estimated_hours": skill[
                "estimated_hours"
            ],
            "hours_spent": round(
                skill["hours_spent"],
                2,
            ),
            "status": skill["status"],
            "step": skill["step"],
        }
    def save(self, path):
        """
        Save current learner progress to disk.
        """

        path = Path(path)

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        data = {
            skill_id: {
                "hours_spent": skill["hours_spent"],
                "status": skill["status"],
            }
            for skill_id, skill in self.skills.items()
        }

        with open(
            path,
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                data,
                f,
                indent=2,
            )
    def load(self, path):
        """
        Load previously saved learner progress.
        """

        path = Path(path)

        if not path.exists():
            return

        with open(
            path,
            "r",
            encoding="utf-8",
        ) as f:
            data = json.load(f)

        for skill_id, progress in data.items():

            if skill_id not in self.skills:
                continue

            skill = self.skills[skill_id]

            hours_spent = float(
                progress.get(
                    "hours_spent",
                    0,
                )
            )

            skill["hours_spent"] = min(
                max(hours_spent, 0),
                skill["estimated_hours"],
            )

            status = progress.get(
                "status",
                "not_started",
            )

            if status in self.VALID_STATUSES:
                skill["status"] = status

            if (
                skill["hours_spent"]
                >= skill["estimated_hours"]
            ):
                skill["hours_spent"] = (
                    skill["estimated_hours"]
                )
                skill["status"] = "completed"