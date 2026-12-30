import sounddevice as sd
import numpy as np
import wave
import time

rate = 16000

print("\n=== BUJJI MICROPHONE DIAGNOSTIC ===")

print("Microphone:", sd.query_devices(kind="input")["name"])

print("\nRemain silent for 3 seconds.")

noise = sd.rec(
    rate * 3,
    samplerate=rate,
    channels=1,
    dtype="int16"
)

sd.wait()

noise_rms = np.sqrt(
    np.mean(noise.astype(np.float32) ** 2)
)

print("Background noise RMS:", round(float(noise_rms), 2))

print("\nGet ready to speak...")
time.sleep(2)

print("Say: Hey Bujji, who created you?")

audio = sd.rec(
    rate * 6,
    samplerate=rate,
    channels=1,
    dtype="int16"
)

sd.wait()

samples = audio.astype(np.float32)

print("\n=== AUDIO QUALITY ===")

print("Speech RMS:", round(float(
    np.sqrt(np.mean(samples ** 2))
), 2))

print("Peak amplitude:", float(np.max(np.abs(samples))))

print("Clipping percentage:", round(float(
    np.mean(np.abs(samples) >= 32760) * 100
), 2))

with wave.open("microphone_test.wav", "wb") as file:

    file.setnchannels(1)
    file.setsampwidth(2)
    file.setframerate(rate)
    file.writeframes(audio.tobytes())

print("\nPlaying your recorded voice...")

sd.play(audio, rate)
sd.wait()

print("\nMicrophone diagnostic completed.")
