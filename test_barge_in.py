
import sounddevice as sd
import numpy as np
import pyttsx3
import speech_recognition as sr
import threading
import time

VOICE_THRESHOLD = 0.0015
VOICE_FRAMES_REQUIRED = 3

interrupt_event = threading.Event()
voice_frames = 0

recognizer = sr.Recognizer()


def audio_callback(indata, frames, time_info, status):
    global voice_frames

    volume = np.sqrt(np.mean(indata ** 2))

    if volume > VOICE_THRESHOLD:
        voice_frames += 1
    else:
        voice_frames = 0

    if voice_frames >= VOICE_FRAMES_REQUIRED and not interrupt_event.is_set():
        print("\nMIC DETECTED YOUR VOICE!")
        interrupt_event.set()


def speak_with_interrupt(text):
    global voice_frames

    engine = pyttsx3.init()
    print("TTS Driver:", engine.proxy._driver.__class__.__name__)
    interrupt_event.clear()
    voice_frames = 0

    print("Assistant is speaking...")
    engine.startLoop(False)
    engine.say(text)

    with sd.InputStream(
        channels=1,
        samplerate=16000,
        blocksize=256,
        callback=audio_callback
    ):
        while engine.isBusy():
            engine.iterate()

            if interrupt_event.is_set():
                print("Voice detected! Stopping assistant...")
                engine.stop()
                break

            time.sleep(0.01)

    engine.endLoop()


long_text = (
    "Hello! I am your AI voice assistant. "
    "I am testing the interruption feature. "
    "You can interrupt me whenever you want."
)

speak_with_interrupt(long_text)

if interrupt_event.is_set():
    print("\nNow listening for your command...")

    try:
        with sr.Microphone() as source:
            audio = recognizer.listen(
                source,
                timeout=5,
                phrase_time_limit=8
            )

        user_text = recognizer.recognize_google(audio)
        print("You said:", user_text)

    except sr.WaitTimeoutError:
        print("No speech detected.")

    except sr.UnknownValueError:
        print("Sorry, I couldn't understand.")

    except sr.RequestError as e:
        print("Speech recognition error:", e)

print("\nTest completed!")
