
import asyncio
import edge_tts
import sounddevice as sd
import soundfile as sf

async def main():
    text = (
        "Hello! I am testing my new speech system. "
        "This system will allow you to interrupt me while I am speaking."
    )

    communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
    await communicate.save("test_speech.mp3")

    print("Speech generated successfully!")

asyncio.run(main())

data, samplerate = sf.read("test_speech.mp3", dtype="float32")

print("Playing speech...")
sd.play(data, samplerate)
sd.wait()

print("Test completed!")
