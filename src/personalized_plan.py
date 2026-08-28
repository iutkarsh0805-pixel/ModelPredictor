class PersonalizedPlan:
    """
    Combines the deterministic Sequentia components into
    one personalized learning plan.

    Inputs:
        - Learner profile
        - Career graph
        - Skill ranker
        - Learning path builder
        - Time planner
        - Resource recommender

    Output:
        A complete plan containing:

            learner information
            career information
            total duration
            weekly schedule
            resources for each skill
    """

    def __init__(
        self,
        career_graph,
        learning_path_builder,
        time_planner,
        resource_recommender,
    ):
        self.graph = career_graph
        self.path_builder = learning_path_builder
        self.time_planner = time_planner
        self.resource_recommender = resource_recommender

    def build(
        self,
        learner_profile,
        top_resources_per_skill=3,
    ):
        if learner_profile is None:
            raise ValueError(
                "learner_profile must not be None."
            )

        hours_per_week = learner_profile.hours_per_week

        if hours_per_week <= 0:
            raise ValueError(
                "Learner must have positive weekly hours."
            )

        known_skills = learner_profile.known_skills

        target_skills = learner_profile.target_skills

        # --------------------------------------------------
        # 1. Build dependency-aware learning path
        # --------------------------------------------------

        learning_path = self.path_builder.build(
            known_skills=known_skills,
            target_skills=target_skills,
        )

        # --------------------------------------------------
        # 2. Convert path into time-aware schedule
        # --------------------------------------------------

        time_schedule = self.time_planner.build_schedule(
            learning_path=learning_path,
            hours_per_week=hours_per_week,
        )

        # --------------------------------------------------
        # 3. Attach resources to every skill
        # --------------------------------------------------

        resources_by_skill = {}

        for step in learning_path["steps"]:

            skill_name = step["skill_name"]

            resources = self.resource_recommender.recommend(
                skill_name=skill_name,
                top_k=top_resources_per_skill,
                candidate_k=30,
            )

            resources_by_skill[
                step["skill_id"]
            ] = resources

        # --------------------------------------------------
        # 4. Attach resources to weekly schedule
        # --------------------------------------------------

        weekly_plan = []

        for week in time_schedule["weeks"]:

            week_skills = []

            for item in week["skills"]:

                skill_id = item["skill_id"]

                week_skills.append({
                    "skill_id": skill_id,
                    "skill_name": item["skill_name"],
                    "hours": item["hours"],
                    "step": item["step"],
                    "resources": resources_by_skill.get(
                        skill_id,
                        [],
                    ),
                })

            weekly_plan.append({
                "week": week["week"],
                "hours": week["hours"],
                "skills": week_skills,
            })

        # --------------------------------------------------
        # 5. Final personalized plan
        # --------------------------------------------------

        return {
            "career": {
                "id": self.graph.career_id,
                "name": self.graph.career_name,
            },

            "learner": {
                "career_id": learner_profile.career_id,
                "known_skills": sorted(
                    learner_profile.known_skills
                ),
                "target_skills": (
                    sorted(learner_profile.target_skills)
                    if learner_profile.target_skills
                    is not None
                    else None
                ),
                "hours_per_week": hours_per_week,
            },

            "summary": {
                "total_skills": learning_path[
                    "total_steps"
                ],
                "total_hours": time_schedule[
                    "total_hours"
                ],
                "estimated_weeks": time_schedule[
                    "estimated_weeks"
                ],
            },

            "learning_path": learning_path,

            "weekly_plan": weekly_plan,

            "resources_by_skill": resources_by_skill,
        }