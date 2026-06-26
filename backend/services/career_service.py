from backend.services.llm_service import LLMService


def career_chat(message: str, resume_context: str | None = None, role: str | None = None) -> dict:
    llm = LLMService()
    fallback = {
        "answer": (
            "Focus on one target role, map your current projects to its skills, and prepare a proof-driven "
            "story for each resume claim. For interviews, practice explaining decisions, trade-offs, and outcomes."
        ),
        "recommendations": [
            "Create a 4-week roadmap with one deployable project.",
            "Revise resume bullets with metrics and role keywords.",
            "Practice 10 behavioral and 20 technical questions weekly.",
        ],
    }
    prompt = f"""
    You are an AI career mentor for placement preparation.
    Target role: {role or "not specified"}
    Resume context: {resume_context or "not provided"}
    Student message: {message}
    Return concise guidance and recommendations as JSON.
    """
    return llm.generate_json(prompt, fallback)


def build_learning_roadmap(role: str, gaps: list[str]) -> dict:
    weeks = []
    for idx, skill in enumerate(gaps[:6], start=1):
        weeks.append(
            {
                "week": idx,
                "focus": skill,
                "outcome": f"Build and explain a mini-project using {skill}.",
                "resources": ["Official docs", "One guided course", "Two interview question sets"],
            }
        )
    return {
        "role": role,
        "gaps": gaps,
        "weeks": weeks,
        "projects": [
            "AI resume analyzer with RAG feedback",
            "Interview question generator with answer scoring",
            "Placement dashboard with analytics",
        ],
        "certifications": ["Google Cloud AI", "Microsoft Azure AI Fundamentals", "AWS Cloud Practitioner"],
    }
