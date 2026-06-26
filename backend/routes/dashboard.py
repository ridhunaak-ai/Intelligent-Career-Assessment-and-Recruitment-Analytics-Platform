from fastapi import APIRouter

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/student")
def student_dashboard() -> dict:
    return {
        "resume_score": 84,
        "ats_score": 78,
        "role_match": 72,
        "skill_gap": 31,
        "interview_score": 81,
        "communication_score": 76,
        "monitoring_score": 92,
        "violation_score": 8,
        "career_readiness_score": 82,
        "activities": [
            "Resume analyzed for AI Engineer role",
            "Completed medium-level RAG interview",
            "Roadmap updated with MLOps project",
        ],
    }


@router.get("/admin")
def admin_dashboard() -> dict:
    return {
        "students": 248,
        "interviews": 631,
        "violations": 42,
        "resume_reports": 314,
        "average_readiness": 78,
        "top_roles": ["AI Engineer", "Data Scientist", "Backend Developer"],
    }
