import wx
import gui
import config

try:
    from gui.settingsDialogs import SettingsPanel
except (ImportError, AttributeError):
    SettingsPanel = gui.SettingsPanel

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
    "speechLanguage": "string(default=\"id-ID\")",
    "enablePunctuation": "boolean(default=True)",
    "enableTranslation": "boolean(default=False)",
    "targetLanguage": "string(default=\"en\")",
    "muteTeamTalk": "boolean(default=True)",
    "soundFeedback": "boolean(default=True)",
    "voiceFeedback": "boolean(default=True)"
}

class VoiceInputSettingsPanel(SettingsPanel):
    title = "Voice Input"
    
    def makeSettings(self, settingsSizer):
        sHelper = gui.guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
        
        speech_labels = [name for code, name in SPEECH_LANGUAGES]
        self.speechLanguageChoice = sHelper.addLabeledControl(
            "Speech recognition language:",
            wx.Choice,
            choices=speech_labels
        )
        current_speech = config.conf["voiceInput"]["speechLanguage"]
        speech_idx = 0
        for idx, (code, name) in enumerate(SPEECH_LANGUAGES):
            if code == current_speech:
                speech_idx = idx
                break
        self.speechLanguageChoice.SetSelection(speech_idx)
        
        self.enablePunctuationCb = sHelper.addItem(
            wx.CheckBox(self, label="Automatically convert spoken punctuation to symbols (e.g. 'comma' -> ',')")
        )
        self.enablePunctuationCb.SetValue(config.conf["voiceInput"]["enablePunctuation"])
        
        self.enableTranslationCb = sHelper.addItem(
            wx.CheckBox(self, label="Translate transcription to another language")
        )
        self.enableTranslationCb.SetValue(config.conf["voiceInput"]["enableTranslation"])
        self.enableTranslationCb.Bind(wx.EVT_CHECKBOX, self.onToggleTranslation)
        
        target_labels = [name for code, name in TARGET_LANGUAGES]
        self.targetLanguageChoice = sHelper.addLabeledControl(
            "Target translation language:",
            wx.Choice,
            choices=target_labels
        )
        current_target = config.conf["voiceInput"]["targetLanguage"]
        target_idx = 0
        for idx, (code, name) in enumerate(TARGET_LANGUAGES):
            if code == current_target:
                target_idx = idx
                break
        self.targetLanguageChoice.SetSelection(target_idx)
        self.targetLanguageChoice.Enable(config.conf["voiceInput"]["enableTranslation"])
        
        self.muteTeamTalkCb = sHelper.addItem(
            wx.CheckBox(self, label="Auto-toggle TeamTalk microphone transmission while recording (Left Ctrl + Left Shift + Right Ctrl)")
        )
        self.muteTeamTalkCb.SetValue(config.conf["voiceInput"]["muteTeamTalk"])
        
        self.soundFeedbackCb = sHelper.addItem(
            wx.CheckBox(self, label="Play sound feedback")
        )
        self.soundFeedbackCb.SetValue(config.conf["voiceInput"]["soundFeedback"])
        
        self.voiceFeedbackCb = sHelper.addItem(
            wx.CheckBox(self, label="Announce status messages with speech")
        )
        self.voiceFeedbackCb.SetValue(config.conf["voiceInput"]["voiceFeedback"])

    def onToggleTranslation(self, evt):
        self.targetLanguageChoice.Enable(self.enableTranslationCb.GetValue())
        
    def onSave(self):
        sel_speech = self.speechLanguageChoice.GetSelection()
        if sel_speech != wx.NOT_FOUND and sel_speech < len(SPEECH_LANGUAGES):
            config.conf["voiceInput"]["speechLanguage"] = SPEECH_LANGUAGES[sel_speech][0]
            
        config.conf["voiceInput"]["enablePunctuation"] = self.enablePunctuationCb.GetValue()
        config.conf["voiceInput"]["enableTranslation"] = self.enableTranslationCb.GetValue()
        
        sel_target = self.targetLanguageChoice.GetSelection()
        if sel_target != wx.NOT_FOUND and sel_target < len(TARGET_LANGUAGES):
            config.conf["voiceInput"]["targetLanguage"] = TARGET_LANGUAGES[sel_target][0]
            
        config.conf["voiceInput"]["muteTeamTalk"] = self.muteTeamTalkCb.GetValue()
        config.conf["voiceInput"]["soundFeedback"] = self.soundFeedbackCb.GetValue()
        config.conf["voiceInput"]["voiceFeedback"] = self.voiceFeedbackCb.GetValue()
