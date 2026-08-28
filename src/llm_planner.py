import json
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

class LLMPlanner:
    """
    LLM layer for explaining and personalizing
    an already-generated deterministic learning plan.

    The LLM does NOT decide:
        - prerequisites
        - skill ranking
        - learning path order
        - resource relevance

    Those decisions remain deterministic.
    """

    def __init__(self, model="gemini-3.6-flash"):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is not set."
            )

        self.client = genai.Client(
            api_key=api_key
        )

        self.model = model

    def explain_plan(
        self,
        learner_profile,
        learning_path,
        resources=None,
    ):
        payload = {
            "learner_profile": learner_profile,
            "learning_path": learning_path,
            "resources": resources or {},
        }

        prompt = f"""
You are a learning-path advisor.

You are given a learning plan that was already
calculated by a deterministic career graph system.

IMPORTANT:
Do NOT change the order of skills.
Do NOT invent prerequisites.
Do NOT remove skills.
Do NOT add skills.
Do NOT change estimated hours.

Your job is only to explain and personalize the
existing plan for the learner.

Return valid JSON with exactly these fields:

{{
    "summary": "...",
    "why_this_order": "...",
    "weekly_strategy": "...",
    "first_skill": "...",
    "motivation": "...",
    "important_notes": ["...", "..."]
}}

Learner profile:
{json.dumps(learner_profile, indent=2)}

Learning path:
{json.dumps(learning_path, indent=2)}

Resources:
{json.dumps(resources, indent=2)}
"""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        text = response.text.strip()

        # Handle accidental markdown fences.
        if text.startswith("```"):
            text = text.replace(
                "```json",
                "",
                1,
            ).replace(
                "```",
                "",
                1,
            ).strip()

        return json.loads(text)