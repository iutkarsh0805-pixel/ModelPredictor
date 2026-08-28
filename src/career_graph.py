import json
from pathlib import Path


class CareerGraph:
    def __init__(self, graph_path):
        self.graph_path = Path(graph_path)

        if not self.graph_path.exists():
            raise FileNotFoundError(
                f"Career graph not found: {self.graph_path}"
            )

        with open(self.graph_path, "r", encoding="utf-8") as file:
            self.data = json.load(file)

        self.skills = {
            skill["id"]: skill
            for skill in self.data["skills"]
        }

    @property
    def career_id(self):
        return self.data["career_id"]

    @property
    def career_name(self):
        return self.data["career_name"]

    @property
    def version(self):
        return self.data.get("version", 1)

    def get_skill(self, skill_id):
        return self.skills.get(skill_id)

    def get_all_skills(self):
        return list(self.skills.values())

    def get_prerequisites(self, skill_id):
        """
        Return all prerequisite definitions for a skill.

        Each prerequisite looks like:

        {
            "skill": "probability",
            "type": "required"
        }
        """

        skill = self.get_skill(skill_id)

        if skill is None:
            raise ValueError(
                f"Unknown skill: {skill_id}"
            )

        return skill["prerequisites"]

    def get_required_prerequisites(self, skill_id):
        """
        Return only required prerequisite skill IDs.
        """

        prerequisites = self.get_prerequisites(skill_id)

        return [
            prerequisite["skill"]
            for prerequisite in prerequisites
            if prerequisite["type"] == "required"
        ]

    def get_recommended_prerequisites(self, skill_id):
        """
        Return only recommended prerequisite skill IDs.
        """

        prerequisites = self.get_prerequisites(skill_id)

        return [
            prerequisite["skill"]
            for prerequisite in prerequisites
            if prerequisite["type"] == "recommended"
        ]

    def get_dependents(self, skill_id):
        """
        Return skills that depend on the given skill.

        Both required and recommended relationships
        are considered dependencies here.
        """

        dependents = []

        for skill in self.skills.values():
            for prerequisite in skill["prerequisites"]:
                if prerequisite["skill"] == skill_id:
                    dependents.append(skill)
                    break

        return dependents

    def get_required_dependents(self, skill_id):
        """
        Return skills where this skill is a required prerequisite.
        """

        dependents = []

        for skill in self.skills.values():
            for prerequisite in skill["prerequisites"]:
                if (
                    prerequisite["skill"] == skill_id
                    and prerequisite["type"] == "required"
                ):
                    dependents.append(skill)
                    break

        return dependents