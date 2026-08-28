class LearningPathBuilder:
    """
    Builds an ordered, dependency-aware learning path.

    Responsibilities:

        Career Graph
            ↓
        Dependency constraints
            ↓
        Currently learnable skills
            ↓
        Skill ranking
            ↓
        Curriculum-aware selection
            ↓
        Ordered learning path

    The builder guarantees that all required prerequisites
    are completed before a skill is placed in the path.
    """

    def __init__(self, career_graph, skill_ranker):
        self.graph = career_graph
        self.ranker = skill_ranker

    def build(
        self,
        known_skills,
        target_skills=None,
    ):
        """
        Build an ordered learning path.

        known_skills:
            Skills already mastered by the learner.

        target_skills:
            Optional subset of skills to target.

            If omitted, all career skills are targeted.
        """

        if known_skills is None:
            raise ValueError(
                "known_skills must not be None."
            )

        completed = set(known_skills)

        self._validate_skill_ids(completed)

        target = self._resolve_target_skills(
            target_skills
        )

        remaining = target - completed

        steps = []
        step_number = 1

        while remaining:

            learnable = self._get_learnable_skills(
                remaining,
                completed,
            )

            if not learnable:
                blocked = self._get_blocked_skills(
                    remaining,
                    completed,
                )

                raise RuntimeError(
                    "Unable to build complete learning path. "
                    "No remaining skill is currently learnable. "
                    f"Blocked skills: {blocked}"
                )

            ranked = self.ranker.rank(
                learnable
            )

            if not ranked:
                raise RuntimeError(
                    "Skill ranker returned no ranked skills."
                )

            selected = self._select_next_skill(
                ranked,
                remaining,
                completed,
            )

            skill_id = selected["skill_id"]

            skill = self.graph.get_skill(
                skill_id
            )

            prerequisites = (
                self.graph.get_required_prerequisites(
                    skill_id
                )
            )

            steps.append({
                "step": step_number,
                "skill_id": skill_id,
                "skill_name": skill["name"],
                "priority_score": selected[
                    "priority_score"
                ],
                "career_importance": selected[
                    "career_importance"
                ],
                "unlock_value": selected[
                    "unlock_value"
                ],
                "centrality": selected[
                    "centrality"
                ],
                "reason": selected[
                    "reason"
                ],
                "required_prerequisites": prerequisites,
            })

            completed.add(skill_id)
            remaining.remove(skill_id)

            step_number += 1

        return {
            "career_id": self.graph.career_id,
            "career_name": self.graph.career_name,
            "known_skills": sorted(
                set(known_skills)
            ),
            "total_steps": len(steps),
            "steps": steps,
        }

    def get_currently_learnable(
        self,
        known_skills,
        target_skills=None,
    ):
        """
        Return skills that can currently be learned.
        """

        completed = set(known_skills)

        self._validate_skill_ids(
            completed
        )

        target = self._resolve_target_skills(
            target_skills
        )

        remaining = target - completed

        return self._get_learnable_skills(
            remaining,
            completed,
        )

    def _resolve_target_skills(
        self,
        target_skills,
    ):
        """
        Resolve the target skill set.
        """

        if target_skills is None:
            target = {
                skill["id"]
                for skill in self.graph.get_all_skills()
            }
        else:
            target = set(target_skills)

            self._validate_skill_ids(
                target
            )

        return target

    def _get_learnable_skills(
        self,
        remaining,
        completed,
    ):
        """
        A skill is learnable only when every required
        prerequisite has already been completed.
        """

        learnable = []

        for skill_id in remaining:

            required = (
                self.graph.get_required_prerequisites(
                    skill_id
                )
            )

            if all(
                prerequisite in completed
                for prerequisite in required
            ):
                learnable.append(skill_id)

        return learnable

    def _select_next_skill(
        self,
        ranked,
        remaining,
        completed,
    ):
        """
        Select the next skill using both:

        1. SkillRanker priority
        2. Curriculum/dependency structure

        We slightly prefer skills that unlock
        meaningful downstream paths.

        The ranker's priority remains the dominant
        signal.
        """

        best = None
        best_score = None

        for item in ranked:

            skill_id = item["skill_id"]

            priority = float(
                item["priority_score"]
            )

            unlock_value = float(
                item["unlock_value"]
            )

            centrality = float(
                item["centrality"]
            )

            required = (
                self.graph.get_required_prerequisites(
                    skill_id
                )
            )

            prerequisite_depth = (
                self._calculate_prerequisite_depth(
                    skill_id,
                    completed,
                )
            )

            # Main signal:
            #     skill ranker priority
            #
            # Supporting signals:
            #     unlock value
            #     graph centrality
            #     prerequisite depth
            #
            # A deeper skill is slightly favored when
            # its prerequisites are already satisfied,
            # because it represents progression into
            # the next stage of the career graph.

            score = (
                0.60 * priority
                + 0.20 * unlock_value
                + 0.10 * centrality
                + 0.10 * self._depth_score(
                    prerequisite_depth
                )
            )

            if best_score is None or score > best_score:
                best_score = score
                best = item

        if best is None:
            raise RuntimeError(
                "Unable to select next learning skill."
            )

        return best

    def _calculate_prerequisite_depth(
        self,
        skill_id,
        completed,
    ):
        """
        Calculate how deep the skill is in the
        prerequisite graph.

        Only prerequisites that are already completed
        contribute to the depth.

        This is used as a small curriculum signal,
        not as the primary ranking mechanism.
        """

        visited = set()

        def depth(current_skill_id):

            if current_skill_id in visited:
                return 0

            visited.add(
                current_skill_id
            )

            prerequisites = (
                self.graph.get_required_prerequisites(
                    current_skill_id
                )
            )

            if not prerequisites:
                return 0

            completed_prerequisites = [
                prerequisite
                for prerequisite in prerequisites
                if prerequisite in completed
            ]

            if not completed_prerequisites:
                return 0

            return 1 + max(
                depth(prerequisite)
                for prerequisite
                in completed_prerequisites
            )

        return depth(skill_id)

    def _depth_score(
        self,
        depth,
    ):
        """
        Normalize prerequisite depth.

        Keep this deliberately small so that depth
        never overrides the SkillRanker.
        """

        return min(
            depth / 10.0,
            1.0,
        )

    def _get_blocked_skills(
        self,
        remaining,
        completed,
    ):
        """
        Return remaining skills and their missing
        required prerequisites.
        """

        blocked = {}

        for skill_id in remaining:

            required = (
                self.graph.get_required_prerequisites(
                    skill_id
                )
            )

            missing = [
                prerequisite
                for prerequisite in required
                if prerequisite not in completed
            ]

            blocked[skill_id] = missing

        return blocked

    def _validate_skill_ids(
        self,
        skill_ids,
    ):
        """
        Ensure all skill IDs exist in the career graph.
        """

        for skill_id in skill_ids:

            if self.graph.get_skill(
                skill_id
            ) is None:

                raise ValueError(
                    f"Unknown skill: {skill_id}"
                )