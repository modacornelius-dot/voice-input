import os
import json
import uuid
import math
import struct
import tempfile
import urllib.request
import urllib.parse
import urllib.error
import ctypes

WHISPER_SILENCE_HALLUCINATIONS = {
    "thank you.",
    "thank you",
    "thank you!",
    "thank you very much.",
    "thanks for watching.",
    "thanks for watching!",
    "thanks for watching",
    "thanks for listening.",
    "thanks for listening",
    "terima kasih.",
    "terima kasih",
    "terima kasih sudah menonton.",
    "terima kasih telah menonton.",
    "subtitles by",
    "subtitles by the amara.org community",
    "you",
    "bye.",
    "bye"
}


class SpeechRecognizer:
    GROQ_API_URL = "https://api.groq.com/openai/v1/audio/transcriptions"

    def __init__(self):
        self._winmm = ctypes.windll.winmm
        self.current_wav_path = None
        self.is_recording = False

    def start(self):
        unique_id = str(uuid.uuid4())
        self.current_wav_path = os.path.join(tempfile.gettempdir(), f"nvda_voice_{unique_id}.wav")

        self._winmm.mciSendStringW("close recsound", None, 0, 0)
        err = self._winmm.mciSendStringW("open new type waveaudio alias recsound", None, 0, 0)
        if err:
            raise RuntimeError("Failed to open recording device.")

        err = self._winmm.mciSendStringW(
            "set recsound time format ms bitspersample 16 channels 1 samplespersec 16000 bytespersec 32000 alignment 2",
            None, 0, 0
        )
        if err:
            self._winmm.mciSendStringW("close recsound", None, 0, 0)
            raise RuntimeError("Failed to set audio format.")

        err = self._winmm.mciSendStringW("record recsound", None, 0, 0)
        if err:
            self._winmm.mciSendStringW("close recsound", None, 0, 0)
            raise RuntimeError("Failed to start recording.")

        self.is_recording = True

    def stop(self):
        self.is_recording = False
        wav_path = self.current_wav_path
        self.current_wav_path = None

        if wav_path:
            self._winmm.mciSendStringW(f'save recsound "{wav_path}"', None, 0, 0)
        self._winmm.mciSendStringW("close recsound", None, 0, 0)
        return wav_path

    def _calculate_rms(self, pcm_data):
        if len(pcm_data) < 2:
            return 0
        count = len(pcm_data) // 2
        shorts = struct.unpack(f"<{count}h", pcm_data[:count * 2])
        sum_squares = sum(s * s for s in shorts)
        return math.sqrt(sum_squares / count) if count > 0 else 0

    def transcribe(self, wav_path, speech_lang="id-ID", api_key=""):
        if not api_key or not api_key.strip():
            raise ValueError("Groq API key is not configured. Please enter your free API key in Voice Input settings.")

        if not wav_path or not os.path.exists(wav_path):
            raise ValueError("Audio recording file not found.")

        file_size = os.path.getsize(wav_path)
        if file_size < 1000:
            raise ValueError("Recording too short.")

        with open(wav_path, "rb") as f:
            wav_bytes = f.read()

        pcm_bytes = wav_bytes[44:] if len(wav_bytes) > 44 else wav_bytes
        rms = self._calculate_rms(pcm_bytes)
        if rms < 35:
            return ""

        lang_code = speech_lang.split("-")[0].lower() if speech_lang else "id"

        boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
        body = bytearray()

        def add_field(name, value):
            body.extend(f"--{boundary}\r\n".encode("utf-8"))
            body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
            body.extend(f"{value}\r\n".encode("utf-8"))

        add_field("model", "whisper-large-v3")
        add_field("language", lang_code)
        add_field("response_format", "json")
        add_field("temperature", "0.0")

        filename = os.path.basename(wav_path)
        body.extend(f"--{boundary}\r\n".encode("utf-8"))
        body.extend(
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode("utf-8")
        )
        body.extend(b"Content-Type: audio/wav\r\n\r\n")
        body.extend(wav_bytes)
        body.extend(b"\r\n")
        body.extend(f"--{boundary}--\r\n".encode("utf-8"))

        headers = {
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(body)),
            "User-Agent": "NVDA-VoiceInput-Addon/1.0.1"
        }

        req = urllib.request.Request(
            self.GROQ_API_URL,
            data=bytes(body),
            headers=headers,
            method="POST"
        )

        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                response_content = response.read().decode("utf-8")
                data = json.loads(response_content)
                text = data.get("text", "").strip()

                cleaned_check = text.lower().strip(" .!?,;:")
                if cleaned_check in [h.strip(" .!?,;:") for h in WHISPER_SILENCE_HALLUCINATIONS]:
                    if rms < 800:
                        return ""

                return text
        except urllib.error.HTTPError as e:
            error_body = ""
            try:
                error_body = e.read().decode("utf-8")
                err_json = json.loads(error_body)
                err_msg = err_json.get("error", {}).get("message", "")
                if err_msg:
                    raise ValueError(f"Groq API Error: {err_msg}")
            except Exception:
                pass
            if e.code == 401:
                raise ValueError("Invalid Groq API key. Please check your key in settings.")
            elif e.code == 429:
                raise ValueError("Groq rate limit reached. Please try again in a moment.")
            else:
                raise ValueError(f"Server error (HTTP {e.code}).")
