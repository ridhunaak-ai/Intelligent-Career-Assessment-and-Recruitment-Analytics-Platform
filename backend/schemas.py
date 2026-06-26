from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8)
    role: str = "student"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class ResumeAnalysisResponse(BaseModel):
    resume_score: float
    ats_score: float
    role_match: float
    summary: str
    technical_skills: list[str]
    soft_skills: list[str]
    missing_skills: list[str]
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


class InterviewRequest(BaseModel):
    mode: str = "topic"
    role: str
    topic: str | None = None
    difficulty: str = "medium"
    number_of_questions: int = Field(default=5, ge=1, le=20)
    resume_context: str | None = None


class QuestionSet(BaseModel):
    questions: list[str]
    next_difficulty: str


class AnswerEvaluationRequest(BaseModel):
    question: str
    answer: str
    role: str
    difficulty: str = "medium"


class AnswerEvaluationResponse(BaseModel):
    score: float
    feedback: str
    missing_concepts: list[str]
    ideal_answer: str
    follow_up: str
    dimensions: dict[str, float]


class CareerChatRequest(BaseModel):
    message: str
    resume_context: str | None = None
    role: str | None = None


class CareerChatResponse(BaseModel):
    answer: str
    recommendations: list[str]


class MonitoringFrameResponse(BaseModel):
    face_visible: bool
    face_count: int = 0
    camera_focus: bool = True
    looking_away: bool
    multiple_persons: bool
    mobile_detected: bool
    book_notes_detected: bool = False
    camera_blocked: bool = False
    monitoring_score: float
    violations: list[str]
    focus_score: float = 0
    brightness_score: float = 0


class ViolationRecordRequest(BaseModel):
    session_id: int | None = None
    violation_type: str
    severity: str = "medium"
    details: str
    timestamp_ms: int = 0
