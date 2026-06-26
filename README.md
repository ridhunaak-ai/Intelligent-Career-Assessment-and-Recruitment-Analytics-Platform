# AI-Powered Career Assessment and Intelligent Interview Platform

Production-ready scaffold for a premium AI SaaS placement-preparation platform. It includes a custom Streamlit frontend, FastAPI backend, MySQL schema, Gemini-based AI service wrappers, RAG/CV/speech extension points, and architecture diagrams.

## Features

- Student and admin authentication APIs with secure password hashing.
- Resume upload and AI resume intelligence for PDF, DOCX, image OCR, text, and markdown inputs.
- ATS score, role match, skill extraction, gap analysis, strengths, weaknesses, and improvement suggestions.
- Dynamic Gemini interview question generation with resume-based and topic-based modes.
- Adaptive answer evaluation with technical, semantic, communication, and practical dimensions.
- Voice interview hooks using SpeechRecognition for speech-to-text and pyttsx3 for text-to-speech.
- Streamlit-WebRTC live camera panel embedded directly in the live interview workflow.
- Violation timeline for face missing, multiple persons, looking away, blocked camera, and related events.
- AI career assistant and personalized weekly learning roadmap.
- Student dashboard, admin dashboard, reports, charts, and progress tracking.

## Project Structure

```text
ai-career-platform/
  backend/
    core/              # Settings and security
    routes/            # FastAPI route modules
    services/          # LLM, resume, interview, career, monitoring logic
    utils/             # File parsing helpers
    main.py            # FastAPI entrypoint
  frontend/
    streamlit_app.py   # Premium Streamlit UI
    api_client.py      # Backend client with demo fallbacks
  database/
    schema.sql         # MySQL schema
  docs/
    architecture.mmd   # Mermaid architecture diagram
    er_diagram.mmd     # Mermaid ER diagram
    workflow.mmd       # Mermaid workflow diagram
  scripts/
    run_backend.ps1
    run_frontend.ps1
```

## Quick Start

```powershell
cd outputs/ai-career-platform
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Start MySQL with Docker:

```powershell
docker compose up -d mysql
```

Run the API:

```powershell
.\scripts\run_backend.ps1
```

Run the Streamlit app in a second terminal:

```powershell
.\scripts\run_frontend.ps1
```

Do not run helper files like `frontend/webrtc_camera.py` directly. The run scripts launch the project through the local `.venv` Python so Streamlit-WebRTC, aiortc, aioice, and av are loaded from the correct environment.

Open:

- Frontend: <http://localhost:8501>
- Backend docs: <http://localhost:8000/docs>
- Health check: <http://localhost:8000/health>

## Configuration

Copy `.env.example` to `.env` and set:

- `GEMINI_API_KEY` for live Gemini responses.
- MySQL values if you do not use the Docker defaults.
- `CHROMA_DIR` and `UPLOAD_DIR` for local RAG and file storage.

The app includes deterministic demo fallbacks. The UI opens and the main flows work even before Gemini, MySQL, SpeechRecognition microphone access, YOLO, and ChromaDB are fully provisioned.

## Voice Module

Voice features are centralized in `voice_module.py`:

- `speak_text(text)` speaks interview questions using `pyttsx3`.
- `listen_answer()` records from the system microphone using `SpeechRecognition`.
- Speech recognition adjusts for ambient noise, waits up to 15 seconds to start, records phrases up to 60 seconds, and uses `en-IN`.
- Error return values are `VOICE_NOT_CLEAR`, `TIMEOUT_ERROR`, `INTERNET_ERROR`, and `MIC_ERROR`.

## Camera Monitoring

The project uses `streamlit-webrtc` as the only webcam solution. Live browser frames are processed by `frontend/webrtc_camera.py`, which uses the shared monitoring service to calculate face visibility, camera focus, face missing duration, multiple person detection, looking away detection, camera block detection, monitoring score, and real-time violations.

Camera monitoring is not a separate student workflow. It is embedded in the `AI Interview` page so the left side runs the current question, voice controls, answer box, and Gemini evaluation, while the right side keeps the live camera, monitoring score, violation count, face missing timer, and alert state active during the interview.

The interview page supports two modes:

- Resume-Based Interview: upload or reuse a resume, select target role, difficulty, and question count. Gemini generates questions from resume projects, skills, education, certifications, technologies, and experience.
- Normal Interview: select role, topic, difficulty, and question count. Gemini generates dynamic role/topic questions without CSV files.

Only one question is shown at a time. After each submitted answer, Gemini evaluates it and the next question appears. After the final answer, the app generates a final report with answer, technical, communication, monitoring, violation, and career readiness scores.

The WebRTC configuration uses a standard Google STUN server for reliable browser negotiation. A small Windows runtime guard prevents stale `aioice` retry callbacks from spamming the terminal after refresh or stream close.

Phone and book/notes detection is supported through YOLO when you provide a local model path:

```env
YOLO_MODEL_PATH=D:\models\yolov8n.pt
```

The interview page starts the camera after questions are generated and stops it when the interview ends. If the face is missing for more than 5 seconds, the UI plays an alert sound, displays a warning, and sends a violation record request to the backend.

## API Overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/resume/analyze`
- `POST /api/interview/generate`
- `POST /api/interview/evaluate`
- `POST /api/monitoring/frame`
- `POST /api/career/assistant`
- `GET /api/career/roadmap`
- `GET /api/dashboard/student`
- `GET /api/dashboard/admin`

## Production Notes

- Replace the demo auth flow in the frontend with token-backed API auth.
- Store uploaded resumes in object storage for multi-server deployments.
- Run ChromaDB with persistent backups if using RAG for institutional knowledge bases.
- Move CV object detection to a worker process or GPU service for YOLOv8 at scale.
- Add Alembic migrations before evolving the MySQL schema.
- Add HTTPS, strict CORS, secrets management, audit logging, and rate limiting before public release.
