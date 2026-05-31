# streaming_transcriber.py — Google Streaming STT (Compatible & Stable)

import queue
import threading
import time
import sys
from pathlib import Path

from google.cloud import speech
from google.oauth2 import service_account


# ======================================================
# PyInstaller-safe resource loader
# ======================================================
def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / relative_path
    return Path(__file__).parent / relative_path


class StreamingTranscriber:
    def __init__(self, on_final_text, language_code="en-US"):
        # 🔐 Load Google STT Service Account (stt.json)
        creds_path = resource_path("gen-lang-client-0024685991-8999c8a1267e.json")
        credentials = service_account.Credentials.from_service_account_file(
            creds_path
        )

        self.client = speech.SpeechClient(credentials=credentials)

        self.audio_queue = queue.Queue()
        self.running = False
        self.on_final_text = on_final_text
        self.last_interim = ""
        self.language_code = language_code

    # ---------- Audio input ----------
    def push_audio(self, chunk: bytes):
        if self.running:
            self.audio_queue.put(chunk)

    def _audio_generator(self):
        while self.running:
            chunk = self.audio_queue.get()
            if chunk is None:
                return
            yield speech.StreamingRecognizeRequest(audio_content=chunk)

    # ---------- Streaming control ----------
    def start(self):
        self.running = True
        threading.Thread(target=self._run, daemon=True).start()

    def stop(self):
        self.running = False
        self.audio_queue.put(None)

    # ---------- Streaming loop ----------
    def _run(self):
        config = speech.RecognitionConfig(
            encoding=speech.RecognitionConfig.AudioEncoding.LINEAR16,
            sample_rate_hertz=16000,
            language_code=self.language_code,
            enable_automatic_punctuation=True,
            model="latest_short",
            use_enhanced=False,
        )

        streaming_config = speech.StreamingRecognitionConfig(
            config=config,
            interim_results=True,
            single_utterance=False,
        )

        while self.running:
            requests = self._audio_generator()

            try:
                responses = self.client.streaming_recognize(
                    streaming_config,
                    requests
                )

                for response in responses:
                    for result in response.results:
                        if not result.alternatives:
                            continue

                        text = result.alternatives[0].transcript.strip()

                        if self._looks_like_music(text):
                            continue

                        if result.is_final:
                            self.last_interim = ""
                            self.on_final_text(text)
                        else:
                            self.last_interim = text

            except Exception as e:
                print("⚠️ Streaming reset:", e)
                time.sleep(0.5)

    # ---------- Filters ----------
    def _looks_like_music(self, text: str) -> bool:
        words = text.lower().split()

        if len(words) < 4:
            return True

        if len(set(words)) <= 2:
            return True

        return False