import time
import base64
from datetime import datetime
from io import BytesIO
import math
from pathlib import Path
import sys
import wave

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from webrtc_runtime_patch import apply_webrtc_runtime_patch

apply_webrtc_runtime_patch()

from api_client import get_json, post_json, post_resume
from voice_module import (
    INTERNET_ERROR,
    MIC_ERROR,
    TIMEOUT_ERROR,
    VOICE_NOT_CLEAR,
    listen_answer,
    speak_text,
)
from webrtc_camera import render_webrtc_camera


st.set_page_config(
    page_title="AI Career Readiness Platform",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded",
)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #070B16;
  --panel: rgba(16, 24, 39, 0.82);
  --sidebar: #0B1120;
  --border: rgba(255,255,255,0.08);
  --text: #FFFFFF;
  --muted: #94A3B8;
  --primary: #6D4AFF;
  --secondary: #8B5CF6;
  --blue: #3B82F6;
  --cyan: #22D3EE;
  --success: #22C55E;
  --warning: #F59E0B;
  --danger: #EF4444;
}

html, body, [class*="css"] {
  font-family: 'Inter', sans-serif;
}

.stApp {
  background:
    radial-gradient(circle at 20% 0%, rgba(109, 74, 255, 0.28), transparent 32%),
    radial-gradient(circle at 90% 10%, rgba(34, 211, 238, 0.14), transparent 30%),
    linear-gradient(135deg, #070B16 0%, #0A1020 48%, #080A14 100%);
  color: var(--text);
}

[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0B1120 0%, #080D1A 100%);
  border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] * {
  color: var(--text);
}

.brand {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 16px 8px 22px 8px;
}

.logo {
  width: 42px;
  height: 42px;
  display: grid;
  place-items: center;
  border-radius: 14px;
  background: linear-gradient(135deg, var(--primary), var(--cyan));
  color: white;
  font-weight: 800;
  box-shadow: 0 16px 40px rgba(109, 74, 255, 0.35);
}

.brand-title {
  font-weight: 800;
  line-height: 1.05;
}

.brand-subtitle {
  color: var(--muted);
  font-size: 12px;
  margin-top: 4px;
}

.hero {
  min-height: 260px;
  padding: 34px;
  border: 1px solid var(--border);
  border-radius: 16px;
  background:
    linear-gradient(135deg, rgba(109, 74, 255, 0.24), rgba(34, 211, 238, 0.08)),
    rgba(16, 24, 39, 0.62);
  box-shadow: 0 24px 70px rgba(0,0,0,0.32);
  overflow: hidden;
  position: relative;
}

.hero:after {
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.04) 1px, transparent 1px);
  background-size: 36px 36px;
  mask-image: linear-gradient(90deg, black, transparent);
  pointer-events: none;
}

.eyebrow {
  color: var(--cyan);
  font-size: 13px;
  font-weight: 700;
  letter-spacing: 0;
  text-transform: uppercase;
}

.headline {
  max-width: 780px;
  font-size: 42px;
  line-height: 1.08;
  margin: 10px 0 12px;
  font-weight: 800;
}

.subcopy {
  max-width: 760px;
  color: var(--muted);
  font-size: 16px;
  line-height: 1.7;
}

.glass-card {
  padding: 20px;
  border: 1px solid var(--border);
  border-radius: 16px;
  background: rgba(16, 24, 39, 0.74);
  box-shadow: 0 16px 42px rgba(0,0,0,0.22);
  backdrop-filter: blur(18px);
  transition: transform .18s ease, border-color .18s ease;
}

.glass-card:hover {
  transform: translateY(-2px);
  border-color: rgba(139, 92, 246, 0.36);
}

.metric-label {
  color: var(--muted);
  font-size: 13px;
  font-weight: 600;
}

.metric-value {
  font-size: 32px;
  font-weight: 800;
  margin-top: 8px;
}

.metric-trend {
  color: var(--success);
  font-size: 12px;
  margin-top: 8px;
}

.section-title {
  font-size: 22px;
  font-weight: 800;
  margin: 26px 0 14px;
}

.chip {
  display: inline-flex;
  align-items: center;
  margin: 4px 6px 4px 0;
  padding: 8px 11px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: rgba(255,255,255,0.05);
  color: #DDE7FF;
  font-size: 12px;
  font-weight: 600;
}

.status-ok { color: var(--success); font-weight: 800; }
.status-warn { color: var(--warning); font-weight: 800; }
.status-bad { color: var(--danger); font-weight: 800; }

.timeline-row {
  border-left: 2px solid rgba(109,74,255,.6);
  padding: 4px 0 18px 18px;
  margin-left: 10px;
}

.chat-user, .chat-ai {
  padding: 14px 16px;
  border-radius: 16px;
  margin: 10px 0;
  border: 1px solid var(--border);
}
.chat-user { background: rgba(109,74,255,.24); margin-left: 8%; }
.chat-ai { background: rgba(16,24,39,.82); margin-right: 8%; }

.stButton > button, .stDownloadButton > button {
  border: 1px solid rgba(255,255,255,.12);
  border-radius: 12px;
  background: linear-gradient(135deg, #6D4AFF, #3B82F6);
  color: white;
  font-weight: 700;
  min-height: 42px;
  transition: transform .16s ease, box-shadow .16s ease;
}

.stButton > button:hover, .stDownloadButton > button:hover {
  transform: translateY(-1px);
  box-shadow: 0 16px 30px rgba(109,74,255,.28);
  border-color: rgba(255,255,255,.22);
}

div[data-baseweb="input"], div[data-baseweb="select"], textarea {
  border-radius: 12px !important;
}

[data-testid="stMetric"] {
  background: rgba(16,24,39,.72);
  border: 1px solid var(--border);
  padding: 16px;
  border-radius: 16px;
}

.camera-shell {
  padding: 16px;
  border: 1px solid var(--border);
  border-radius: 16px;
  background: rgba(16, 24, 39, 0.74);
  box-shadow: 0 16px 42px rgba(0,0,0,0.22);
}

.alert-banner {
  padding: 14px 16px;
  margin: 12px 0;
  border-radius: 14px;
  background: rgba(239, 68, 68, 0.14);
  border: 1px solid rgba(239, 68, 68, 0.34);
  color: #FCA5A5;
  font-weight: 800;
}
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)


MENU = [
    "Dashboard",
    "Resume Intelligence",
    "AI Interview",
    "Violation Report",
    "AI Career Assistant",
    "Learning Roadmap",
    "Reports",
    "Admin Dashboard",
    "Settings",
]


def init_state() -> None:
    defaults = {
        "page": "Dashboard",
        "authenticated": False,
        "role": "Student",
        "resume_result": None,
        "questions": [],
        "evaluations": [],
        "selected_interview_type": None,
        "interview_started": False,
        "interview_completed": False,
        "generated_questions": [],
        "current_question_index": 0,
        "answers": [],
        "monitoring_stats": {"scores": [], "latest": {}, "last_update": None},
        "violation_logs": [],
        "final_interview_report": None,
        "live_answer": "",
        "interview_config": {},
        "interview_resume_result": None,
        "interview_active": False,
        "camera_instance_id": 0,
        "monitoring_camera_active": True,
        "monitoring_violations": [],
        "face_alert_sent": False,
        "chat": [
            ("ai", "Welcome. Share your target role or paste resume context and I will help you prepare.")
        ],
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def sidebar() -> None:
    st.sidebar.markdown(
        """
        <div class="brand">
          <div class="logo">AI</div>
          <div>
            <div class="brand-title">AI Career<br/>Readiness</div>
            <div class="brand-subtitle">Interview Intelligence Platform</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    for item in MENU:
        active = item == st.session_state.page
        label = f"{'>' if active else ' '} {item}"
        if st.sidebar.button(label, key=f"nav_{item}", use_container_width=True):
            st.session_state.page = item
            st.rerun()
    st.sidebar.divider()
    st.sidebar.caption("Signed in as demo student")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.page = "Dashboard"
        st.rerun()


def login_page() -> None:
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        st.markdown(
            """
            <div class="hero">
              <div class="eyebrow">Placement readiness operating system</div>
              <div class="headline">AI-powered career assessment and intelligent interview platform</div>
              <div class="subcopy">
                Resume intelligence, adaptive interviews, live camera monitoring, communication analysis,
                violation detection, and personalized learning roadmaps in one premium student dashboard.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.subheader("Welcome Back")
        role = st.segmented_control("Role", ["Student", "Admin"], default="Student")
        email = st.text_input("Email", value="student@example.com")
        password = st.text_input("Password", type="password", value="password123")
        remember = st.checkbox("Remember me", value=True)
        col_a, col_b = st.columns(2)
        with col_a:
            login = st.button("Login", use_container_width=True)
        with col_b:
            register = st.button("Register", use_container_width=True)
        if login or register:
            st.session_state.authenticated = True
            st.session_state.role = role
            st.toast(f"{role} session started for {email}")
            st.rerun()
        if remember:
            st.caption("Demo mode keeps the local session active.")
        st.markdown("</div>", unsafe_allow_html=True)


def score_card(label: str, value: int | float, trend: str = "+4% this week") -> None:
    st.markdown(
        f"""
        <div class="glass-card">
          <div class="metric-label">{label}</div>
          <div class="metric-value">{value}</div>
          <div class="metric-trend">{trend}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def radar_chart(values: list[int]) -> go.Figure:
    categories = ["Resume", "ATS", "Interview", "Communication", "Monitoring", "Readiness"]
    fig = go.Figure(
        data=go.Scatterpolar(
            r=values,
            theta=categories,
            fill="toself",
            line=dict(color="#22D3EE", width=3),
            fillcolor="rgba(109,74,255,.28)",
        )
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=24, r=24, t=24, b=24),
        polar=dict(radialaxis=dict(visible=True, range=[0, 100], gridcolor="rgba(255,255,255,.08)")),
        showlegend=False,
        height=360,
    )
    return fig


def alert_audio_html() -> str:
    sample_rate = 8000
    duration = 0.35
    frequency = 880
    amplitude = 12000
    buffer = BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)
        for idx in range(int(sample_rate * duration)):
            value = int(amplitude * math.sin(2 * math.pi * frequency * idx / sample_rate))
            audio.writeframesraw(value.to_bytes(2, byteorder="little", signed=True))
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f'<audio autoplay><source src="data:audio/wav;base64,{encoded}" type="audio/wav"></audio>'


def render_camera_status(status: dict, violations: list[dict]) -> None:
    status = status or {}
    update_monitoring_state(status, violations)
    if not status:
        st.info("Waiting for browser camera permission and the first live frame.")
        return
    if status.get("camera_error"):
        st.warning("Camera frame processing is recovering. Please keep the camera tab open and retry if the stream is paused.")
        return
    face_missing_seconds = status.get("face_missing_seconds", 0)
    cards = [
        ("Face Visible", "Yes" if status.get("face_visible") else "No", "status-ok" if status.get("face_visible") else "status-bad"),
        ("Camera Focus", "Stable" if status.get("camera_focus", True) else "Low", "status-ok" if status.get("camera_focus", True) else "status-warn"),
        ("Face Missing Timer", f"{face_missing_seconds:.1f}s", "status-bad" if face_missing_seconds > 5 else "status-ok"),
        ("Multiple Persons", "Yes" if status.get("multiple_persons") else "No", "status-bad" if status.get("multiple_persons") else "status-ok"),
        ("Mobile Phone", "Detected" if status.get("mobile_detected") else "Clear", "status-bad" if status.get("mobile_detected") else "status-ok"),
        ("Books/Notes", "Detected" if status.get("book_notes_detected") else "Clear", "status-bad" if status.get("book_notes_detected") else "status-ok"),
        ("Looking Away", "Yes" if status.get("looking_away") else "No", "status-warn" if status.get("looking_away") else "status-ok"),
        ("Camera Block", "Yes" if status.get("camera_blocked") else "No", "status-bad" if status.get("camera_blocked") else "status-ok"),
    ]
    for label, value, klass in cards:
        st.markdown(f'<div class="glass-card"><div class="metric-label">{label}</div><div class="{klass}">{value}</div></div>', unsafe_allow_html=True)
    st.metric("Monitoring Score", f"{status.get('monitoring_score', 100):.0f}")
    st.caption(f"Last frame processed: {status.get('updated_at', 'waiting for camera')}")
    if status.get("alert_active"):
        st.markdown(alert_audio_html(), unsafe_allow_html=True)
        st.markdown('<div class="alert-banner">Face not detected for more than 5 seconds. Please keep your face inside the camera.</div>', unsafe_allow_html=True)
        if not st.session_state.face_alert_sent:
            post_json(
                "/api/monitoring/violation",
                {
                    "session_id": st.session_state.get("interview_session_id"),
                    "violation_type": "face_missing",
                    "severity": "high",
                    "details": "Face not detected for more than 5 seconds",
                    "timestamp_ms": int(time.time() * 1000),
                },
                {"stored": False},
            )
            st.session_state.face_alert_sent = True
    elif status.get("face_visible"):
        st.session_state.face_alert_sent = False
    if violations:
        st.session_state.monitoring_violations = violations


def render_camera_card(key: str, camera_active: bool = True) -> tuple[dict, list[dict]]:
    if not camera_active:
        st.warning("Camera is stopped. Start the camera to resume live monitoring.")
        return {}, []
    reset_col, help_col = st.columns([0.28, 0.72])
    if reset_col.button("Reset Camera", key=f"{key}_reset", use_container_width=True):
        st.session_state.camera_instance_id += 1
        st.session_state.monitoring_stats = {"scores": [], "latest": {}, "last_update": None}
        st.rerun()
    help_col.caption(
        "Click START in the camera box and allow camera permission. If Edge shows Permission denied, use the camera icon in the address bar and set Camera to Allow."
    )
    st.markdown('<div class="camera-shell">', unsafe_allow_html=True)
    stable_key = f"{key}-{st.session_state.camera_instance_id}"
    ctx = render_webrtc_camera(key=stable_key, camera_active=camera_active)
    st.markdown("</div>", unsafe_allow_html=True)
    processor = getattr(ctx, "video_processor", None) if ctx else None
    if processor:
        return processor.get_status(), processor.get_violations()
    st.warning(
        "Camera is not active yet. If you see Permission denied, click the camera/lock icon in the address bar, allow camera for localhost:8501, then press Reset Camera."
    )
    return {}, []


def update_monitoring_state(status: dict, violations: list[dict]) -> None:
    if status:
        stats = st.session_state.monitoring_stats
        stats["latest"] = status
        updated_at = status.get("updated_at")
        if updated_at and updated_at != stats.get("last_update"):
            stats["last_update"] = updated_at
            stats["scores"].append(float(status.get("monitoring_score", 100)))
            stats["scores"] = stats["scores"][-300:]
    if violations:
        cleaned_logs = []
        for item in violations:
            cleaned_logs.append(
                {
                    "time": item.get("time"),
                    "type": item.get("type"),
                    "severity": item.get("severity"),
                    "details": item.get("details"),
                }
            )
        st.session_state.violation_logs = cleaned_logs
        st.session_state.monitoring_violations = cleaned_logs


def reset_live_interview() -> None:
    st.session_state.selected_interview_type = None
    st.session_state.interview_started = False
    st.session_state.interview_completed = False
    st.session_state.generated_questions = []
    st.session_state.questions = []
    st.session_state.current_question_index = 0
    st.session_state.answers = []
    st.session_state.evaluations = []
    st.session_state.monitoring_stats = {"scores": [], "latest": {}, "last_update": None}
    st.session_state.violation_logs = []
    st.session_state.monitoring_violations = []
    st.session_state.final_interview_report = None
    st.session_state.live_answer = ""
    st.session_state.interview_active = False
    st.session_state.camera_instance_id += 1
    st.session_state.face_alert_sent = False


def build_interview_report() -> dict:
    evaluations = st.session_state.evaluations
    dimensions = [item.get("dimensions", {}) for item in evaluations]
    scores = [float(item.get("score", 0)) for item in evaluations]
    technical_scores = [float(item.get("technical_understanding", item.get("technical", 0)) or item.get("technical_understanding", 0)) for item in dimensions]
    communication_scores = [float(item.get("communication", 0)) for item in dimensions]
    monitoring_scores = st.session_state.monitoring_stats.get("scores", [])
    violation_logs = st.session_state.violation_logs
    violation_types = [item.get("type", "") for item in violation_logs]
    missing_concepts: list[str] = []
    for item in evaluations:
        missing_concepts.extend(item.get("missing_concepts", []))
    weak_topics = sorted(set(missing_concepts))[:6] or ["Add deeper technical examples", "Discuss trade-offs clearly"]
    strengths = []
    if scores and sum(scores) / len(scores) >= 75:
        strengths.append("Strong baseline answer quality")
    if communication_scores and sum(communication_scores) / len(communication_scores) >= 75:
        strengths.append("Clear communication")
    if not strengths:
        strengths = ["Completed the full interview flow", "Showed role preparation intent"]

    average_answer = round(sum(scores) / max(len(scores), 1), 1)
    technical_score = round(sum(technical_scores) / max(len(technical_scores), 1), 1) if technical_scores else average_answer
    communication_score = round(sum(communication_scores) / max(len(communication_scores), 1), 1) if communication_scores else average_answer
    monitoring_score = round(sum(monitoring_scores) / max(len(monitoring_scores), 1), 1) if monitoring_scores else 100
    resume_score = None
    if st.session_state.selected_interview_type == "Resume-Based Interview":
        resume_score = (st.session_state.interview_resume_result or st.session_state.resume_result or {}).get("resume_score")
    career_readiness = round(
        (average_answer * 0.35)
        + (technical_score * 0.25)
        + (communication_score * 0.2)
        + (monitoring_score * 0.2),
        1,
    )
    report = {
        "interview_type": st.session_state.selected_interview_type,
        "resume_score": resume_score,
        "average_answer_score": average_answer,
        "technical_score": technical_score,
        "communication_score": communication_score,
        "monitoring_score": monitoring_score,
        "violation_count": len(violation_logs),
        "face_missing_count": violation_types.count("face_missing"),
        "looking_away_count": violation_types.count("looking_away"),
        "mobile_phone_detected_count": violation_types.count("mobile_phone"),
        "multiple_person_count": violation_types.count("multiple_persons"),
        "weak_topics": weak_topics,
        "strengths": strengths,
        "improvement_suggestions": [
            "Use structured answers: definition, example, trade-off, metric.",
            "Add project-specific evidence and measurable impact.",
            "Practice concise explanations under live camera conditions.",
        ],
        "career_readiness_score": career_readiness,
    }
    post_json(
        "/api/interview/final-report",
        {
            "config": st.session_state.interview_config,
            "answers": st.session_state.answers,
            "evaluations": st.session_state.evaluations,
            "monitoring_stats": st.session_state.monitoring_stats,
            "violation_logs": violation_logs,
            "report": report,
        },
        {"stored": False},
    )
    return report


def dashboard_page() -> None:
    data = get_json("/api/dashboard/student", {})
    fallback = {
        "resume_score": 84,
        "ats_score": 78,
        "interview_score": 81,
        "communication_score": 76,
        "monitoring_score": 92,
        "career_readiness_score": 82,
        "role_match": 72,
        "activities": ["Resume analyzed", "Interview completed", "Roadmap updated"],
    }
    data = fallback | data
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">Student command center</div>
          <div class="headline">Your placement readiness, measured and improved daily.</div>
          <div class="subcopy">Track resume quality, interview depth, communication clarity, monitoring trust, and role readiness from one dashboard.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    cols = st.columns(6)
    metrics = [
        ("Resume Score", data["resume_score"]),
        ("ATS Score", data["ats_score"]),
        ("Interview Score", data["interview_score"]),
        ("Communication", data["communication_score"]),
        ("Monitoring", data["monitoring_score"]),
        ("Readiness", data["career_readiness_score"]),
    ]
    for col, (label, value) in zip(cols, metrics):
        with col:
            score_card(label, value)

    left, right = st.columns([1.2, 0.8], gap="large")
    with left:
        st.markdown('<div class="section-title">Readiness Radar</div>', unsafe_allow_html=True)
        st.plotly_chart(
            radar_chart([data["resume_score"], data["ats_score"], data["interview_score"], data["communication_score"], data["monitoring_score"], data["career_readiness_score"]]),
            use_container_width=True,
        )
    with right:
        st.markdown('<div class="section-title">Recent Activity</div>', unsafe_allow_html=True)
        for activity in data["activities"]:
            st.markdown(f'<div class="timeline-row">{activity}<br/><small>{datetime.now():%d %b, %I:%M %p}</small></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-title">Quick Actions</div>', unsafe_allow_html=True)
        action_cols = st.columns(3)
        if action_cols[0].button("Upload Resume", use_container_width=True):
            st.session_state.page = "Resume Intelligence"
            st.rerun()
        if action_cols[1].button("Start Interview", use_container_width=True):
            st.session_state.page = "AI Interview"
            st.rerun()
        if action_cols[2].button("Ask AI", use_container_width=True):
            st.session_state.page = "AI Career Assistant"
            st.rerun()


def resume_page() -> None:
    st.title("AI Resume Intelligence")
    left, right = st.columns([0.9, 1.1], gap="large")
    with left:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        target_role = st.selectbox("Target role", ["AI Engineer", "Data Scientist", "Backend Developer", "Frontend Developer"])
        uploaded = st.file_uploader("Upload resume", type=["pdf", "docx", "png", "jpg", "jpeg", "txt", "md"])
        resume_text = st.text_area("Or paste resume text", height=220, placeholder="Paste resume content for instant demo analysis...")
        if st.button("Analyze Resume", use_container_width=True):
            st.session_state.resume_result = post_resume(uploaded, target_role, resume_text)
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        result = st.session_state.resume_result
        if not result:
            st.info("Upload or paste a resume to generate AI scoring, ATS fit, skills, gaps, and suggestions.")
            return
        c1, c2, c3 = st.columns(3)
        with c1:
            score_card("Resume Score", result["resume_score"], "AI quality score")
        with c2:
            score_card("ATS Score", result["ats_score"], "Keyword alignment")
        with c3:
            score_card("Role Match", result["role_match"], "Fit for target role")
        st.markdown('<div class="section-title">Resume Summary</div>', unsafe_allow_html=True)
        st.write(result["summary"])
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown('<div class="section-title">Skills Found</div>', unsafe_allow_html=True)
            st.markdown("".join(f'<span class="chip">{skill}</span>' for skill in result["technical_skills"] + result["soft_skills"]), unsafe_allow_html=True)
            st.markdown('<div class="section-title">Strengths</div>', unsafe_allow_html=True)
            for item in result["strengths"]:
                st.success(item)
        with col_b:
            st.markdown('<div class="section-title">Missing Skills</div>', unsafe_allow_html=True)
            st.markdown("".join(f'<span class="chip">{skill}</span>' for skill in result["missing_skills"]), unsafe_allow_html=True)
            st.markdown('<div class="section-title">Improvement Suggestions</div>', unsafe_allow_html=True)
            for item in result["suggestions"]:
                st.warning(item)


def interview_page() -> None:
    st.title("Live AI Interview")
    if st.session_state.interview_completed and st.session_state.final_interview_report:
        report = st.session_state.final_interview_report
        st.markdown('<div class="section-title">Final Interview Report</div>', unsafe_allow_html=True)
        cols = st.columns(5)
        metric_items = [
            ("Answer Avg", report["average_answer_score"]),
            ("Technical", report["technical_score"]),
            ("Communication", report["communication_score"]),
            ("Monitoring", report["monitoring_score"]),
            ("Readiness", report["career_readiness_score"]),
        ]
        for col, (label, value) in zip(cols, metric_items):
            with col:
                score_card(label, value, "Final score")
        left, right = st.columns(2, gap="large")
        with left:
            st.subheader("Summary")
            st.write(f"Interview type: {report['interview_type']}")
            if report.get("resume_score") is not None:
                st.write(f"Resume score: {report['resume_score']}")
            st.write(f"Violations: {report['violation_count']}")
            st.write(f"Face missing: {report['face_missing_count']}")
            st.write(f"Looking away: {report['looking_away_count']}")
            st.write(f"Mobile phone detected: {report['mobile_phone_detected_count']}")
            st.write(f"Multiple persons: {report['multiple_person_count']}")
        with right:
            st.subheader("Weak Topics")
            for item in report["weak_topics"]:
                st.warning(item)
            st.subheader("Strengths")
            for item in report["strengths"]:
                st.success(item)
        st.subheader("Improvement Suggestions")
        for item in report["improvement_suggestions"]:
            st.info(item)
        if st.button("Start New Interview", use_container_width=True):
            reset_live_interview()
            st.rerun()
        return

    if not st.session_state.interview_started:
        st.markdown('<div class="section-title">Choose Interview Type</div>', unsafe_allow_html=True)
        type_cols = st.columns(2, gap="large")
        with type_cols[0]:
            if st.button("Resume-Based Interview", use_container_width=True):
                reset_live_interview()
                st.session_state.selected_interview_type = "Resume-Based Interview"
                st.rerun()
        with type_cols[1]:
            if st.button("Normal Interview", use_container_width=True):
                reset_live_interview()
                st.session_state.selected_interview_type = "Normal Interview"
                st.rerun()

        selected_type = st.session_state.selected_interview_type
        if selected_type is None:
            return
        st.markdown(f'<div class="section-title">{selected_type} Setup</div>', unsafe_allow_html=True)
        with st.container():
            st.markdown('<div class="glass-card">', unsafe_allow_html=True)
            role = st.selectbox("Target role", ["AI Engineer", "Data Scientist", "Backend Developer", "Frontend Developer", "Full Stack Developer"])
            difficulty = st.segmented_control("Difficulty", ["easy", "medium", "hard"], default="medium")
            count = st.slider("Number of questions", 1, 10, 5)
            topic = None
            resume_context = None
            uploaded_resume = None
            resume_text = ""
            use_existing_resume = False

            if selected_type == "Resume-Based Interview":
                use_existing_resume = bool(st.session_state.resume_result) and st.checkbox("Use already analyzed resume", value=True)
                uploaded_resume = st.file_uploader("Upload resume for this interview", type=["pdf", "docx", "png", "jpg", "jpeg", "txt", "md"])
                resume_text = st.text_area("Optional resume text/context", height=160, placeholder="Paste resume content if you do not upload a file...")
                st.caption("Questions will focus on projects, skills, experience, education, certifications, and technologies.")
            else:
                topic = st.text_input("Topic", value="RAG and vector databases")
                st.caption("Normal interviews generate dynamic role/topic questions. No CSV files are used.")

            if st.button("Generate Questions and Start Live Interview", use_container_width=True):
                resume_result = None
                if selected_type == "Resume-Based Interview":
                    if use_existing_resume:
                        resume_result = st.session_state.resume_result
                    else:
                        resume_result = post_resume(uploaded_resume, role, resume_text)
                        st.session_state.interview_resume_result = resume_result
                    resume_context = "\n".join(
                        [
                            str((resume_result or {}).get("summary", "")),
                            "Skills: " + ", ".join((resume_result or {}).get("technical_skills", [])),
                            "Missing skills: " + ", ".join((resume_result or {}).get("missing_skills", [])),
                        ]
                    )
                payload = {
                    "mode": "resume" if selected_type == "Resume-Based Interview" else "topic",
                    "role": role,
                    "topic": topic,
                    "difficulty": difficulty,
                    "number_of_questions": count,
                    "resume_context": resume_context,
                }
                fallback_questions = [
                    f"Tell me about one project or topic that proves your readiness for {role}.",
                    f"What technical trade-offs did you consider while working with {topic or 'your resume projects'}?",
                    f"Explain a difficult problem you solved and how you measured success.",
                ][:count]
                result = post_json("/api/interview/generate", payload, {"questions": fallback_questions, "next_difficulty": difficulty})
                st.session_state.generated_questions = result.get("questions", fallback_questions)
                st.session_state.questions = st.session_state.generated_questions
                st.session_state.current_question_index = 0
                st.session_state.answers = []
                st.session_state.evaluations = []
                st.session_state.live_answer = ""
                st.session_state.interview_config = {
                    "interview_type": selected_type,
                    "role": role,
                    "topic": topic,
                    "difficulty": difficulty,
                    "number_of_questions": count,
                }
                st.session_state.interview_started = True
                st.session_state.interview_active = True
                st.session_state.camera_instance_id += 1
                st.session_state.face_alert_sent = False
                st.toast("Live interview started. Camera will open in the interview panel.")
            st.markdown("</div>", unsafe_allow_html=True)
        return

    left, right = st.columns([1.08, 0.92], gap="large")
    questions = st.session_state.generated_questions
    current_index = st.session_state.current_question_index
    current_question = questions[current_index] if current_index < len(questions) else ""
    answer_key = f"live_answer_{current_index}"
    st.session_state.setdefault(answer_key, "")

    with left:
        st.markdown('<div class="section-title">Current Question</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="glass-card">
              <div class="metric-label">Question {current_index + 1} of {len(questions)}</div>
              <h3>{current_question}</h3>
            </div>
            """,
            unsafe_allow_html=True,
        )
        controls = st.columns([0.26, 0.26, 0.28, 0.2])
        if controls[0].button("Speak Question", use_container_width=True):
            speech_status = speak_text(current_question)
            if speech_status != "VOICE_OK":
                st.warning(f"Text-to-speech error: {speech_status}")
        if controls[1].button("Record Answer", use_container_width=True):
            with st.spinner("Listening for your answer..."):
                transcript = listen_answer()
            if transcript in {VOICE_NOT_CLEAR, TIMEOUT_ERROR, INTERNET_ERROR, MIC_ERROR}:
                st.warning(f"Speech-to-text error: {transcript}")
            else:
                st.session_state[answer_key] = transcript
                st.toast("Answer captured. You can edit it before submitting.")
        if controls[3].button("End", use_container_width=True):
            st.session_state.interview_active = False
            st.session_state.camera_instance_id += 1
            st.session_state.interview_completed = True
            st.session_state.final_interview_report = build_interview_report()
            st.rerun()

        answer = st.text_area("Converted answer", key=answer_key, height=180)
        if st.button("Submit Answer", use_container_width=True):
            if not answer.strip():
                st.warning("Please record or type an answer before submitting.")
            else:
                evaluation = post_json(
                    "/api/interview/evaluate",
                    {
                        "question": current_question,
                        "answer": answer,
                        "role": st.session_state.interview_config.get("role", "AI Engineer"),
                        "difficulty": st.session_state.interview_config.get("difficulty", "medium"),
                    },
                    {
                        "score": 82,
                        "feedback": "Good answer. Add examples, trade-offs, and metrics.",
                        "missing_concepts": ["trade-offs", "metrics"],
                        "ideal_answer": "Define, explain, give practical example, measure impact.",
                        "follow_up": "How would this change at production scale?",
                        "dimensions": {"semantic_correctness": 84, "technical_understanding": 80, "communication": 86, "practical_knowledge": 78},
                    },
                )
                st.session_state.answers.append({"question": current_question, "answer": answer})
                st.session_state.evaluations.append(evaluation)
                if current_index + 1 >= len(questions):
                    st.session_state.interview_active = False
                    st.session_state.camera_instance_id += 1
                    st.session_state.interview_completed = True
                    st.session_state.final_interview_report = build_interview_report()
                else:
                    st.session_state.current_question_index += 1
                st.rerun()

        if st.session_state.evaluations:
            latest = st.session_state.evaluations[-1]
            st.markdown('<div class="section-title">Latest Feedback</div>', unsafe_allow_html=True)
            st.metric("Answer Score", latest.get("score", 0))
            st.write(latest.get("feedback", ""))
            st.caption(f"Follow-up: {latest.get('follow_up', '')}")

    with right:
        st.markdown('<div class="section-title">Live Camera and Monitoring</div>', unsafe_allow_html=True)
        status, violations = render_camera_card("career-interview-camera", st.session_state.interview_active)
        render_camera_status(status, violations)


def violations_page() -> None:
    st.title("Interview Violation Report")
    events = pd.DataFrame(
        [
            {"time": "00:04:18", "type": "Looking Away", "severity": "Low", "details": "Candidate looked away for 4 seconds"},
            {"time": "00:11:42", "type": "Face Missing", "severity": "High", "details": "Face unavailable for 6 seconds"},
            {"time": "00:18:09", "type": "Camera Blocked", "severity": "Medium", "details": "Frame confidence dropped"},
        ]
    )
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Face Missing", "Multiple Persons", "Mobile Phone", "Looking Away"], [1, 0, 0, 3]):
        with col:
            score_card(label, value, "Recorded")
    left, right = st.columns(2, gap="large")
    with left:
        fig = go.Figure(data=[go.Pie(labels=events["type"], values=[2, 1, 3], hole=.55)])
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=340)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = go.Figure(data=[go.Bar(x=events["type"], y=[1, 2, 1], marker_color=["#F59E0B", "#EF4444", "#8B5CF6"])])
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=340)
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(events, use_container_width=True, hide_index=True)


def assistant_page() -> None:
    st.title("AI Career Assistant")
    for sender, message in st.session_state.chat:
        cls = "chat-ai" if sender == "ai" else "chat-user"
        st.markdown(f'<div class="{cls}">{message}</div>', unsafe_allow_html=True)
    prompts = st.columns(3)
    examples = ["Improve my resume summary", "Build a 4-week AI roadmap", "Ask me backend interview questions"]
    for col, prompt in zip(prompts, examples):
        if col.button(prompt, use_container_width=True):
            st.session_state.pending_prompt = prompt
    message = st.chat_input("Ask about career guidance, resume help, interview prep, or learning recommendations")
    message = message or st.session_state.pop("pending_prompt", None)
    if message:
        st.session_state.chat.append(("user", message))
        response = post_json(
            "/api/career/assistant",
            {"message": message, "role": "AI Engineer", "resume_context": (st.session_state.resume_result or {}).get("summary")},
            {
                "answer": "Prioritize deployable projects, sharper resume evidence, and repeated interview practice.",
                "recommendations": ["Revise three bullets", "Build one project", "Practice five questions"],
            },
        )
        st.session_state.chat.append(("ai", response["answer"] + "<br/><br/>" + "<br/>".join(response["recommendations"])))
        st.rerun()


def roadmap_page() -> None:
    st.title("Personalized Learning Roadmap")
    gaps = (st.session_state.resume_result or {}).get("missing_skills", ["RAG", "MLOps", "System Design"])
    data = get_json(f"/api/career/roadmap?role=AI%20Engineer&gaps={','.join(gaps)}", {})
    data = data or {
        "weeks": [{"week": i, "focus": gap, "outcome": f"Build a mini-project with {gap}"} for i, gap in enumerate(gaps, start=1)],
        "projects": ["RAG resume reviewer", "Interview evaluator", "Monitoring dashboard"],
        "certifications": ["Google Cloud AI", "Azure AI Fundamentals"],
    }
    st.markdown("".join(f'<span class="chip">{gap}</span>' for gap in gaps), unsafe_allow_html=True)
    for item in data["weeks"]:
        st.markdown(
            f"""
            <div class="glass-card">
              <div class="metric-label">Week {item["week"]}</div>
              <h3>{item["focus"]}</h3>
              <p>{item["outcome"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(100, item["week"] * 16))
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Recommended Projects")
        for project in data["projects"]:
            st.success(project)
    with col_b:
        st.subheader("Recommended Certifications")
        for certification in data["certifications"]:
            st.info(certification)


def reports_page() -> None:
    st.title("Career Readiness Report")
    report = """
    AI Career Readiness Report

    Resume: Strong baseline with opportunities for metrics and deployment proof.
    Interview: Good conceptual clarity; needs richer examples and trade-off discussion.
    Monitoring: Stable session with one high-severity face-missing event.
    Communication: Clear, but answers should be more structured and concise.
    Overall Readiness: 82/100.
    """
    cols = st.columns(5)
    for col, label, value in zip(cols, ["Resume", "Interview", "Monitoring", "Communication", "Readiness"], [84, 81, 92, 76, 82]):
        with col:
            score_card(label, value, "Report metric")
    st.text_area("Report preview", report, height=260)
    st.download_button("Download PDF-ready Report", report, file_name="career-readiness-report.txt")


def admin_page() -> None:
    st.title("Admin Dashboard")
    data = get_json("/api/dashboard/admin", {})
    data = {"students": 248, "interviews": 631, "violations": 42, "resume_reports": 314, "average_readiness": 78} | data
    cols = st.columns(5)
    for col, label, key in zip(cols, ["Students", "Interviews", "Violations", "Resume Reports", "Avg Readiness"], ["students", "interviews", "violations", "resume_reports", "average_readiness"]):
        with col:
            score_card(label, data[key], "Platform metric")
    df = pd.DataFrame(
        [
            {"student": "Aarav Mehta", "role": "AI Engineer", "readiness": 86, "violations": 0},
            {"student": "Diya Sharma", "role": "Data Scientist", "readiness": 79, "violations": 2},
            {"student": "Kabir Rao", "role": "Backend Developer", "readiness": 74, "violations": 1},
        ]
    )
    fig = go.Figure(data=[go.Scatter(x=["Mon", "Tue", "Wed", "Thu", "Fri"], y=[70, 73, 76, 78, 82], mode="lines+markers", line=dict(color="#22D3EE", width=4))])
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", height=320)
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(df, use_container_width=True, hide_index=True)


def settings_page() -> None:
    st.title("Settings")
    st.text_input("Backend URL", value="http://localhost:8000")
    st.text_input("Gemini model", value="gemini-1.5-flash")
    st.toggle("Enable camera violation alerts", value=True)
    st.toggle("Enable answer text-to-speech", value=True)
    st.slider("Face missing alert threshold", 3, 15, 5)
    if st.button("Save Settings"):
        with st.spinner("Saving platform settings"):
            time.sleep(0.6)
        st.success("Settings saved for this demo session.")


def main() -> None:
    init_state()
    if not st.session_state.authenticated:
        login_page()
        return
    sidebar()
    pages = {
        "Dashboard": dashboard_page,
        "Resume Intelligence": resume_page,
        "AI Interview": interview_page,
        "Violation Report": violations_page,
        "AI Career Assistant": assistant_page,
        "Learning Roadmap": roadmap_page,
        "Reports": reports_page,
        "Admin Dashboard": admin_page,
        "Settings": settings_page,
    }
    pages[st.session_state.page]()


if __name__ == "__main__":
    main()
