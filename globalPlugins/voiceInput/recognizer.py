import os
import json
import uuid
import tempfile
import urllib.request
import urllib.parse
import urllib.error
import ctypes

class SpeechRecognizer:
    def __init__(self):
        self.winmm = ctypes.windll.winmm
        self.current_wav_path = None
        self.is_recording = False
        
    def start(self):
        unique_id = str(uuid.uuid4())
        self.current_wav_path = os.path.join(tempfile.gettempdir(), f"nvda_voice_{unique_id}.wav")
        
        self.winmm.mciSendStringW("close recsound", None, 0, 0)
        
        err = self.winmm.mciSendStringW("open new type waveaudio alias recsound", None, 0, 0)
        if err:
            raise RuntimeError("Failed to open recording device.")
            
        err = self.winmm.mciSendStringW(
            "set recsound time format ms bitspersample 16 channels 1 samplespersec 16000 bytespersec 32000 alignment 2",
            None, 0, 0
        )
        if err:
            self.winmm.mciSendStringW("close recsound", None, 0, 0)
            raise RuntimeError("Failed to set audio format.")
            
        err = self.winmm.mciSendStringW("record recsound", None, 0, 0)
        if err:
            self.winmm.mciSendStringW("close recsound", None, 0, 0)
            raise RuntimeError("Failed to start recording.")
            
        self.is_recording = True
        
    def stop(self):
        self.is_recording = False
        wav_path = self.current_wav_path
        self.current_wav_path = None
        
        if wav_path:
            self.winmm.mciSendStringW(f'save recsound "{wav_path}"', None, 0, 0)
        self.winmm.mciSendStringW("close recsound", None, 0, 0)
        return wav_path

    def transcribe(self, wav_path, speech_lang="id-ID"):
        if not wav_path or not os.path.exists(wav_path):
            raise ValueError("Audio recording file not found.")
            
        if os.path.getsize(wav_path) < 100:
            raise ValueError("Recording too short.")
            
        with open(wav_path, "rb") as f:
            wav_data = f.read()
            
        if len(wav_data) <= 44:
            raise ValueError("Invalid audio format.")
            
        sample_rate = int.from_bytes(wav_data[24:28], "little")
        pcm_data = wav_data[44:]
        
        url = f"https://www.google.com/speech-api/v2/recognize?client=chromium&lang={speech_lang}&key=AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw"
        req = urllib.request.Request(
            url,
            data=pcm_data,
            headers={
                "Content-Type": f"audio/l16; rate={sample_rate}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            },
            method="POST"
        )
        
        with urllib.request.urlopen(req, timeout=15) as response:
            response_data = response.read().decode("utf-8")
            
        transcripts = {}
        for line in response_data.split("\n"):
            if not line.strip():
                continue
            try:
                data = json.loads(line)
                results = data.get("result", [])
                result_index = data.get("result_index", 0)
                for res in results:
                    alternatives = res.get("alternative", [])
                    if alternatives:
                        text = alternatives[0].get("transcript", "")
                        if res.get("final", False):
                            transcripts[result_index] = text
            except ValueError:
                continue
                
        if transcripts:
            transcript = " ".join([transcripts[idx] for idx in sorted(transcripts.keys())])
        else:
            longest_text = ""
            for line in response_data.split("\n"):
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                    for res in data.get("result", []):
                        for alt in res.get("alternative", []):
                            t = alt.get("transcript", "")
                            if len(t) > len(longest_text):
                                longest_text = t
                except ValueError:
                    continue
            transcript = longest_text
            
        return transcript.strip()
