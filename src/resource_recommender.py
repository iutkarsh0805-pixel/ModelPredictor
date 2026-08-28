class ResourceRecommender:
    """
    Recommends learning resources for a specific skill.

    Uses:
        1. Semantic retrieval
        2. Career graph relationships
        3. Lexical title matching

    Relationship types:

        DIRECT
            Resource directly teaches the requested skill.

        SUPPORTING
            Resource teaches a prerequisite of the requested skill.

        RELATED
            Resource is semantically related but is not
            directly connected through the career graph.
    """

    def __init__(
        self,
        retriever,
        career_graph,
    ):
        self.retriever = retriever
        self.graph = career_graph

    def recommend(
        self,
        skill_name,
        top_k=5,
        candidate_k=30,
    ):
        if not isinstance(skill_name, str):
            raise ValueError(
                "skill_name must be a string."
            )

        skill_name = skill_name.strip()

        if not skill_name:
            raise ValueError(
                "skill_name must not be empty."
            )

        if top_k <= 0:
            raise ValueError(
                "top_k must be greater than 0."
            )

        candidate_k = max(
            candidate_k,
            top_k,
        )

        target_skill_id = self._find_skill_id(
            skill_name
        )

        candidates = self.retriever.retrieve(
            skill_name,
            top_k=candidate_k,
        )

        supporting_skills = set()

        if target_skill_id is not None:
            supporting_skills.update(
                self.graph.get_required_prerequisites(
                    target_skill_id
                )
            )

            supporting_skills.update(
                self.graph.get_recommended_prerequisites(
                    target_skill_id
                )
            )

        ranked = []

        for candidate in candidates:
            course_name = str(
                candidate["course"]
            )

            semantic_score = float(
                candidate["score"]
            )

            title_score = self._title_match_score(
                skill_name,
                course_name,
            )

            supporting_skill = (
                self._find_matching_supporting_skill(
                    course_name,
                    supporting_skills,
                )
            )

            relationship = (
                self._classify_relationship(
                    skill_name=skill_name,
                    course_name=course_name,
                    semantic_score=semantic_score,
                    title_score=title_score,
                    supporting_skill=supporting_skill,
                )
            )

            if relationship is None:
                continue

            relevance_score = (
                self._calculate_relevance(
                    relationship,
                    semantic_score,
                    title_score,
                )
            )

            ranked.append({
                "course": course_name,
                "review": candidate["review"],
                "relationship": relationship,
                "supporting_skill": (
                    supporting_skill
                ),
                "semantic_score": round(
                    semantic_score,
                    4,
                ),
                "title_match_score": round(
                    title_score,
                    4,
                ),
                "relevance_score": round(
                    relevance_score,
                    4,
                ),
                "reason": self._build_reason(
                    skill_name,
                    course_name,
                    relationship,
                    supporting_skill,
                ),
            })

        ranked.sort(
            key=lambda item: (
                self._relationship_priority(
                    item["relationship"]
                ),
                item["relevance_score"],
            ),
            reverse=True,
        )

        unique = []
        seen = set()

        for item in ranked:
            normalized = (
                item["course"]
                .lower()
                .strip()
            )

            if normalized in seen:
                continue

            seen.add(normalized)

            unique.append(item)

            if len(unique) >= top_k:
                break

        for index, item in enumerate(
            unique,
            start=1,
        ):
            item["rank"] = index

        return unique

    def _find_skill_id(self, skill_name):
        """
        Find the career-graph skill ID matching a
        human-readable skill name.
        """

        normalized = self._normalize(
            skill_name
        )

        for skill in self.graph.get_all_skills():
            skill_id = skill["id"]
            skill_display_name = skill["name"]

            if self._normalize(
                skill_display_name
            ) == normalized:
                return skill_id

            if self._normalize(
                skill_id
            ) == normalized:
                return skill_id

        return None

    def _find_matching_supporting_skill(
        self,
        course_name,
        supporting_skill_ids,
    ):
        """
        Check whether the course title strongly matches
        one of the target skill's prerequisites.
        """

        course_tokens = self._tokenize(
            course_name
        )

        best_skill = None
        best_score = 0.0

        for skill_id in supporting_skill_ids:
            skill = self.graph.get_skill(
                skill_id
            )

            if skill is None:
                continue

            skill_name = skill["name"]

            skill_tokens = self._tokenize(
                skill_name
            )

            if not skill_tokens:
                continue

            overlap = (
                skill_tokens.intersection(
                    course_tokens
                )
            )

            score = (
                len(overlap)
                / len(skill_tokens)
            )

            if score > best_score:
                best_score = score
                best_skill = skill_name

        if best_score >= 0.5:
            return best_skill

        return None

    def _classify_relationship(
        self,
        skill_name,
        course_name,
        semantic_score,
        title_score,
        supporting_skill,
    ):
        """
        Determine the course's relationship to the target skill.
        """

        # Exact / strong title match with target skill.
        if title_score >= 0.75:
            return "DIRECT"

        if (
            title_score >= 0.5
            and semantic_score >= 0.30
        ):
            return "DIRECT"

        # Course strongly matches a prerequisite
        # from the career graph.
        if supporting_skill is not None:
            return "SUPPORTING"

        # Strong semantic relationship.
        if semantic_score >= 0.40:
            return "RELATED"

        if semantic_score >= 0.30:
            return "RELATED"

        return None

    def _calculate_relevance(
        self,
        relationship,
        semantic_score,
        title_score,
    ):
        base_score = (
            0.65 * semantic_score
            + 0.35 * title_score
        )

        relationship_bonus = {
            "DIRECT": 0.15,
            "SUPPORTING": 0.05,
            "RELATED": 0.0,
        }

        return min(
            base_score
            + relationship_bonus.get(
                relationship,
                0.0,
            ),
            1.0,
        )

    def _relationship_priority(
        self,
        relationship,
    ):
        return {
            "DIRECT": 3,
            "SUPPORTING": 2,
            "RELATED": 1,
        }.get(
            relationship,
            0,
        )

    def _title_match_score(
        self,
        skill_name,
        course_name,
    ):
        skill_tokens = self._tokenize(
            skill_name
        )

        course_tokens = self._tokenize(
            course_name
        )

        if not skill_tokens:
            return 0.0

        overlap = (
            skill_tokens.intersection(
                course_tokens
            )
        )

        return (
            len(overlap)
            / len(skill_tokens)
        )

    def _tokenize(self, text):
        return {
            token
            for token in (
                text
                .lower()
                .replace("-", " ")
                .replace("/", " ")
                .split()
            )
            if len(token) > 2
        }

    def _normalize(self, text):
        return (
            str(text)
            .lower()
            .replace("-", " ")
            .replace("_", " ")
            .strip()
        )

    def _build_reason(
        self,
        skill_name,
        course_name,
        relationship,
        supporting_skill,
    ):
        if relationship == "DIRECT":
            return (
                f"The course directly teaches "
                f"{skill_name}."
            )

        if relationship == "SUPPORTING":
            return (
                f"This resource supports "
                f"{skill_name} by teaching "
                f"{supporting_skill}."
            )

        return (
            f"This resource is semantically "
            f"related to {skill_name}."
        )