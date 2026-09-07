import json
import threading
import urllib.request
import urllib.error
import webbrowser
import wx
import gui
import config

try:
	from gui.settingsDialogs import SettingsPanel
except (ImportError, AttributeError):
	SettingsPanel = gui.SettingsPanel

CURRENT_VERSION = "1.0.3"

SPEECH_LANGUAGES = [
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
	"apiKey": "string(default=\"\")",
	"speechLanguage": "string(default=\"id-ID\")",
	"enablePunctuation": "boolean(default=True)",
	"enableTranslation": "boolean(default=False)",
	"targetLanguage": "string(default=\"en\")",
	"soundFeedback": "boolean(default=True)",
	"voiceFeedback": "boolean(default=True)"
}


class VoiceInputSettingsPanel(SettingsPanel):
	title = "Voice Input"

	def makeSettings(self, settingsSizer):
		sHelper = gui.guiHelper.BoxSizerHelper(self, sizer=settingsSizer)

		self.apiKeyText = sHelper.addLabeledControl(
			"Groq API key:",
			wx.TextCtrl
		)
		self.apiKeyText.SetValue(config.conf.get("voiceInput", {}).get("apiKey", ""))

		self.getApiKeyButton = sHelper.addItem(
			wx.Button(self, label="Get free Groq API key...")
		)
		self.getApiKeyButton.Bind(wx.EVT_BUTTON, self.onGetApiKey)

		speech_choices = [name for code, name in SPEECH_LANGUAGES]
		self.speechLanguageChoice = sHelper.addLabeledControl(
			"Speech recognition language:",
			wx.Choice,
			choices=speech_choices
		)
		cur_speech = config.conf.get("voiceInput", {}).get("speechLanguage", "id-ID")
		speech_idx = next((i for i, (code, name) in enumerate(SPEECH_LANGUAGES) if code == cur_speech), 0)
		self.speechLanguageChoice.SetSelection(speech_idx)

		self.enablePunctuationCb = sHelper.addItem(
			wx.CheckBox(self, label="Automatically convert spoken punctuation to symbols (e.g. koma -> ,)")
		)
		self.enablePunctuationCb.SetValue(config.conf.get("voiceInput", {}).get("enablePunctuation", True))

		self.enableTranslationCb = sHelper.addItem(
			wx.CheckBox(self, label="Translate transcription to another language")
		)
		self.enableTranslationCb.SetValue(config.conf.get("voiceInput", {}).get("enableTranslation", False))
		self.enableTranslationCb.Bind(wx.EVT_CHECKBOX, self.onToggleTranslation)

		target_choices = [name for code, name in TARGET_LANGUAGES]
		self.targetLanguageChoice = sHelper.addLabeledControl(
			"Target translation language:",
			wx.Choice,
			choices=target_choices
		)
		cur_target = config.conf.get("voiceInput", {}).get("targetLanguage", "en")
		target_idx = next((i for i, (code, name) in enumerate(TARGET_LANGUAGES) if code == cur_target), 0)
		self.targetLanguageChoice.SetSelection(target_idx)
		self.targetLanguageChoice.Enable(self.enableTranslationCb.GetValue())

		self.soundFeedbackCb = sHelper.addItem(
			wx.CheckBox(self, label="Play sound feedback")
		)
		self.soundFeedbackCb.SetValue(config.conf.get("voiceInput", {}).get("soundFeedback", True))

		self.voiceFeedbackCb = sHelper.addItem(
			wx.CheckBox(self, label="Announce status messages with speech")
		)
		self.voiceFeedbackCb.SetValue(config.conf.get("voiceInput", {}).get("voiceFeedback", True))

		self.checkForUpdatesButton = sHelper.addItem(
			wx.Button(self, label="Check for updates...")
		)
		self.checkForUpdatesButton.Bind(wx.EVT_BUTTON, self.onCheckForUpdates)

	def onGetApiKey(self, evt):
		webbrowser.open("https://console.groq.com/keys")

	def onCheckForUpdates(self, evt):
		threading.Thread(target=self._check_updates_worker, daemon=True).start()

	def _check_updates_worker(self):
		url = "https://api.github.com/repos/modacornelius-dot/voice-input/releases/latest"
		req = urllib.request.Request(
			url,
			headers={"User-Agent": "NVDA-VoiceInput-Addon/1.0.3"}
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
		config.conf["voiceInput"]["apiKey"] = self.apiKeyText.GetValue().strip()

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
