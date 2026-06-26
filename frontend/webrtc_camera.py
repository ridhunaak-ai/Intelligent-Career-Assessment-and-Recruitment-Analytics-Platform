from __future__ import annotations

import threading
import time
from collections import deque
from dataclasses import asdict, dataclass, field
from datetime import datetime
from types import SimpleNamespace

from webrtc_runtime_patch import apply_webrtc_runtime_patch


apply_webrtc_runtime_patch()

import av
from streamlit_webrtc import webrtc_streamer, WebRtcMode, RTCConfiguration

from backend.services.monitoring_service import FrameMonitor


RTC_CONFIGURATION = RTCConfiguration(
    {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
)
CAMERA_CONSTRAINTS = {
    "video": {
        "width": {"ideal": 640},
        "height": {"ideal": 480},
        "frameRate": {"ideal": 15, "max": 30},
        "facingMode": "user",
    },
    "audio": False,
}

_MONITOR = FrameMonitor()
_STATE_LOCK = threading.Lock()
_CAMERA_STATES: dict[str, "CameraState"] = {}


@dataclass
class CameraState:
    lock: threading.Lock = field(default_factory=threading.Lock)
    latest_result: dict = field(default_factory=dict)
    face_missing_started_at: float | None = None
    alert_active: bool = False
    alert_recorded: bool = False
    violations: deque[dict] = field(default_factory=lambda: deque(maxlen=100))


class CameraContext:
    def __init__(self, context, state: CameraState | None) -> None:
        self.context = context
        self.video_processor = self if state else None
        self._state = state

    def get_status(self) -> dict:
        if not self._state:
            return {}
        with self._state.lock:
            return dict(self._state.latest_result)

    def get_violations(self) -> list[dict]:
        if not self._state:
            return []
        with self._state.lock:
            return list(self._state.violations)


def _get_camera_state(key: str) -> CameraState:
    with _STATE_LOCK:
        if key not in _CAMERA_STATES:
            _CAMERA_STATES[key] = CameraState()
        return _CAMERA_STATES[key]


def _record_violation(state: CameraState, violation_type: str, severity: str, details: str) -> None:
    now = time.monotonic()
    last = state.violations[-1] if state.violations else None
    if last and last["type"] == violation_type and now - last["monotonic"] < 8:
        return
    state.violations.append(
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "type": violation_type,
            "severity": severity,
            "details": details,
            "monotonic": now,
        }
    )


def _process_frame(frame: av.VideoFrame, state: CameraState) -> av.VideoFrame:
    try:
        image = frame.to_ndarray(format="bgr24")
        result = _MONITOR.analyze(image)
        now = time.monotonic()

        with state.lock:
            face_missing_seconds = 0.0
            if not result.face_visible:
                if state.face_missing_started_at is None:
                    state.face_missing_started_at = now
                face_missing_seconds = now - state.face_missing_started_at
            else:
                state.face_missing_started_at = None
                state.alert_active = False
                state.alert_recorded = False

            if face_missing_seconds > 5:
                state.alert_active = True
                if not state.alert_recorded:
                    _record_violation(
                        state,
                        "face_missing",
                        "high",
                        f"Face not detected for {face_missing_seconds:.1f} seconds",
                    )
                    state.alert_recorded = True

            for violation in result.violations:
                if violation != "face_missing":
                    _record_violation(state, violation, "medium", f"Detected {violation.replace('_', ' ')}")

            payload = asdict(result)
            payload["face_missing_seconds"] = round(face_missing_seconds, 1)
            payload["alert_active"] = state.alert_active
            payload["updated_at"] = datetime.now().strftime("%H:%M:%S")
            payload["frame_received"] = True
            state.latest_result = payload

        annotated = _MONITOR.annotate(image, result)
        return av.VideoFrame.from_ndarray(annotated, format="bgr24")
    except Exception:
        with state.lock:
            state.latest_result = {
                "camera_error": True,
                "updated_at": datetime.now().strftime("%H:%M:%S"),
                "monitoring_score": 0,
            }
        return frame


def render_webrtc_camera(key: str, camera_active: bool = True):
    if not camera_active:
        return SimpleNamespace(video_processor=None, context=None)

    state = _get_camera_state(key)

    def video_frame_callback(frame: av.VideoFrame) -> av.VideoFrame:
        return _process_frame(frame, state)

    context = webrtc_streamer(
        key=key,
        mode=WebRtcMode.SENDONLY,
        rtc_configuration=RTC_CONFIGURATION,
        media_stream_constraints=CAMERA_CONSTRAINTS,
        video_frame_callback=video_frame_callback,
        async_processing=True,
        sendback_video=False,
        sendback_audio=False,
        video_receiver_size=4,
        video_html_attrs={
            "autoPlay": True,
            "controls": True,
            "muted": True,
            "playsInline": True,
            "style": {"width": "100%"},
        },
    )
    return CameraContext(context, state)
