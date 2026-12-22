
import pyttsx3
import time

engine = pyttsx3.init()

print("Starting speech...")

engine.startLoop(False)

engine.say(
    "This is a long sentence. "
    "I am testing whether the assistant can stop speaking immediately."
)

start_time = time.time()
stopped = False

while engine.isBusy():
    engine.iterate()

    if time.time() - start_time >= 3 and not stopped:
        print("Sending STOP command...")
        engine.stop()
        stopped = True

    time.sleep(0.01)

engine.endLoop()

print("Speech test completed!")
