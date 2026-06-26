from dataclasses import dataclass
import os
from pathlib import Path

import cv2
import numpy as np


@dataclass
class MonitoringResult:
    face_visible: bool
    face_count: int
    camera_focus: bool
    looking_away: bool
    multiple_persons: bool
    mobile_detected: bool
    book_notes_detected: bool
    camera_blocked: bool
    monitoring_score: float
    violations: list[str]
    focus_score: float
    brightness_score: float


class FrameMonitor:
    def __init__(self) -> None:
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
        self.object_detector = None
        model_path = os.getenv("YOLO_MODEL_PATH")
        if model_path and Path(model_path).exists():
            try:
                from ultralytics import YOLO

                self.object_detector = YOLO(model_path)
            except Exception:
                self.object_detector = None

    def analyze(self, frame: np.ndarray) -> MonitoringResult:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)
        face_count = len(faces)
        violations: list[str] = []
        focus_score = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        brightness_score = float(np.mean(gray))
        camera_focus = focus_score >= 70
        camera_blocked = brightness_score < 20 or brightness_score > 245 or float(np.std(gray)) < 8

        if not camera_focus:
            violations.append("camera_focus_low")
        if camera_blocked:
            violations.append("camera_blocked")

        if face_count == 0:
            violations.append("face_missing")
        if face_count > 1:
            violations.append("multiple_persons")

        face_visible = face_count == 1
        looking_away = False
        if face_visible:
            x, y, w, h = faces[0]
            frame_center = frame.shape[1] / 2
            face_center = x + w / 2
            looking_away = abs(face_center - frame_center) > frame.shape[1] * 0.22
            if looking_away:
                violations.append("looking_away")

        mobile_detected, book_notes_detected = self._detect_restricted_objects(frame)
        if mobile_detected:
            violations.append("mobile_phone")
        if book_notes_detected:
            violations.append("books_notes")

        score = 100 - len(set(violations)) * 14
        return MonitoringResult(
            face_visible=face_visible,
            face_count=face_count,
            camera_focus=camera_focus,
            looking_away=looking_away,
            multiple_persons=face_count > 1,
            mobile_detected=mobile_detected,
            book_notes_detected=book_notes_detected,
            camera_blocked=camera_blocked,
            monitoring_score=max(0, score),
            violations=sorted(set(violations)),
            focus_score=round(focus_score, 2),
            brightness_score=round(brightness_score, 2),
        )

    def annotate(self, frame: np.ndarray, result: MonitoringResult) -> np.ndarray:
        output = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 5)
        color = (34, 197, 94) if result.face_visible else (239, 68, 68)
        for x, y, w, h in faces:
            cv2.rectangle(output, (x, y), (x + w, y + h), color, 2)
            cv2.putText(output, "Face", (x, max(24, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.65, color, 2)
        status = f"Monitoring {result.monitoring_score:.0f} | Faces {result.face_count}"
        cv2.rectangle(output, (16, 16), (430, 58), (11, 17, 32), -1)
        cv2.putText(output, status, (28, 44), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2)
        if result.violations:
            warning = ", ".join(result.violations[:3])
            cv2.rectangle(output, (16, 66), (600, 108), (12, 20, 40), -1)
            cv2.putText(output, warning, (28, 94), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 165, 255), 2)
        return output

    def _detect_restricted_objects(self, frame: np.ndarray) -> tuple[bool, bool]:
        if self.object_detector is None:
            return False, False
        mobile_detected = False
        book_notes_detected = False
        results = self.object_detector.predict(frame, verbose=False, conf=0.35)
        for result in results:
            names = result.names
            for box in result.boxes:
                label = names[int(box.cls[0])].lower()
                if label in {"cell phone", "mobile phone", "phone"}:
                    mobile_detected = True
                if label in {"book", "notebook", "paper"}:
                    book_notes_detected = True
        return mobile_detected, book_notes_detected
