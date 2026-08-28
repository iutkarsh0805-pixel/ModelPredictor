from src.career_graph import CareerGraph


class SkillGapEngine:
    """
    Determines what a learner knows, what is missing,
    what is blocked by required prerequisites, and
    what can currently be learned.
    """

    def __init__(self, career_graph: CareerGraph):
        self.graph = career_graph

    def analyze(self, current_skills):
        """
        Analyze a learner against the career graph.

        current_skills:
            Iterable of skill IDs the learner already knows.
        """

        known = {
            skill.strip().lower()
            for skill in current_skills
            if isinstance(skill, str) and skill.strip()
        }

        # Ignore unknown skills instead of crashing.
        known = {
            skill_id
            for skill_id in known
            if skill_id in self.graph.skills
        }

        missing = []
        blocked = []
        next_skills = []
        recommended = []

        for skill in self.graph.get_all_skills():
            skill_id = skill["id"]

            if skill_id in known:
                continue

            required_prerequisites = []
            recommended_prerequisites = []

            for prerequisite in skill["prerequisites"]:
                prerequisite_skill = prerequisite["skill"]
                prerequisite_type = prerequisite["type"]

                if prerequisite_skill in known:
                    continue

                if prerequisite_type == "required":
                    required_prerequisites.append(
                        prerequisite_skill
                    )

                elif prerequisite_type == "recommended":
                    recommended_prerequisites.append(
                        prerequisite_skill
                    )

            skill_result = {
                "id": skill_id,
                "name": skill["name"],
                "category": skill["category"],
                "importance": skill["importance"],
                "prerequisites": skill["prerequisites"],
                "required_missing": required_prerequisites,
                "recommended_missing": recommended_prerequisites
            }

            missing.append(skill_result)

            # A skill is blocked ONLY by missing
            # required prerequisites.
            if required_prerequisites:
                blocked.append(skill_result)
                continue

            # No required prerequisites are missing.
            next_skills.append(skill_result)

            # Recommended prerequisites are useful
            # information but don't block learning.
            if recommended_prerequisites:
                recommended.append(skill_result)

        # Highest career importance first.
        next_skills.sort(
            key=lambda skill: skill["importance"],
            reverse=True
        )

        blocked.sort(
            key=lambda skill: skill["importance"],
            reverse=True
        )

        missing.sort(
            key=lambda skill: skill["importance"],
            reverse=True
        )

        recommended.sort(
            key=lambda skill: skill["importance"],
            reverse=True
        )

        return {
            "career": self.graph.career_name,

            "known_skills": [
                self.graph.get_skill(skill_id)
                for skill_id in sorted(known)
            ],

            "missing_skills": missing,

            "blocked_skills": blocked,

            "next_skills": next_skills,

            "recommended_skills": recommended,

            "skill_count": {
                "total": len(self.graph.skills),
                "known": len(known),
                "missing": len(missing),
                "blocked": len(blocked),
                "next": len(next_skills)
            }
        }