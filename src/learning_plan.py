class LearningPlanBuilder:
    def __init__(
        self,
        learning_path_builder,
        resource_recommender,
    ):
        self.path_builder = learning_path_builder
        self.resource_recommender = resource_recommender

    def build(
        self,
        known_skills,
        target_skills=None,
        resources_per_skill=3,
    ):
        path = self.path_builder.build(
            known_skills=known_skills,
            target_skills=target_skills,
        )

        steps = []

        for step in path["steps"]:
            resources = self.resource_recommender.recommend(
                skill_name=step["skill_name"],
                top_k=resources_per_skill,
                candidate_k=30,
            )

            steps.append({
                **step,
                "resources": resources,
            })

        return {
            "career_id": path["career_id"],
            "career_name": path["career_name"],
            "known_skills": path["known_skills"],
            "total_steps": path["total_steps"],
            "steps": steps,
        }