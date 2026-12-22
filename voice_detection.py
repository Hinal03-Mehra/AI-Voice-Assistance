
# import sounddevice as sd
# import numpy as np
# import time

# VOICE_THRESHOLD = 0.01
# VOICE_FRAMES_REQUIRED = 5

# voice_frames = 0

# def audio_callback(indata, frames, time_info, status):
#     global voice_frames

#     volume = np.sqrt(np.mean(indata ** 2))

#     if volume > VOICE_THRESHOLD:
#         voice_frames += 1
#     else:
#         voice_frames = 0

#     if voice_frames >= VOICE_FRAMES_REQUIRED:
#         print("Voice detected!")
#         voice_frames = 0

# print("Speak to test for 10 seconds.")

# with sd.InputStream(
#     channels=1,
#     samplerate=16000,
#     callback=audio_callback
# ):
#     time.sleep(10)

# print("Test completed!")




import sounddevice as sd
import numpy as np
import time

VOICE_THRESHOLD = 0.0015
VOICE_FRAMES_REQUIRED = 5
SILENCE_FRAMES_REQUIRED = 15

voice_frames = 0
silence_frames = 0
voice_detected = False

def audio_callback(indata, frames, time_info, status):
    global voice_frames, silence_frames, voice_detected

    volume = np.sqrt(np.mean(indata ** 2))

    if volume > VOICE_THRESHOLD:
        voice_frames += 1
        silence_frames = 0
    else:
        silence_frames += 1
        voice_frames = 0

    if voice_frames >= VOICE_FRAMES_REQUIRED and not voice_detected:
        print("Voice detected!")
        voice_detected = True

    if silence_frames >= SILENCE_FRAMES_REQUIRED:
        voice_detected = False

print("Speak occasionally for 10 seconds.")

with sd.InputStream(
    channels=1,
    samplerate=16000,
    callback=audio_callback
):
    time.sleep(10)

print("Test completed!")
