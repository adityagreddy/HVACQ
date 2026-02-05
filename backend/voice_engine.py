"""
Voice Engine for Queriosity
Handles speech-to-text (STT) and provides text for browser-side text-to-speech (TTS).
"""

from typing import Optional, Callable
from enum import Enum
import os
import time


class VoiceStyle(Enum):
    MENTOR = "mentor"
    COACH = "coach"
    CALM = "calm"

class VoiceEngine:
    """Legacy compatibility class."""
    def __init__(self, *args, **kwargs):
        pass
    def speak_async(self, text: str):
        pass


def listen_now(timeout: int = 10, phrase_limit: int = 30) -> Optional[str]:
    """
    Listen for voice input with enhanced sensitivity and noise handling.
    """
    try:
        import speech_recognition as sr

        recognizer = sr.Recognizer()

        # Premium sensitivity settings
        recognizer.energy_threshold = 250 # Back to stable baseline
        recognizer.dynamic_energy_threshold = True
        recognizer.dynamic_energy_adjustment_damping = 0.1
        recognizer.dynamic_energy_ratio = 1.3
        recognizer.pause_threshold = 4.0  # Stable pause duration
        recognizer.non_speaking_duration = 0.8

        with sr.Microphone() as source:
            # Better ambient noise adjustment
            recognizer.adjust_for_ambient_noise(source, duration=1.0)
            
            # Listen for speech
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_limit
            )

        # Recognize using Google Speech Recognition
        text = recognizer.recognize_google(audio)
        return text

    except Exception as e:
        error_name = type(e).__name__
        if "UnknownValueError" in error_name:
            return None  # No speech detected
        elif "WaitTimeoutError" in error_name:
            return None  # Timeout
        else:
            print(f"STT Error: {e}")
            return None
