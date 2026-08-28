class SkillRanker:
    """
    Ranks currently learnable skills for a learner.

    The ranker is intentionally deterministic and explainable.
    It does not use an ML model yet.
    """

    def __init__(self, career_graph):
        self.graph = career_graph

    def rank(self, learnable_skills):
        """
        Rank a list of learnable skill IDs.

        Returns a list sorted by descending priority score.
        """

        ranked = []

        for skill_id in learnable_skills:
            skill = self.graph.get_skill(skill_id)

            if skill is None:
                continue

            career_importance = skill.get(
                "importance",
                0.5
            )

            unlock_value = self._calculate_unlock_value(
                skill_id
            )

            centrality = self._calculate_centrality(
                skill_id
            )

            score = (
                0.45 * career_importance
                + 0.40 * unlock_value
                + 0.15 * centrality
            )

            ranked.append({
                "skill_id": skill_id,
                "skill_name": skill["name"],
                "career_importance": round(
                    career_importance, 4
                ),
                "unlock_value": round(
                    unlock_value, 4
                ),
                "centrality": round(
                    centrality, 4
                ),
                "priority_score": round(
                    score, 4
                ),
                "reason": self._build_reason(
                    skill,
                    unlock_value,
                    centrality
                )
            })

        ranked.sort(
            key=lambda item: item["priority_score"],
            reverse=True
        )

        for index, item in enumerate(ranked, start=1):
            item["rank"] = index

        return ranked

    def _calculate_unlock_value(self, skill_id):
        """
        Measure how many downstream skills depend on this skill.

        Direct + indirect dependencies are considered.
        """

        visited = set()

        def visit(current_skill_id):
            if current_skill_id in visited:
                return

            visited.add(current_skill_id)

            dependents = self.graph.get_dependents(
                current_skill_id
            )

            for dependent in dependents:
                visit(dependent["id"])

        visit(skill_id)

        # Don't count the skill itself.
        visited.discard(skill_id)

        total_skills = max(
            len(self.graph.get_all_skills()) - 1,
            1
        )

        return min(
            len(visited) / total_skills,
            1.0
        )

    def _calculate_centrality(self, skill_id):
        """
        Estimate how central a skill is in the career graph.

        A skill that appears as a prerequisite for many
        other skills receives a higher centrality score.
        """

        dependents = self.graph.get_dependents(
            skill_id
        )

        total_skills = max(
            len(self.graph.get_all_skills()) - 1,
            1
        )

        return min(
            len(dependents) / total_skills,
            1.0
        )

    def _build_reason(
        self,
        skill,
        unlock_value,
        centrality
    ):
        reasons = []

        importance = skill.get(
            "importance",
            0.5
        )

        if importance >= 0.8:
            reasons.append(
                "high career importance"
            )
        elif importance >= 0.6:
            reasons.append(
                "strong career relevance"
            )

        if unlock_value >= 0.15:
            reasons.append(
                "unlocks many downstream skills"
            )
        elif unlock_value >= 0.05:
            reasons.append(
                "unlocks several downstream skills"
            )

        if centrality >= 0.05:
            reasons.append(
                "important prerequisite in the career graph"
            )

        if not reasons:
            reasons.append(
                "currently available in your learning path"
            )

        return "; ".join(reasons)