from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, Form, UploadFile

from backend.core.config import get_settings
from backend.schemas import ResumeAnalysisResponse
from backend.services.resume_service import analyze_resume_file, analyze_resume_text
from backend.utils.file_parsers import extract_text

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume(
    target_role: str = Form("AI Engineer"),
    resume: UploadFile | None = File(None),
    resume_text: str | None = Form(None),
) -> dict:
    text = resume_text or ""
    file_name = "manual-input.txt"
    if resume:
        settings = get_settings()
        file_name = resume.filename or "resume-upload"
        safe_name = f"{uuid4().hex}_{Path(file_name).name}"
        saved_path = settings.upload_path / safe_name
        saved_path.write_bytes(await resume.read())
        text = extract_text(saved_path)
    return analyze_resume_file(file_name, text, target_role)


@router.post("/analyze-text", response_model=ResumeAnalysisResponse)
def analyze_resume_from_text(target_role: str, resume_text: str) -> dict:
    return analyze_resume_text(resume_text, target_role)
