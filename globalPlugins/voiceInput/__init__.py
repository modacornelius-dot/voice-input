import os
import threading
import urllib.error

import api
import addonHandler
import globalPluginHandler
import gui
import config
import ui
import core
import scriptHandler

from .settings import VoiceInputSettingsPanel, confspec, get_active_api_key
from .sound import play_sound
from .keyboard import type_text
from .punctuation import apply_punctuations
from .translator import translate_to_target
from .recognizer import SpeechRecognizer

addonHandler.initTranslation()

config.conf.spec["voiceInput"] = confspec


def notify(msg):
	if config.conf.get("voiceInput", {}).get("voiceFeedback", True):
		core.callLater(0, ui.message, msg)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = _("Voice Input")

	def __init__(self):
		super(GlobalPlugin, self).__init__()
		gui.settingsDialogs.NVDASettingsDialog.categoryClasses.append(VoiceInputSettingsPanel)
		self.recognizer = SpeechRecognizer()
		self.lock = threading.Lock()
		self.last_transcript = ""

	def terminate(self):
		try:
			gui.settingsDialogs.NVDASettingsDialog.categoryClasses.remove(VoiceInputSettingsPanel)
		except (ValueError, AttributeError):
			pass
		if self.recognizer.is_recording:
			self.recognizer.cancel()
		super(GlobalPlugin, self).terminate()

	@scriptHandler.script(
		description=_("Starts or stops voice dictation recording."),
		gesture="kb:nvda+alt+v"
	)
	def script_toggleDictation(self, gesture):
		with self.lock:
			if not self.recognizer.is_recording:
				self.start_recording()
			else:
				self.stop_recording()

	@scriptHandler.script(
		description=_("Cancels active voice dictation recording without transcribing."),
		gesture="kb:nvda+alt+shift+v"
	)
	def script_cancelDictation(self, gesture):
		with self.lock:
			if self.recognizer.is_recording:
				self.recognizer.cancel()
				play_sound("cancel")
				notify(_("Recording cancelled."))
			else:
				notify(_("No active recording."))

	@scriptHandler.script(
		description=_("Toggles real-time translation of dictated speech on or off."),
		gesture="kb:nvda+alt+shift+t"
	)
	def script_toggleTranslation(self, gesture):
		current = config.conf.get("voiceInput", {}).get("enableTranslation", False)
		new_val = not current
		config.conf["voiceInput"]["enableTranslation"] = new_val
		if new_val:
			target_lang = config.conf.get("voiceInput", {}).get("targetLanguage", "en")
			# Translators: target_lang is the language code selected in settings.
			ui.message(_("Voice Input translation enabled ({target_lang}).").format(target_lang=target_lang))
		else:
			ui.message(_("Voice Input translation disabled."))

	@scriptHandler.script(
		description=_("Copies the last dictated transcription to the clipboard."),
		gesture="kb:nvda+alt+shift+c"
	)
	def script_copyLastTranscript(self, gesture):
		if self.last_transcript:
			api.copyToClip(self.last_transcript)
			ui.message(_("Last transcription copied to clipboard."))
		else:
			ui.message(_("No previous transcription available."))

	def start_recording(self):
		try:
			self.recognizer.start()
			play_sound("start")
			notify(_("Recording started."))
		except Exception as e:
			play_sound("error")
			notify(str(e))

	def stop_recording(self):
		play_sound("stop")
		notify(_("Processing..."))
		wav_path = self.recognizer.stop()
		threading.Thread(
			target=self._process_transcription,
			args=(wav_path,),
			daemon=True
		).start()

	def _process_transcription(self, wav_path):
		if not wav_path or not os.path.exists(wav_path):
			return

		try:
			sec = config.conf.get("voiceInput", {})
			provider = sec.get("provider", "groq")
			api_key = get_active_api_key(sec)
			speech_lang = sec.get("speechLanguage", "id-ID")
			if provider == "custom":
				model = sec.get("customModel", "whisper-1")
				custom_endpoint = sec.get("customEndpoint", "")
			else:
				model = sec.get("model", "")
				custom_endpoint = ""

			transcript = self.recognizer.transcribe(
				wav_path,
				speech_lang=speech_lang,
				api_key=api_key,
				provider=provider,
				model=model,
				custom_endpoint=custom_endpoint
			)

			if not transcript:
				play_sound("error")
				notify(_("Voice not recognized."))
				return

			if sec.get("enablePunctuation", True):
				transcript = apply_punctuations(transcript)

			if sec.get("enableTranslation", False):
				target_lang = sec.get("targetLanguage", "en")
				transcript = translate_to_target(transcript, speech_lang, target_lang)

			self.last_transcript = transcript
			play_sound("success")
			type_text(transcript)

		except urllib.error.URLError:
			play_sound("error")
			notify(_("Internet connection error."))
		except ValueError as e:
			play_sound("error")
			notify(str(e))
		except Exception as e:
			play_sound("error")
			notify(_("Error: {error}").format(error=str(e)))
		finally:
			try:
				if os.path.exists(wav_path):
					os.remove(wav_path)
			except Exception:
				pass
