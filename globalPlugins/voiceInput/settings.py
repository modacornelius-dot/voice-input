import json
import threading
import urllib.request
import urllib.error
import webbrowser
import wx
import gui
import config

from .donate import request_donations

try:
	from gui.settingsDialogs import SettingsPanel
except (ImportError, AttributeError):
	SettingsPanel = gui.SettingsPanel

CURRENT_VERSION = "1.0.4"

PROVIDERS = [
	("groq", "Groq Cloud (Free & Ultra-Fast)"),
	("gemini", "Google Gemini (Free Tier Available)"),
	("openai", "OpenAI (Whisper / GPT-4o Transcribe)"),
	("deepgram", "Deepgram (Nova-3 / Nova-2)"),
	("custom", "Custom OpenAI-Compatible API")
]

PROVIDER_MODELS = {
	"groq": [
		("whisper-large-v3-turbo", "Whisper Large v3 Turbo (Fastest)"),
		("whisper-large-v3", "Whisper Large v3 (Highest Accuracy)")
	],
	"gemini": [
		("gemini-2.5-flash", "Gemini 2.5 Flash (Recommended)"),
		("gemini-2.0-flash", "Gemini 2.0 Flash")
	],
	"openai": [
		("gpt-4o-mini-transcribe", "GPT-4o Mini Transcribe"),
		("gpt-4o-transcribe", "GPT-4o Transcribe"),
		("whisper-1", "Whisper 1")
	],
	"deepgram": [
		("nova-3", "Nova-3 (Latest)"),
		("nova-2", "Nova-2")
	],
	"custom": []
}

PROVIDER_KEY_FIELDS = {
	"groq": "apiKey",
	"gemini": "geminiApiKey",
	"openai": "openaiApiKey",
	"deepgram": "deepgramApiKey",
	"custom": "customApiKey"
}

PROVIDER_KEY_URLS = {
	"groq": "https://console.groq.com/keys",
	"gemini": "https://aistudio.google.com/apikey",
	"openai": "https://platform.openai.com/api-keys",
	"deepgram": "https://console.deepgram.com/",
	"custom": "https://github.com/modacornelius-dot/voice-input#readme"
}

SPEECH_LANGUAGES = [
	("auto", "Auto-detect"),
	("id-ID", "Indonesian (Indonesia)"),
	("en-US", "English (United States)"),
	("en-GB", "English (United Kingdom)"),
	("ar-SA", "Arabic (Saudi Arabia)"),
	("zh-CN", "Chinese (Simplified)"),
	("fr-FR", "French (France)"),
	("de-DE", "German (Germany)"),
	("it-IT", "Italian (Italy)"),
	("ja-JP", "Japanese (Japan)"),
	("ko-KR", "Korean (South Korea)"),
	("pt-BR", "Portuguese (Brazil)"),
	("ru-RU", "Russian (Russia)"),
	("es-ES", "Spanish (Spain)"),
	("th-TH", "Thai (Thailand)"),
	("tr-TR", "Turkish (Turkey)"),
	("vi-VN", "Vietnamese (Vietnam)")
]

TARGET_LANGUAGES = [
	("en", "English"),
	("id", "Indonesian"),
	("ar", "Arabic"),
	("zh-CN", "Chinese (Simplified)"),
	("nl", "Dutch"),
	("fr", "French"),
	("de", "German"),
	("it", "Italian"),
	("ja", "Japanese"),
	("jv", "Javanese"),
	("ko", "Korean"),
	("ms", "Malay"),
	("pt", "Portuguese"),
	("ru", "Russian"),
	("es", "Spanish"),
	("su", "Sundanese"),
	("th", "Thai"),
	("tr", "Turkish"),
	("vi", "Vietnamese")
]

confspec = {
	"provider": "string(default=\"groq\")",
	"model": "string(default=\"whisper-large-v3-turbo\")",
	"apiKey": "string(default=\"\")",
	"geminiApiKey": "string(default=\"\")",
	"openaiApiKey": "string(default=\"\")",
	"deepgramApiKey": "string(default=\"\")",
	"customApiKey": "string(default=\"\")",
	"customEndpoint": "string(default=\"\")",
	"customModel": "string(default=\"whisper-1\")",
	"speechLanguage": "string(default=\"id-ID\")",
	"enablePunctuation": "boolean(default=True)",
	"enableTranslation": "boolean(default=False)",
	"targetLanguage": "string(default=\"en\")",
	"soundFeedback": "boolean(default=True)",
	"voiceFeedback": "boolean(default=True)"
}


def get_active_api_key(conf_section=None):
	sec = conf_section if conf_section is not None else config.conf.get("voiceInput", {})
	provider = sec.get("provider", "groq")
	key_field = PROVIDER_KEY_FIELDS.get(provider, "apiKey")
	return sec.get(key_field, "").strip()


class VoiceInputSettingsPanel(SettingsPanel):
	title = "Voice Input"

	def makeSettings(self, settingsSizer):
		sHelper = gui.guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
		sec = config.conf.get("voiceInput", {})

		self._temp_keys = {
			pid: sec.get(field, "")
			for pid, field in PROVIDER_KEY_FIELDS.items()
		}
		self._active_provider = sec.get("provider", "groq")
		if self._active_provider not in PROVIDER_KEY_FIELDS:
			self._active_provider = "groq"

		provider_choices = [name for pid, name in PROVIDERS]
		self.providerChoice = sHelper.addLabeledControl(
			"Speech recognition provider:",
			wx.Choice,
			choices=provider_choices
		)
		provider_idx = next((i for i, (pid, name) in enumerate(PROVIDERS) if pid == self._active_provider), 0)
		self.providerChoice.SetSelection(provider_idx)
		self.providerChoice.Bind(wx.EVT_CHOICE, self.onProviderChange)

		self.modelChoice = sHelper.addLabeledControl(
			"Speech model:",
			wx.Choice,
			choices=[]
		)

		self.apiKeyText = sHelper.addLabeledControl(
			"API key:",
			wx.TextCtrl
		)
		self.apiKeyText.SetValue(self._temp_keys.get(self._active_provider, ""))

		self.getApiKeyButton = sHelper.addItem(
			wx.Button(self, label="Get API key...")
		)
		self.getApiKeyButton.Bind(wx.EVT_BUTTON, self.onGetApiKey)

		self.customEndpointText = sHelper.addLabeledControl(
			"Custom API endpoint URL (Custom provider only):",
			wx.TextCtrl
		)
		self.customEndpointText.SetValue(sec.get("customEndpoint", ""))

		self.customModelText = sHelper.addLabeledControl(
			"Custom model name (Custom provider only):",
			wx.TextCtrl
		)
		self.customModelText.SetValue(sec.get("customModel", "whisper-1"))

		self._refresh_provider_controls(initial_model=sec.get("model", ""))

		speech_choices = [name for code, name in SPEECH_LANGUAGES]
		self.speechLanguageChoice = sHelper.addLabeledControl(
			"Speech recognition language:",
			wx.Choice,
			choices=speech_choices
		)
		cur_speech = sec.get("speechLanguage", "id-ID")
		speech_idx = next((i for i, (code, name) in enumerate(SPEECH_LANGUAGES) if code == cur_speech), 0)
		self.speechLanguageChoice.SetSelection(speech_idx)

		self.enablePunctuationCb = sHelper.addItem(
			wx.CheckBox(self, label="Automatically convert spoken punctuation to symbols (e.g. koma -> ,)")
		)
		self.enablePunctuationCb.SetValue(sec.get("enablePunctuation", True))

		self.enableTranslationCb = sHelper.addItem(
			wx.CheckBox(self, label="Translate transcription to another language")
		)
		self.enableTranslationCb.SetValue(sec.get("enableTranslation", False))
		self.enableTranslationCb.Bind(wx.EVT_CHECKBOX, self.onToggleTranslation)

		target_choices = [name for code, name in TARGET_LANGUAGES]
		self.targetLanguageChoice = sHelper.addLabeledControl(
			"Target translation language:",
			wx.Choice,
			choices=target_choices
		)
		cur_target = sec.get("targetLanguage", "en")
		target_idx = next((i for i, (code, name) in enumerate(TARGET_LANGUAGES) if code == cur_target), 0)
		self.targetLanguageChoice.SetSelection(target_idx)
		self.targetLanguageChoice.Enable(self.enableTranslationCb.GetValue())

		self.soundFeedbackCb = sHelper.addItem(
			wx.CheckBox(self, label="Play sound feedback")
		)
		self.soundFeedbackCb.SetValue(sec.get("soundFeedback", True))

		self.voiceFeedbackCb = sHelper.addItem(
			wx.CheckBox(self, label="Announce status messages with speech")
		)
		self.voiceFeedbackCb.SetValue(sec.get("voiceFeedback", True))

		self.checkForUpdatesButton = sHelper.addItem(
			wx.Button(self, label="Check for updates...")
		)
		self.checkForUpdatesButton.Bind(wx.EVT_BUTTON, self.onCheckForUpdates)

		self.donateButton = sHelper.addItem(
			wx.Button(self, label="Support / Donate...")
		)
		self.donateButton.Bind(wx.EVT_BUTTON, self.onDonate)

	def _refresh_provider_controls(self, initial_model=""):
		provider = self._active_provider
		models = PROVIDER_MODELS.get(provider, [])
		self.modelChoice.Clear()

		if provider == "custom":
			self.modelChoice.Append("Defined in Custom model name")
			self.modelChoice.SetSelection(0)
			self.modelChoice.Enable(False)
			self.customEndpointText.Enable(True)
			self.customModelText.Enable(True)
		else:
			for model_id, model_label in models:
				self.modelChoice.Append(model_label)
			idx = next((i for i, (mid, _) in enumerate(models) if mid == initial_model), 0)
			if models:
				self.modelChoice.SetSelection(idx)
			self.modelChoice.Enable(True)
			self.customEndpointText.Enable(False)
			self.customModelText.Enable(False)

	def onProviderChange(self, evt):
		self._temp_keys[self._active_provider] = self.apiKeyText.GetValue().strip()
		sel = self.providerChoice.GetSelection()
		if sel != wx.NOT_FOUND and sel < len(PROVIDERS):
			self._active_provider = PROVIDERS[sel][0]
		self.apiKeyText.SetValue(self._temp_keys.get(self._active_provider, ""))
		self._refresh_provider_controls()

	def onGetApiKey(self, evt):
		url = PROVIDER_KEY_URLS.get(self._active_provider, "https://console.groq.com/keys")
		webbrowser.open(url)

	def onDonate(self, evt):
		request_donations(self)

	def onCheckForUpdates(self, evt):
		threading.Thread(target=self._check_updates_worker, daemon=True).start()

	def _check_updates_worker(self):
		url = "https://api.github.com/repos/modacornelius-dot/voice-input/releases/latest"
		req = urllib.request.Request(
			url,
			headers={"User-Agent": f"NVDA-VoiceInput-Addon/{CURRENT_VERSION}"}
		)
		try:
			with urllib.request.urlopen(req, timeout=10) as response:
				data = json.loads(response.read().decode("utf-8"))
				latest_tag = data.get("tag_name", "").lstrip("v").strip()
				release_url = data.get("html_url", "https://github.com/modacornelius-dot/voice-input/releases")

				def _parse_version(v):
					return [int(x) for x in v.split(".") if x.isdigit()]

				if _parse_version(latest_tag) > _parse_version(CURRENT_VERSION):
					msg = f"A new version of Voice Input (v{latest_tag}) is available.\n\nWould you like to open the download page?"
					def _prompt():
						res = gui.messageBox(msg, "Voice Input Update", wx.YES_NO | wx.ICON_INFORMATION)
						if res == wx.YES:
							webbrowser.open(release_url)
					wx.CallAfter(_prompt)
				else:
					msg = f"Voice Input is up to date (version {CURRENT_VERSION})."
					wx.CallAfter(lambda: gui.messageBox(msg, "Voice Input Update", wx.OK | wx.ICON_INFORMATION))
		except Exception:
			msg = "Failed to check for updates. Please check your internet connection."
			wx.CallAfter(lambda: gui.messageBox(msg, "Voice Input Update", wx.OK | wx.ICON_ERROR))

	def onToggleTranslation(self, evt):
		self.targetLanguageChoice.Enable(self.enableTranslationCb.GetValue())

	def onSave(self):
		self._temp_keys[self._active_provider] = self.apiKeyText.GetValue().strip()
		config.conf["voiceInput"]["provider"] = self._active_provider

		for pid, field in PROVIDER_KEY_FIELDS.items():
			config.conf["voiceInput"][field] = self._temp_keys.get(pid, "").strip()

		models = PROVIDER_MODELS.get(self._active_provider, [])
		sel_model = self.modelChoice.GetSelection()
		if self._active_provider != "custom" and sel_model != wx.NOT_FOUND and sel_model < len(models):
			config.conf["voiceInput"]["model"] = models[sel_model][0]

		config.conf["voiceInput"]["customEndpoint"] = self.customEndpointText.GetValue().strip()
		config.conf["voiceInput"]["customModel"] = self.customModelText.GetValue().strip() or "whisper-1"

		sel_speech = self.speechLanguageChoice.GetSelection()
		if sel_speech != wx.NOT_FOUND and sel_speech < len(SPEECH_LANGUAGES):
			config.conf["voiceInput"]["speechLanguage"] = SPEECH_LANGUAGES[sel_speech][0]

		config.conf["voiceInput"]["enablePunctuation"] = self.enablePunctuationCb.GetValue()
		config.conf["voiceInput"]["enableTranslation"] = self.enableTranslationCb.GetValue()

		sel_target = self.targetLanguageChoice.GetSelection()
		if sel_target != wx.NOT_FOUND and sel_target < len(TARGET_LANGUAGES):
			config.conf["voiceInput"]["targetLanguage"] = TARGET_LANGUAGES[sel_target][0]

		config.conf["voiceInput"]["soundFeedback"] = self.soundFeedbackCb.GetValue()
		config.conf["voiceInput"]["voiceFeedback"] = self.voiceFeedbackCb.GetValue()
