class LearnerProfile:
    """
    Represents the learner's current state and goals.
    """

    def __init__(
        self,
        known_skills=None,
        target_skills=None,
        career_id=None,
        hours_per_week=10,
    ):
        self.known_skills = set(
            known_skills or []
        )

        self.target_skills = (
            set(target_skills)
            if target_skills is not None
            else None
        )

        self.career_id = career_id
        self.hours_per_week = hours_per_week

    def has_skill(self, skill_id):
        return skill_id in self.known_skills

    def add_skill(self, skill_id):
        self.known_skills.add(skill_id)

    def remove_skill(self, skill_id):
        self.known_skills.discard(skill_id)

    def get_known_skills(self):
        return sorted(self.known_skills)

    def get_target_skills(self):
        if self.target_skills is None:
            return None

        return sorted(self.target_skills)

    def to_dict(self):
        return {
            "career_id": self.career_id,
            "known_skills": self.get_known_skills(),
            "target_skills": self.get_target_skills(),
            "hours_per_week": self.hours_per_week,
        }