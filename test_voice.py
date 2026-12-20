import pyttsx3

engine = pyttsx3.init()

print("Starting voice test...")

engine.say("Hello, this is the first test.")
engine.runAndWait()

print("First test completed.")

engine.say("Hello, this is the second test.")
engine.runAndWait()

print("Second test completed.")