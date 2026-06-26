import logging

import pyttsx3
import speech_recognition as sr


VOICE_NOT_CLEAR = "VOICE_NOT_CLEAR"
TIMEOUT_ERROR = "TIMEOUT_ERROR"
INTERNET_ERROR = "INTERNET_ERROR"
MIC_ERROR = "MIC_ERROR"
VOICE_OK = "VOICE_OK"

logger = logging.getLogger(__name__)


def speak_text(text: str) -> str:
    """Speak text aloud using the local pyttsx3 engine."""
    if not text or not text.strip():
        return VOICE_NOT_CLEAR
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 165)
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
        return VOICE_OK
    except Exception as exc:
        logger.exception("Text-to-speech failed: %s", exc)
        return MIC_ERROR


def listen_answer() -> str:
    """Capture an answer from the system microphone and convert it to text."""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
            audio = recognizer.listen(source, timeout=15, phrase_time_limit=60)
    except sr.WaitTimeoutError:
        return TIMEOUT_ERROR
    except Exception as exc:
        logger.exception("Microphone capture failed: %s", exc)
        return MIC_ERROR

    try:
        transcript = recognizer.recognize_google(audio, language="en-IN")
        return transcript.strip() if transcript.strip() else VOICE_NOT_CLEAR
    except sr.UnknownValueError:
        return VOICE_NOT_CLEAR
    except sr.RequestError:
        return INTERNET_ERROR
    except Exception as exc:
        logger.exception("Speech recognition failed: %s", exc)
        return VOICE_NOT_CLEAR
