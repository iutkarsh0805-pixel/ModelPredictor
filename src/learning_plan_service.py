class LearningPlanService:
    """
    Orchestrates the complete Sequentia learning system.

    Architecture:

        Learner Profile
              ↓
        Deterministic Learning Path
              ↓
        Attach Skill Metadata
              ↓
        Progress Tracker
              ↓
        Resource Recommendations
              ↓
        Weekly Plan
              ↓
        Gemini Personalization

    Important:
        The deterministic system is the source of truth.
        Gemini only explains and personalizes the plan.
    """

    def __init__(
        self,
        career_graph,
        skill_ranker,
        learning_path_builder,
        resource_recommender,
        progress_tracker=None,
        llm_planner=None,
        skill_metadata=None,
    ):
        self.graph = career_graph
        self.ranker = skill_ranker
        self.path_builder = learning_path_builder
        self.resource_recommender = resource_recommender
        self.progress_tracker = progress_tracker
        self.llm_planner = llm_planner
        self.skill_metadata = skill_metadata or {}

    # =========================================================
    # MAIN
    # =========================================================

    def generate_plan(self, learner_profile):
        """
        Generate the complete personalized learning plan.
        """

        if learner_profile is None:
            raise ValueError(
                "learner_profile must not be None."
            )

        # -----------------------------------------------------
        # 1. Validate career
        # -----------------------------------------------------

        if (
            learner_profile.career_id
            and learner_profile.career_id
            != self.graph.career_id
        ):
            raise ValueError(
                "Learner career does not match "
                "the loaded career graph."
            )

        # -----------------------------------------------------
        # 2. Build deterministic learning path
        # -----------------------------------------------------

        learning_path = self.path_builder.build(
            known_skills=learner_profile.get_known_skills(),
            target_skills=learner_profile.get_target_skills(),
        )

        # -----------------------------------------------------
        # 3. Attach estimated hours
        # -----------------------------------------------------

        learning_path = self._attach_skill_metadata(
            learning_path
        )

        # -----------------------------------------------------
        # 4. Initialize ProgressTracker
        #
        # IMPORTANT:
        # Create it AFTER estimated_hours have been attached.
        # -----------------------------------------------------

        from src.progress_tracker import (
            ProgressTracker,
        )

        self.progress_tracker = ProgressTracker(
            learning_path=learning_path,
            learner_profile=learner_profile,
            skill_metadata=self.skill_metadata,
        )

        # -----------------------------------------------------
        # 5. Attach resource recommendations
        # -----------------------------------------------------

        self._attach_resources(
            learning_path
        )

        # -----------------------------------------------------
        # 6. Get progress
        # -----------------------------------------------------

        progress = self._get_progress()

        # -----------------------------------------------------
        # 7. Build weekly plan
        # -----------------------------------------------------

        weekly_plan = self._build_weekly_plan(
            learning_path,
            learner_profile.hours_per_week,
        )

        # -----------------------------------------------------
        # 8. Build base result
        # -----------------------------------------------------

        result = {
            "career": {
                "id": self.graph.career_id,
                "name": self.graph.career_name,
                "version": self.graph.version,
            },

            "learner": learner_profile.to_dict(),

            "learning_path": learning_path,

            "progress": progress,

            "weekly_plan": weekly_plan,

            "ai_guidance": None,
        }

        # -----------------------------------------------------
        # 9. Gemini personalization
        # -----------------------------------------------------

        if self.llm_planner is not None:

            resources_for_llm = {
                step["skill_name"]: [
                    {
                        "course": resource["course"],
                        "relationship": resource.get(
                            "relationship"
                        ),
                        "relevance_score": resource.get(
                            "relevance_score"
                        ),
                    }
                    for resource in step.get(
                        "resources",
                        []
                    )
                ]
                for step in learning_path["steps"]
            }

            result["ai_guidance"] = (
                self.llm_planner.explain_plan(
                    learner_profile=(
                        learner_profile.to_dict()
                    ),
                    learning_path=learning_path,
                    resources=resources_for_llm,
                )
            )

        return result

    # =========================================================
    # SKILL METADATA
    # =========================================================

    def _attach_skill_metadata(
        self,
        learning_path,
    ):
        """
        Attach estimated hours to every learning step.

        Source of truth:

            data/skill_metadata.json
        """

        total_hours = 0.0
        enriched_steps = []

        for step in learning_path["steps"]:

            skill_id = step["skill_id"]

            metadata = self.skill_metadata.get(
                skill_id,
                {},
            )

            estimated_hours = metadata.get(
                "estimated_hours"
            )

            # ---------------------------------------------
            # Fallback: step may already contain hours
            # ---------------------------------------------

            if estimated_hours is None:

                estimated_hours = step.get(
                    "estimated_hours",
                    0,
                )

            estimated_hours = float(
                estimated_hours
            )

            enriched_step = dict(step)

            enriched_step["estimated_hours"] = (
                estimated_hours
            )

            total_hours += estimated_hours

            enriched_steps.append(
                enriched_step
            )

        learning_path["steps"] = enriched_steps

        learning_path["total_hours"] = round(
            total_hours,
            2,
        )

        return learning_path

    # =========================================================
    # RESOURCES
    # =========================================================

    def _attach_resources(
        self,
        learning_path,
    ):
        """
        Attach resource recommendations to
        every learning step.
        """

        for step in learning_path["steps"]:

            if self.resource_recommender is None:
                step["resources"] = []
                continue

            try:
                recommendations = (
                    self.resource_recommender.recommend(
                        skill_name=step["skill_name"],
                        top_k=5,
                        candidate_k=30,
                    )
                )
            except Exception:
                recommendations = []

            step["resources"] = recommendations

    # =========================================================
    # PROGRESS
    # =========================================================

    def _get_progress(self):
        """
        Get current progress from ProgressTracker.
        """

        if self.progress_tracker is None:
            return None

        if hasattr(
            self.progress_tracker,
            "summary",
        ):
            return self.progress_tracker.summary()

        if hasattr(
            self.progress_tracker,
            "get_summary",
        ):
            return self.progress_tracker.get_summary()

        if hasattr(
            self.progress_tracker,
            "get_progress",
        ):
            return self.progress_tracker.get_progress()

        raise AttributeError(
            "Progress tracker must provide "
            "summary(), get_summary(), "
            "or get_progress()."
        )

    # =========================================================
    # WEEKLY PLAN
    # =========================================================

    def _build_weekly_plan(
        self,
        learning_path,
        hours_per_week,
    ):
        """
        Convert estimated skill hours into
        weekly learning blocks.

        Example:

            12 hours/week

            Probability = 12h

            Week 1
                Probability: 12h

            Statistics = 14h

            Week 2
                Statistics: 12h

            Week 3
                Statistics: 2h
                Data Analysis: 10h
        """

        if hours_per_week <= 0:
            raise ValueError(
                "hours_per_week must be greater than 0."
            )

        weeks = []

        current_week = 1

        remaining_week_hours = float(
            hours_per_week
        )

        current_week_skills = []

        for step in learning_path["steps"]:

            estimated_hours = float(
                step.get(
                    "estimated_hours",
                    0,
                )
            )

            # No estimated hours = skip
            if estimated_hours <= 0:
                continue

            remaining_skill_hours = (
                estimated_hours
            )

            while remaining_skill_hours > 0:

                allocation = min(
                    remaining_week_hours,
                    remaining_skill_hours,
                )

                current_week_skills.append({
                    "step": step["step"],
                    "skill_id": step["skill_id"],
                    "skill_name": step["skill_name"],
                    "hours": round(
                        allocation,
                        2,
                    ),
                })

                remaining_week_hours -= (
                    allocation
                )

                remaining_skill_hours -= (
                    allocation
                )

                # -----------------------------------------
                # Week is full
                # -----------------------------------------

                if remaining_week_hours <= 0:

                    weeks.append({
                        "week": current_week,
                        "total_hours": round(
                            sum(
                                item["hours"]
                                for item
                                in current_week_skills
                            ),
                            2,
                        ),
                        "skills": (
                            current_week_skills
                        ),
                    })

                    current_week += 1

                    remaining_week_hours = (
                        float(hours_per_week)
                    )

                    current_week_skills = []

        # -----------------------------------------------------
        # Add final partially-filled week
        # -----------------------------------------------------

        if current_week_skills:

            weeks.append({
                "week": current_week,
                "total_hours": round(
                    sum(
                        item["hours"]
                        for item
                        in current_week_skills
                    ),
                    2,
                ),
                "skills": current_week_skills,
            })

        return {
            "hours_per_week": hours_per_week,
            "total_weeks": len(weeks),
            "weeks": weeks,
        }