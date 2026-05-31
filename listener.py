# listener.py — stable streaming listener
import pyaudiowpatch as pyaudio
import threading
import time

CHUNK = 512          # 🔥 smaller chunk = faster streaming
RATE = 16000
CHANNELS = 1
FORMAT = pyaudio.paInt16


class SystemAudioListener:
    def __init__(self):
        self.p = pyaudio.PyAudio()
        self.device_index = None

        for i in range(self.p.get_device_count()):
            dev = self.p.get_device_info_by_index(i)
            if "cable output" in dev["name"].lower() and dev["maxInputChannels"] > 0:
                self.device_index = i
                print("✅ Using device:", dev["name"])
                break

        if self.device_index is None:
            raise RuntimeError("VB-Audio Virtual Cable not found.")

    def stream(self, callback, stop_event: threading.Event):
        stream = self.p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=RATE,
            input=True,
            input_device_index=self.device_index,
            frames_per_buffer=CHUNK,
        )

        try:
            while not stop_event.is_set():
                data = stream.read(CHUNK, exception_on_overflow=False)
                callback(data)
                time.sleep(0.01)  # 🔥 ensures real-time pacing
        finally:
            stream.stop_stream()
            stream.close()