from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import InterviewAnswer, InterviewSession, ViolationEvent
from backend.schemas import (
    AnswerEvaluationRequest,
    AnswerEvaluationResponse,
    InterviewRequest,
    QuestionSet,
)
from backend.services.interview_service import evaluate_answer, generate_questions

router = APIRouter(prefix="/interview", tags=["interview"])


class FinalInterviewReportRequest(BaseModel):
    config: dict
    answers: list[dict]
    evaluations: list[dict]
    monitoring_stats: dict
    violation_logs: list[dict]
    report: dict


@router.post("/generate", response_model=QuestionSet)
def generate_interview_questions(payload: InterviewRequest) -> dict:
    return generate_questions(payload.model_dump())


@router.post("/evaluate", response_model=AnswerEvaluationResponse)
def evaluate_interview_answer(payload: AnswerEvaluationRequest) -> dict:
    return evaluate_answer(payload.model_dump())


@router.post("/final-report")
def save_final_interview_report(
    payload: FinalInterviewReportRequest,
    db: Session = Depends(get_db),
) -> dict:
    config = payload.config
    report = payload.report
    session = InterviewSession(
        student_id=int(config.get("student_id", 1)),
        mode="resume" if config.get("interview_type") == "Resume-Based Interview" else "topic",
        role=config.get("role", "AI Engineer"),
        topic=config.get("topic"),
        difficulty=config.get("difficulty", "medium"),
        status="completed",
        score=float(report.get("average_answer_score", 0)),
    )
    try:
        db.add(session)
        db.flush()
        for answer, evaluation in zip(payload.answers, payload.evaluations):
            db.add(
                InterviewAnswer(
                    session_id=session.id,
                    question=answer.get("question", ""),
                    answer=answer.get("answer", ""),
                    score=float(evaluation.get("score", 0)),
                    evaluation=evaluation,
                )
            )
        for idx, violation in enumerate(payload.violation_logs):
            db.add(
                ViolationEvent(
                    session_id=session.id,
                    violation_type=violation.get("type", "unknown"),
                    severity=violation.get("severity", "medium"),
                    details=violation.get("details", ""),
                    timestamp_ms=idx,
                )
            )
        db.commit()
        return {
            "stored": True,
            "session_id": session.id,
            "answers": len(payload.answers),
            "violations": len(payload.violation_logs),
        }
    except SQLAlchemyError as exc:
        db.rollback()
        return {
            "stored": False,
            "reason": str(exc),
            "answers": len(payload.answers),
            "violations": len(payload.violation_logs),
        }
