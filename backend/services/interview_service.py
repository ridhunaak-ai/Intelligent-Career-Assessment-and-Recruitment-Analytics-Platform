from backend.services.llm_service import LLMService


def generate_questions(payload: dict) -> dict:
    llm = LLMService()
    role = payload["role"]
    topic = payload.get("topic") or payload.get("resume_context", "the candidate resume")
    difficulty = payload.get("difficulty", "medium")
    count = payload.get("number_of_questions", 5)

    fallback_questions = [
        f"Explain a {difficulty} level concept in {topic} that is important for a {role}.",
        f"Describe a project where you used {topic} and how you measured success.",
        f"What trade-offs would you consider when applying {topic} in production?",
        f"How would you debug a failing {topic} workflow during an interview task?",
        f"Tell me about a time you learned a missing skill quickly for a {role} responsibility.",
    ][:count]

    fallback = {
        "questions": fallback_questions,
        "next_difficulty": "hard" if difficulty == "medium" else difficulty,
    }
    prompt = f"""
    Generate {count} placement interview questions.
    Mode: {payload.get("mode")}
    Role: {role}
    Topic/context: {topic}
    Difficulty: {difficulty}
    Include practical, adaptive, follow-up friendly questions.
    """
    return llm.generate_json(prompt, fallback)


def evaluate_answer(payload: dict) -> dict:
    llm = LLMService()
    answer = payload["answer"]
    score = min(96, max(35, 45 + len(answer.split()) * 1.3))
    fallback = {
        "score": round(score, 1),
        "feedback": "Good structure. Add deeper technical detail, a concrete example, and measurable impact.",
        "missing_concepts": ["trade-offs", "edge cases", "metrics"],
        "ideal_answer": (
            "A strong answer defines the concept, explains why it matters, gives an implementation example, "
            "mentions trade-offs, and closes with how success would be measured."
        ),
        "follow_up": "What would you change if the system had to support 10x more users?",
        "dimensions": {
            "semantic_correctness": round(score * 0.95, 1),
            "technical_understanding": round(score * 0.9, 1),
            "communication": round(min(95, score + 4), 1),
            "practical_knowledge": round(score * 0.88, 1),
        },
    }
    prompt = f"""
    Evaluate this interview answer for {payload["role"]}.
    Question: {payload["question"]}
    Answer: {answer}
    Return score, feedback, missing concepts, ideal answer, follow-up, and dimension scores.
    """
    return llm.generate_json(prompt, fallback)
