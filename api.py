from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import os
import traceback
from huggingface_hub import snapshot_download
from src.career_graph import CareerGraph
from src.learner_profile import LearnerProfile
from src.skill_ranker import SkillRanker
from src.learning_path import LearningPathBuilder
from src.retrieval.semantic_retriever import (
    SemanticResourceRetriever,
)
from src.resource_recommender import ResourceRecommender
from src.llm_planner import LLMPlanner
from src.learning_plan_service import LearningPlanService


# ============================================================
# APP
# ============================================================

app = FastAPI(
    title="Sequentia API",
    description="AI-powered personalized career learning path API",
    version="1.0.0",
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# CONSTANTS
# ============================================================

CAREER_GRAPH_DIR = "data/career_graphs"
RETRIEVER_PATH = "models/semantic_retriever"
HF_REPO_ID = "008Utkarsh00805/sequentia-semantic-retriever"

SUPPORTED_CAREERS = {
    "android_developer",
    "backend_developer",
    "cybersecurity_analyst",
    "data_scientist",
    "devops_engineer",
    "machine_learning_engineer",
    "ui_ux_designer",
    "web_developer",
}


# ============================================================
# REQUEST MODEL
# ============================================================

class LearningPlanRequest(BaseModel):

    career_id: str = Field(
        ...,
        description="Career identifier"
    )

    known_skills: List[str] = Field(
        default_factory=list,
        description="Skills already known by the learner"
    )

    target_skills: Optional[List[str]] = Field(
        default=None,
        description="Optional skills the learner specifically wants to learn"
    )

    hours_per_week: float = Field(
        default=10,
        gt=0,
        le=168,
        description="Available learning hours per week"
    )


# ============================================================
# GLOBAL COMPONENTS
# ============================================================

retriever = None

def ensure_semantic_retriever():
    """
    Ensure the semantic retriever model exists locally.
    If it does not exist, download it from Hugging Face.
    """

    if os.path.exists(RETRIEVER_PATH):
        print("Semantic retriever already exists locally.")
        return

    print("Semantic retriever not found locally.")
    print("Downloading from Hugging Face...")

    snapshot_download(
        repo_id=HF_REPO_ID,
        repo_type="model",
        local_dir=RETRIEVER_PATH,
    )

    print("Semantic retriever downloaded successfully.")
# ============================================================
# STARTUP
# ============================================================

@app.on_event("startup")
def startup_event():

    global retriever

    print("=" * 60)
    print("STARTING SEQUENTIA API")
    print("=" * 60)

    # --------------------------------------------------------
    # Check Gemini API key
    # --------------------------------------------------------

    if not os.getenv("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not set.")

    # --------------------------------------------------------
    # Load semantic retriever
    # --------------------------------------------------------

    try:

        print("Checking semantic retriever...")

        ensure_semantic_retriever()

        print("Loading semantic retriever...")

        retriever = SemanticResourceRetriever.load(
            RETRIEVER_PATH
        )

        print("Semantic retriever loaded successfully.")

    except Exception as e:

        print("WARNING: Could not load semantic retriever.")
        print(str(e))

    retriever = None
    print("=" * 60)
    print("SEQUENTIA API READY")
    print("=" * 60)


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "name": "Sequentia API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/health")
def health():

    return {
        "status": "healthy",
        "service": "sequentia-api",
    }


# ============================================================
# SUPPORTED CAREERS
# ============================================================

@app.get("/api/careers")
def get_careers():

    return {
        "careers": sorted(SUPPORTED_CAREERS),
        "count": len(SUPPORTED_CAREERS),
    }


# ============================================================
# LEARNING PLAN
# ============================================================

@app.post("/api/learning-plan")
def generate_learning_plan(
    request: LearningPlanRequest,
):

    try:

        # ====================================================
        # Validate career
        # ====================================================

        if request.career_id not in SUPPORTED_CAREERS:

            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Unsupported career",
                    "career_id": request.career_id,
                    "supported_careers": sorted(
                        SUPPORTED_CAREERS
                    ),
                },
            )

        # ====================================================
        # Career graph
        # ====================================================

        graph_path = os.path.join(
            CAREER_GRAPH_DIR,
            f"{request.career_id}.json",
        )

        if not os.path.exists(graph_path):

            raise HTTPException(
                status_code=404,
                detail={
                    "error": "Career graph not found",
                    "career_id": request.career_id,
                },
            )

        graph = CareerGraph(graph_path)

        # ====================================================
        # Learner profile
        # ====================================================

        profile = LearnerProfile(
            career_id=request.career_id,
            known_skills=request.known_skills,
            target_skills=request.target_skills,
            hours_per_week=request.hours_per_week,
        )

        # ====================================================
        # Skill ranker
        # ====================================================

        ranker = SkillRanker(graph)

        # ====================================================
        # Learning path builder
        # ====================================================

        path_builder = LearningPathBuilder(
            graph,
            ranker,
        )

        # ====================================================
        # Retriever
        # ====================================================

        global retriever

        if retriever is None:

            retriever = SemanticResourceRetriever.load(
                RETRIEVER_PATH
            )

        # ====================================================
        # Resource recommender
        # ====================================================

        resource_recommender = ResourceRecommender(
            retriever,
            graph,
        )

        # ====================================================
        # Gemini planner
        # ====================================================

        llm_planner = LLMPlanner(
            model="gemini-3.6-flash"
        )

        # ====================================================
        # Learning plan service
        # ====================================================

        service = LearningPlanService(

            career_graph=graph,

            skill_ranker=ranker,

            learning_path_builder=path_builder,

            resource_recommender=resource_recommender,

            progress_tracker=None,

            llm_planner=llm_planner,
        )

        # ====================================================
        # Generate plan
        # ====================================================

        plan = service.generate_plan(profile)

        return plan

    except HTTPException:

        raise

    except Exception as e:

        print("=" * 60)
        print("ERROR GENERATING LEARNING PLAN")
        print("=" * 60)

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail={
                "error": "Unexpected error",
                "message": str(e),
            },
        )