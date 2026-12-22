
import asyncio
import edge_tts
import sounddevice as sd
import soundfile as sf
import numpy as np
import threading
import time

VOICE_THRESHOLD = 0.006
VOICE_FRAMES_REQUIRED = 8

interrupt_event = threading.Event()
playback_done = threading.Event()
voice_frames = 0


def audio_callback(indata, frames, time_info, status):
    global voice_frames

    volume = np.sqrt(np.mean(indata ** 2))

    if volume > VOICE_THRESHOLD:
        voice_frames += 1
    else:
        voice_frames = 0

    if voice_frames >= VOICE_FRAMES_REQUIRED:
        interrupt_event.set()


async def generate_speech():
    text = (
        "Hello! I am testing immediate interruption. "
        "You can start speaking at any time. "
        "I should stop speaking immediately when I detect your voice."
    )

    communicate = edge_tts.Communicate(
        text, "en-US-AriaNeural"
    )

    await communicate.save("barge_in_test.mp3")


asyncio.run(generate_speech())

data, samplerate = sf.read(
    "barge_in_test.mp3",
    dtype="float32"
)


def play_audio():
    try:
        sd.play(data, samplerate)
        sd.wait()
    finally:
        playback_done.set()


print("Assistant is ready. Listen and interrupt me!")

with sd.InputStream(
    channels=1,
    samplerate=16000,
    blocksize=1024,
    callback=audio_callback
):
    playback_thread = threading.Thread(target=play_audio)
    playback_thread.start()

    while not playback_done.is_set():

        if interrupt_event.is_set():
            print("\nVOICE DETECTED! Stopping assistant immediately!")
            sd.stop()
            break

        time.sleep(0.01)

    playback_thread.join()

print("Test completed!")
