import sounddevice as sd
import vosk, sys, json, queue
import pyttsx3
import os


class VoiceSupport:
    
    def __init__(self, model_path=None, device=None):
        # If user doesn't pass, try to find a model in package models/
        if model_path is None:
            candidate = os.path.join(os.path.dirname(__file__), 'models')
            # pick first folder inside candidate if exists
            if os.path.isdir(candidate):
                subs = [os.path.join(candidate, d) for d in os.listdir(candidate) if os.path.isdir(os.path.join(candidate, d))]
                model_path = subs[0] if subs else None

        if model_path is None:
            raise RuntimeError("Vosk model path not provided and no default model found in ChaiScript/models")

        self.model = vosk.Model(model_path)
        self.recognizer = vosk.KaldiRecognizer(self.model, 16000)
        self.q = queue.Queue()
        self.tts = pyttsx3.init()
        self.device = device

    def _callback(self, indata, frames, time, status):
        if status:
            print(f"⚠️ Audio status: {status}", file=sys.stderr)
        self.q.put(bytes(indata))

    def listen(self, prompt=""):
        try:
            with sd.RawInputStream(
                samplerate=16000,
                blocksize=8000,
                dtype='int16',
                channels=1,
                callback=self._callback,
                device=self.device  # <--- use the device index here!
            ):
                if prompt:
                    print(prompt)
                print("🎤 Listening... (say 'exit' or 'quit' to quit)")
                while True:
                    data = self.q.get()
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        text = result.get("text", "").strip()
                        if text:
                            print(f"👂 Heard: {text}")
                            return text
        except Exception as e:
            print(f"Voice input error: {e}")
            raise

    def speak(self, text):
        print(f"🖥️ Output: {text}")
        self.tts.say(text)
        self.tts.runAndWait()
