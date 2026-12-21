import os
import json
import uuid
import math
import base64
import struct
import tempfile
import urllib.request
import urllib.parse
import urllib.error
import ctypes
import addonHandler

addonHandler.initTranslation()

WHISPER_SILENCE_HALLUCINATIONS = {
	"thank you",
	"thank you very much",
	"thanks for watching",
	"thanks for listening",
	"terima kasih",
	"terima kasih sudah menonton",
	"terima kasih telah menonton",
	"subtitles by",
	"subtitles by the amara.org community",
	"you",
	"bye"
}

USER_AGENT = "NVDA-VoiceInput-Addon/1.0.4"


class SpeechRecognizer:
	GROQ_API_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
	OPENAI_API_URL = "https://api.openai.com/v1/audio/transcriptions"
	GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
	DEEPGRAM_API_URL = "https://api.deepgram.com/v1/listen"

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
			raise RuntimeError(_("Failed to open recording device."))

		err = self._winmm.mciSendStringW(
			"set recsound time format ms bitspersample 16 channels 1 samplespersec 16000 bytespersec 32000 alignment 2",
			None, 0, 0
		)
		if err:
			self._winmm.mciSendStringW("close recsound", None, 0, 0)
			raise RuntimeError(_("Failed to set audio format."))

		err = self._winmm.mciSendStringW("record recsound", None, 0, 0)
		if err:
			self._winmm.mciSendStringW("close recsound", None, 0, 0)
			raise RuntimeError(_("Failed to start recording."))

		self.is_recording = True

	def stop(self):
		self.is_recording = False
		wav_path = self.current_wav_path
		self.current_wav_path = None

		if wav_path:
			self._winmm.mciSendStringW(f'save recsound "{wav_path}"', None, 0, 0)
		self._winmm.mciSendStringW("close recsound", None, 0, 0)
		return wav_path

	def cancel(self):
		self.is_recording = False
		wav_path = self.current_wav_path
		self.current_wav_path = None
		self._winmm.mciSendStringW("close recsound", None, 0, 0)
		if wav_path and os.path.exists(wav_path):
			try:
				os.remove(wav_path)
			except Exception:
				pass

	def _calculate_rms(self, pcm_data):
		if len(pcm_data) < 2:
			return 0
		count = len(pcm_data) // 2
		shorts = struct.unpack(f"<{count}h", pcm_data[:count * 2])
		sum_squares = sum(s * s for s in shorts)
		return math.sqrt(sum_squares / count) if count > 0 else 0

	def _clean_hallucination(self, text, rms):
		cleaned_check = text.lower().strip(" .!?,;:")
		if cleaned_check in WHISPER_SILENCE_HALLUCINATIONS and rms < 800:
			return ""
		return text

	def _parse_http_error(self, e, provider_label):
		err_msg = ""
		try:
			error_body = e.read().decode("utf-8", errors="replace")
			err_json = json.loads(error_body)
			if isinstance(err_json.get("error"), dict):
				err_msg = err_json["error"].get("message", "")
			elif isinstance(err_json.get("error"), str):
				err_msg = err_json["error"]
			elif isinstance(err_json.get("err_msg"), str):
				err_msg = err_json["err_msg"]
			elif isinstance(err_json.get("message"), str):
				err_msg = err_json["message"]
		except Exception:
			pass

		if err_msg:
			raise ValueError(_("{provider_label} API Error: {err_msg}").format(
				provider_label=provider_label, err_msg=err_msg
			))
		if e.code in (401, 403):
			raise ValueError(_("Invalid {provider_label} API key. Please check your key in Voice Input settings.").format(
				provider_label=provider_label
			))
		if e.code == 429:
			raise ValueError(_("{provider_label} rate limit reached. Please try again in a moment.").format(
				provider_label=provider_label
			))
		raise ValueError(_("{provider_label} server error (HTTP {code}).").format(
			provider_label=provider_label, code=e.code
		))

	def _transcribe_openai_compatible(self, url, wav_path, wav_bytes, model, speech_lang, api_key, provider_label):
		boundary = f"----WebKitFormBoundary{uuid.uuid4().hex}"
		body = bytearray()

		def add_field(name, value):
			body.extend(f"--{boundary}\r\n".encode("utf-8"))
			body.extend(f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("utf-8"))
			body.extend(f"{value}\r\n".encode("utf-8"))

		add_field("model", model)
		if speech_lang and speech_lang != "auto":
			lang_code = speech_lang.split("-")[0].lower()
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
			"Content-Type": f"multipart/form-data; boundary={boundary}",
			"Content-Length": str(len(body)),
			"User-Agent": USER_AGENT
		}
		if api_key:
			headers["Authorization"] = f"Bearer {api_key}"

		req = urllib.request.Request(url, data=bytes(body), headers=headers, method="POST")
		try:
			with urllib.request.urlopen(req, timeout=25) as response:
				data = json.loads(response.read().decode("utf-8"))
				return data.get("text", "").strip()
		except urllib.error.HTTPError as e:
			self._parse_http_error(e, provider_label)

	def _transcribe_gemini(self, wav_bytes, model, speech_lang, api_key):
		audio_b64 = base64.b64encode(wav_bytes).decode("ascii")
		if speech_lang and speech_lang != "auto":
			prompt = (
				f"Transcribe the spoken audio verbatim in language code '{speech_lang}'. "
				"Return ONLY the exact transcribed text with no explanations, quotes, or commentary. "
				"If there is no speech, return an empty string."
			)
		else:
			prompt = (
				"Transcribe the spoken audio verbatim in the exact language spoken. "
				"Return ONLY the exact transcribed text with no explanations, quotes, or commentary. "
				"If there is no speech, return an empty string."
			)

		payload = {
			"contents": [
				{
					"parts": [
						{"text": prompt},
						{
							"inline_data": {
								"mime_type": "audio/wav",
								"data": audio_b64
							}
						}
					]
				}
			],
			"generationConfig": {
				"temperature": 0.0
			}
		}

		encoded = json.dumps(payload).encode("utf-8")
		safe_model = urllib.parse.quote(model, safe="")
		url = f"{self.GEMINI_API_BASE}/{safe_model}:generateContent?key={urllib.parse.quote(api_key, safe='')}"
		req = urllib.request.Request(
			url,
			data=encoded,
			headers={
				"Content-Type": "application/json",
				"User-Agent": USER_AGENT
			},
			method="POST"
		)

		try:
			with urllib.request.urlopen(req, timeout=25) as response:
				data = json.loads(response.read().decode("utf-8"))
				candidates = data.get("candidates", [])
				if not candidates:
					return ""
				parts = candidates[0].get("content", {}).get("parts", [])
				texts = [p.get("text", "") for p in parts if isinstance(p, dict) and p.get("text")]
				return " ".join(texts).strip()
		except urllib.error.HTTPError as e:
			self._parse_http_error(e, "Gemini")

	def _transcribe_deepgram(self, wav_bytes, model, speech_lang, api_key):
		params = {
			"model": model,
			"smart_format": "true"
		}
		if speech_lang and speech_lang != "auto":
			params["language"] = speech_lang.split("-")[0].lower()
		else:
			params["detect_language"] = "true"

		url = f"{self.DEEPGRAM_API_URL}?{urllib.parse.urlencode(params)}"
		req = urllib.request.Request(
			url,
			data=wav_bytes,
			headers={
				"Authorization": f"Token {api_key}",
				"Content-Type": "audio/wav",
				"User-Agent": USER_AGENT
			},
			method="POST"
		)

		try:
			with urllib.request.urlopen(req, timeout=25) as response:
				data = json.loads(response.read().decode("utf-8"))
				channels = data.get("results", {}).get("channels", [])
				if not channels:
					return ""
				alternatives = channels[0].get("alternatives", [])
				if not alternatives:
					return ""
				return alternatives[0].get("transcript", "").strip()
		except urllib.error.HTTPError as e:
			self._parse_http_error(e, "Deepgram")

	def transcribe(
		self,
		wav_path,
		speech_lang="id-ID",
		api_key="",
		provider="groq",
		model="",
		custom_endpoint=""
	):
		provider = (provider or "groq").strip().lower()
		api_key = (api_key or "").strip()

		if provider != "custom" and not api_key:
			raise ValueError(_("API key is not configured. Please enter your API key in Voice Input settings."))

		if provider == "custom" and not (custom_endpoint or "").strip():
			raise ValueError(_("Custom API endpoint URL is not configured in Voice Input settings."))

		if not wav_path or not os.path.exists(wav_path):
			raise ValueError(_("Audio recording file not found."))

		file_size = os.path.getsize(wav_path)
		if file_size < 1000:
			raise ValueError(_("Recording too short."))

		with open(wav_path, "rb") as f:
			wav_bytes = f.read()

		pcm_bytes = wav_bytes[44:] if len(wav_bytes) > 44 else wav_bytes
		rms = self._calculate_rms(pcm_bytes)
		if rms < 35:
			return ""

		if provider == "groq":
			chosen_model = (model or "whisper-large-v3-turbo").strip()
			text = self._transcribe_openai_compatible(
				self.GROQ_API_URL, wav_path, wav_bytes, chosen_model, speech_lang, api_key, "Groq"
			)
		elif provider == "openai":
			chosen_model = (model or "whisper-1").strip()
			text = self._transcribe_openai_compatible(
				self.OPENAI_API_URL, wav_path, wav_bytes, chosen_model, speech_lang, api_key, "OpenAI"
			)
		elif provider == "gemini":
			chosen_model = (model or "gemini-2.5-flash").strip()
			text = self._transcribe_gemini(wav_bytes, chosen_model, speech_lang, api_key)
		elif provider == "deepgram":
			chosen_model = (model or "nova-3").strip()
			text = self._transcribe_deepgram(wav_bytes, chosen_model, speech_lang, api_key)
		elif provider == "custom":
			chosen_model = (model or "whisper-1").strip()
			text = self._transcribe_openai_compatible(
				custom_endpoint.strip(), wav_path, wav_bytes, chosen_model, speech_lang, api_key, _("Custom")
			)
		else:
			raise ValueError(_("Unsupported speech provider: {provider}").format(provider=provider))

		return self._clean_hallucination(text, rms)
