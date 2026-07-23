"""Speech-to-text and text-to-speech helpers for the compiler GUI."""

import re
import threading
import wave
import tempfile
import os

# ---------------------------------------------------------------------------
# Voice → Code keyword map
# ---------------------------------------------------------------------------
VOICE_CODE_MAP = {
    "semicolon": ";",
    "semi colon": ";",
    "double equals": "==",
    "double equal": "==",
    "not equal": "!=",
    "greater than or equal": ">=",
    "less than or equal": "<=",
    "greater than": ">",
    "less than": "<",
    "equals": "=",
    "equal": "=",
    "equal sign": "=",
    "plus": "+",
    "minus": "-",
    "times": "*",
    "multiply": "*",
    "star": "*",
    "divide": "/",
    "slash": "/",
    "open paren": "(",
    "open parenthesis": "(",
    "left paren": "(",
    "close paren": ")",
    "close parenthesis": ")",
    "right paren": ")",
    "open brace": "{",
    "open bracket": "{",
    "left brace": "{",
    "close brace": "}",
    "close bracket": "}",
    "right brace": "}",
    "comma": ",",
    "new line": "\n",
    "newline": "\n",
    "next line": "\n",
    "define function": "fn",
    "function": "fn",
    "def": "fn",
    "fn": "fn",
    "let": "let",
    "print": "print",
    "if": "if",
    "else": "else",
    "while": "while",
}


def apply_voice_code_mapping(text: str) -> str:
    """Convert spoken coding phrases into code symbols."""
    result = text.lower().strip()
    for phrase, token in sorted(VOICE_CODE_MAP.items(), key=lambda x: -len(x[0])):
        result = result.replace(phrase, token)
    return result


# ---------------------------------------------------------------------------
# Availability checks
# ---------------------------------------------------------------------------

def speech_to_text_available() -> bool:
    try:
        import sounddevice  # noqa: F401
        import scipy  # noqa: F401
        import speech_recognition  # noqa: F401
        return True
    except ImportError:
        return False


def text_to_speech_available() -> bool:
    try:
        import pyttsx3  # noqa: F401
        return True
    except ImportError:
        return False


# ---------------------------------------------------------------------------
# Recording  (sounddevice + scipy — no PyAudio needed)
# ---------------------------------------------------------------------------

def record_audio(duration: int = 5, sample_rate: int = 16000) -> str:
    """
    Record `duration` seconds from the default microphone.
    Saves to a temp WAV file and returns its path.
    Requires: pip install sounddevice scipy
    """
    import sounddevice as sd
    from scipy.io.wavfile import write as wav_write
    import numpy as np

    audio = sd.rec(
        int(duration * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
    )
    sd.wait()  # block until recording done

    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    tmp.close()
    wav_write(tmp.name, sample_rate, audio)
    return tmp.name


def transcribe_wav(wav_path: str) -> str:
    """
    Send a WAV file to Google Speech Recognition and return the transcript.
    Requires internet connection.
    """
    import speech_recognition as sr

    recognizer = sr.Recognizer()
    with sr.AudioFile(wav_path) as source:
        audio = recognizer.record(source)
    return recognizer.recognize_google(audio)


def listen_from_microphone(duration: int = 5) -> str:
    """
    Record `duration` seconds, then transcribe via Google STT.
    Returns raw recognized text.
    """
    wav_path = record_audio(duration=duration)
    try:
        return transcribe_wav(wav_path)
    finally:
        try:
            os.remove(wav_path)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# Text-to-speech
# ---------------------------------------------------------------------------

def speak_text(text: str, rate: int = 165) -> None:
    """Speak text aloud using the system TTS engine (offline, pyttsx3)."""
    import pyttsx3

    engine = pyttsx3.init()
    engine.setProperty("rate", rate)
    clean = text.strip()
    if clean:
        engine.say(clean)
        engine.runAndWait()


# ---------------------------------------------------------------------------
# Threading helper
# ---------------------------------------------------------------------------

def run_in_thread(target, on_done=None, on_error=None) -> None:
    """Run a blocking call on a daemon thread; fire callbacks on completion."""

    def _wrapper():
        try:
            result = target()
            if on_done:
                on_done(result)
        except Exception as exc:
            if on_error:
                on_error(exc)

    threading.Thread(target=_wrapper, daemon=True).start()
