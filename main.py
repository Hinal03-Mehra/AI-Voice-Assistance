
import os
import asyncio
import threading
import time
from collections import deque

import numpy as np
import sounddevice as sd
import soundfile as sf
import edge_tts
import speech_recognition as sr

from dotenv import load_dotenv
from google import genai


# Gemini setup
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found!")

client = genai.Client(api_key=api_key)
MODEL = "gemini-3.5-flash-lite"

# Store conversation history
conversation_history = []

# Audio settings
VOICE_THRESHOLD = 0.006
VOICE_FRAMES_REQUIRED = 8
SILENCE_FRAMES_REQUIRED = 20

SAMPLE_RATE = 16000

recognizer = sr.Recognizer()

interrupt_event = threading.Event()
speech_finished = threading.Event()

voice_frames = 0
silence_frames = 0

pre_buffer = deque(maxlen=8)
captured_audio = []


def audio_callback(indata, frames, time_info, status):
    global voice_frames, silence_frames

    chunk = indata.copy()
    volume = np.sqrt(np.mean(chunk ** 2))

    was_interrupted = interrupt_event.is_set()

    if not was_interrupted:
        pre_buffer.append(chunk)

        if volume > VOICE_THRESHOLD:
            voice_frames += 1
        else:
            voice_frames = 0

        if voice_frames >= VOICE_FRAMES_REQUIRED:
            interrupt_event.set()
            captured_audio.extend(pre_buffer)
            print("\nVoice detected! Stopping assistant!")

    else:
        captured_audio.append(chunk)

        if volume < VOICE_THRESHOLD:
            silence_frames += 1
        else:
            silence_frames = 0

        if silence_frames >= SILENCE_FRAMES_REQUIRED:
            speech_finished.set()


async def generate_speech(text):
    communicate = edge_tts.Communicate(
        text,
        "en-US-AriaNeural"
    )
    await communicate.save("assistant_speech.mp3")


def speak(text):
    global voice_frames, silence_frames

    if not text:
        return None

    print("\nAssistant:", text)

    asyncio.run(generate_speech(text))

    data, samplerate = sf.read(
        "assistant_speech.mp3",
        dtype="float32"
    )

    if data.ndim == 1:
        channels = 1
    else:
        channels = data.shape[1]

    interrupt_event.clear()
    speech_finished.clear()

    voice_frames = 0
    silence_frames = 0

    pre_buffer.clear()
    captured_audio.clear()

    print("Assistant is speaking. You can interrupt me!")

    with sd.InputStream(
        channels=1,
        samplerate=SAMPLE_RATE,
        blocksize=1024,
        callback=audio_callback
    ):

        with sd.OutputStream(
            channels=channels,
            samplerate=samplerate
        ) as output_stream:

            chunk_size = 1024

            for start in range(0, len(data), chunk_size):

                if interrupt_event.is_set():
                    output_stream.stop()
                    break

                audio_chunk = data[start:start + chunk_size]
                output_stream.write(audio_chunk)

        if interrupt_event.is_set():
            speech_finished.wait(timeout=10)

    if interrupt_event.is_set():

        if not captured_audio:
            return None

        audio_array = np.concatenate(
            captured_audio,
            axis=0
        )

        audio_array = np.clip(
            audio_array, -1, 1
        )

        audio_bytes = (
            audio_array * 32767
        ).astype(np.int16).tobytes()

        audio_data = sr.AudioData(
            audio_bytes,
            SAMPLE_RATE,
            2
        )

        try:
            command = recognizer.recognize_google(audio_data)
            print("You:", command)
            return command

        except sr.UnknownValueError:
            print("Sorry, I couldn't understand your speech.")
            return None

        except sr.RequestError as error:
            print("Recognition error:", error)
            return None

    return None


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
            return None

    try:
        command = recognizer.recognize_google(audio)
        print("You:", command)
        return command

    except sr.UnknownValueError:
        print("Sorry, I couldn't understand.")
        return None

    except sr.RequestError as error:
        print("Recognition error:", error)
        return None




def ask_gemini(prompt):
    global conversation_history

    conversation_history.append({
        "role": "user",
        "parts": [{"text": prompt}]
    })

    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=conversation_history
        )

        answer = response.text

        conversation_history.append({
            "role": "model",
            "parts": [{"text": answer}]
        })

        return answer

    except Exception as error:
        print("Gemini API Error:", error)

        conversation_history.pop()

        return "Sorry, I am unable to respond right now. Please try again."



# Main assistant loop
speak("Hello! I am your AI voice assistant. How can I help you?")

while True:

    user_input = listen()

    if user_input is None:
        continue

    if user_input.lower().strip() in [
        "exit", "quit", "stop", "goodbye"
    ]:
        speak("Goodbye! Have a nice day.")
        break

    try:
        response = ask_gemini(user_input)

        interrupted_command = speak(response)

        if interrupted_command:
            user_input = interrupted_command

            if user_input.lower().strip() in [
                "exit", "quit", "stop", "goodbye"
            ]:
                speak("Goodbye!")
                break

            response = ask_gemini(user_input)
            speak(response)

    except Exception as error:
        print("Error:", error)
