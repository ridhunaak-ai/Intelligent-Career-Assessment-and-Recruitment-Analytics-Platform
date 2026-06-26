import os
from typing import Any

import requests


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def get_json(path: str, fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        response = requests.get(f"{BACKEND_URL}{path}", timeout=8)
        response.raise_for_status()
        return response.json()
    except Exception:
        return fallback


def post_json(path: str, payload: dict[str, Any], fallback: dict[str, Any]) -> dict[str, Any]:
    try:
        response = requests.post(f"{BACKEND_URL}{path}", json=payload, timeout=20)
        response.raise_for_status()
        return response.json()
    except Exception:
        return fallback


def post_resume(file_obj: Any, target_role: str, resume_text: str) -> dict[str, Any]:
    fallback = {
        "resume_score": 86,
        "ats_score": 79,
        "role_match": 74,
        "summary": "Demo analysis: the resume is promising and needs stronger impact metrics.",
        "technical_skills": ["Python", "SQL", "Machine Learning", "FastAPI"],
        "soft_skills": ["communication", "ownership", "problem solving"],
        "missing_skills": ["MLOps", "RAG", "System Design"],
        "strengths": ["Good projects", "Relevant skills", "Clear direction"],
        "weaknesses": ["Needs metrics", "Needs deployment proof"],
        "suggestions": [
            "Add measurable impact to each project bullet.",
            "Add architecture and deployment details.",
            "Align skills with the selected role.",
        ],
    }
    try:
        data = {"target_role": target_role, "resume_text": resume_text}
        files = None
        if file_obj:
            files = {"resume": (file_obj.name, file_obj.getvalue(), file_obj.type)}
        response = requests.post(
            f"{BACKEND_URL}/api/resume/analyze",
            data=data,
            files=files,
            timeout=30,
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        return fallback
