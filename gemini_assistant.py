"""
Gemini Voice Assistant
Voice -> Text -> Gemini -> Text -> Voice

Python 3.11 (Windows)
"""

from google import genai
import os
from google import genai

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in environment variables")

import speech_recognition as sr
import pyttsx3
import time

# =========================
# Gemini Configuration
# =========================
MODEL_NAME = "models/gemini-flash-latest"

client = genai.Client(api_key=API_KEY)

# =========================
# Text-to-Speech (Windows Safe)
# =========================
engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")

# Select first available voice
engine.setProperty("voice", voices[0].id)
engine.setProperty("rate", 165)
engine.setProperty("volume", 1.0)

def speak(text: str):
    """Speak short text safely"""
    if not text:
        return
    engine.say(text)
    engine.runAndWait()

def speak_long_text(text: str):
    """
    Safely speak long Gemini responses.
    Splits text into short chunks to avoid silent failures.
    """
    if not text:
        return

    # Clean markdown / special chars
    cleaned = (
        text.replace("*", "")
            .replace("#", "")
            .replace("•", "")
            .replace("\n", " ")
            .strip()
    )

    # Split into manageable sentences
    sentences = cleaned.split(". ")

    for sentence in sentences:
        sentence = sentence.strip()
        if sentence:
            engine.say(sentence)
            engine.runAndWait()
            time.sleep(0.15)

# =========================
# Speech Recognition
# =========================
recognizer = sr.Recognizer()

def listen() -> str:
    """Listen from microphone and return recognized text"""
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text
    except sr.UnknownValueError:
        speak("Sorry, I did not understand that.")
        return ""
    except sr.RequestError:
        speak("Speech service is unavailable.")
        return ""

# =========================
# Gemini Query
# =========================
def ask_gemini(question: str) -> str:
    """Send user query to Gemini and return text response"""
    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=question
        )
        return response.text
    except Exception as e:
        print("Gemini Error:", e)
        return "I am having trouble connecting to the AI service right now."

# =========================
# Main Application Loop
# =========================
def main():
    speak(
        "Gemini voice assistant started. "
        "You can ask any question. Say exit to stop."
    )

    while True:
        user_input = listen()

        if not user_input:
            continue

        if user_input.lower() in ["exit", "quit", "stop", "goodbye"]:
            speak("Goodbye!")
            break

        # Get AI response
        answer = ask_gemini(user_input)

        # Always print response
        print("Assistant:", answer)

        # Speak response safely
        speak_long_text(answer)

        # Text-only follow-up (NO voice)
        print(
            "\n---\n"
            "The answer is displayed above. "
            "You can go through it and ask another question.\n"
        )

# =========================
# Entry Point
# =========================
if __name__ == "__main__":
    main()
