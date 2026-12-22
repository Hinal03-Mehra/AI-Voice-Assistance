
import sounddevice as sd
import numpy as np
import time

def audio_callback(indata, frames, time_info, status):
    volume = np.sqrt(np.mean(indata ** 2))
    print(f"Microphone level: {volume:.4f}")

print("Speak something for 10 seconds...")

with sd.InputStream(
    channels=1,
    samplerate=16000,
    callback=audio_callback
):
    time.sleep(10)

print("Test completed!")
