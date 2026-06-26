from backend.services.llm_service import LLMService


ROLE_SKILLS = {
    "data scientist": ["Python", "SQL", "statistics", "machine learning", "MLOps", "Power BI"],
    "frontend developer": ["React", "TypeScript", "accessibility", "testing", "performance"],
    "backend developer": ["Python", "FastAPI", "SQL", "system design", "Docker", "cloud"],
    "ai engineer": ["Python", "PyTorch", "RAG", "LangChain", "vector databases", "LLM evaluation"],
}


def analyze_resume_text(text: str, target_role: str) -> dict:
    llm = LLMService()
    normalized_role = target_role.lower()
    expected = ROLE_SKILLS.get(normalized_role, ROLE_SKILLS["ai engineer"])
    found = [skill for skill in expected if skill.lower() in text.lower()]
    missing = [skill for skill in expected if skill not in found]
    role_match = round((len(found) / max(len(expected), 1)) * 100, 1)

    fallback = {
        "resume_score": min(92, 58 + len(found) * 6),
        "ats_score": min(95, 62 + len(found) * 5),
        "role_match": role_match,
        "summary": (
            "The resume shows a solid foundation with relevant academic and project work. "
            "It will become stronger with quantified achievements, clearer impact statements, "
            "and role-specific keywords."
        ),
        "technical_skills": found or ["Python", "SQL", "Machine Learning"],
        "soft_skills": ["communication", "problem solving", "ownership"],
        "missing_skills": missing[:6],
        "strengths": ["Project-led learning", "Clear technical direction", "Good baseline skills"],
        "weaknesses": ["Limited metrics", "Missing deployment details", "Needs sharper role alignment"],
        "suggestions": [
            "Rewrite bullet points using action, technical method, and measurable impact.",
            "Add one deployed project with architecture, dataset, model, and evaluation metrics.",
            "Mirror the target role keywords naturally in summary, skills, and project sections.",
        ],
    }
    prompt = f"""
    Analyze this resume for the role {target_role}. Score resume quality, ATS fit,
    role match, skills, gaps, strengths, weaknesses, and improvement suggestions.

    Resume:
    {text[:8000]}
    """
    return llm.generate_json(prompt, fallback)


def analyze_resume_file(file_name: str, text: str, target_role: str) -> dict:
    result = analyze_resume_text(text, target_role)
    result["file_name"] = file_name
    return result
