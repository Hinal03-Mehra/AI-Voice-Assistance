
import os
import speech_recognition as sr
import pyttsx3

from dotenv import load_dotenv
from google import genai

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

# Initialize Gemini
client = genai.Client(api_key=api_key)

# Initialize speech recognition
recognizer = sr.Recognizer()
recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True
recognizer.pause_threshold = 0.8
recognizer.non_speaking_duration = 0.5

with sr.Microphone() as source:
    print("Calibrating microphone... Please stay quiet.")
    recognizer.adjust_for_ambient_noise(source, duration=1)
    print("Microphone ready!")

# Initialize text-to-speech
engine = pyttsx3.init()


def speak(text):
    global engine

    print("\nAssistant:", text)

    if text:
        engine.stop()
        engine = pyttsx3.init()
        engine.say(text)
        engine.runAndWait()


def listen():
    with sr.Microphone() as source:
        print("\nListening...")

        try:
            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=15
            )

        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text

    except sr.UnknownValueError:
        print("Sorry, I couldn't understand.")
        return None

    except sr.RequestError as e:
        print("Speech recognition error:", e)
        return None


def ask_gemini(prompt):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# Main assistant loop
speak("Hello! I am your AI voice assistant. How can I help you?")
# speak("This is a second speaking test.")

while True:
    user_input = listen()

    if user_input is None:
        continue

    if user_input.lower() in ["exit", "quit", "stop", "goodbye"]:
        speak("Goodbye! Have a nice day.")
        break

    try:
        response = ask_gemini(user_input)
        speak(response)

    except Exception as e:
        print("Error:", e)
        speak("Sorry, something went wrong.")
