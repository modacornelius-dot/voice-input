import os
import threading
import urllib.error

import globalPluginHandler
import gui
import config
import ui
import core

from .settings import VoiceInputSettingsPanel, confspec
from .sound import play_sound
from .keyboard import type_text, send_shortcut_combo
from .punctuation import apply_punctuations
from .translator import translate_to_target
from .recognizer import SpeechRecognizer

config.conf.spec["voiceInput"] = confspec

def notify(msg):
    if config.conf["voiceInput"]["voiceFeedback"]:
        core.callLater(0, ui.message, msg)

class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    scriptCategory = "Voice Input"
    
    __gestures = {
        "kb:nvda+shift+d": "toggleDictation"
    }
    
    def __init__(self):
        super(GlobalPlugin, self).__init__()
        gui.settingsDialogs.NVDASettingsDialog.categoryClasses.append(VoiceInputSettingsPanel)
        self.recognizer = SpeechRecognizer()
        self.is_tt_muted = False
        self.lock = threading.Lock()
        
    def terminate(self):
        if self.is_tt_muted:
            try:
                send_shortcut_combo()
                self.is_tt_muted = False
            except Exception:
                pass
        try:
            gui.settingsDialogs.NVDASettingsDialog.categoryClasses.remove(VoiceInputSettingsPanel)
        except (ValueError, AttributeError):
            pass
        super(GlobalPlugin, self).terminate()
        
    def script_toggleDictation(self, gesture):
        with self.lock:
            if not self.recognizer.is_recording:
                self.start_recording()
            else:
                self.stop_recording()
                
    script_toggleDictation.__doc__ = "Starts or stops voice dictation recording."
    
    def start_recording(self):
        try:
            if config.conf["voiceInput"]["muteTeamTalk"]:
                send_shortcut_combo()
                self.is_tt_muted = True
            self.recognizer.start()
            play_sound("start")
            notify("Recording started.")
        except Exception as e:
            if self.is_tt_muted:
                send_shortcut_combo()
                self.is_tt_muted = False
            play_sound("error")
            notify(str(e))
            
    def stop_recording(self):
        play_sound("stop")
        notify("Processing...")
        wav_path = self.recognizer.stop()
        if config.conf["voiceInput"]["muteTeamTalk"] and self.is_tt_muted:
            send_shortcut_combo()
            self.is_tt_muted = False
        threading.Thread(target=self._process_transcription, args=(wav_path,), daemon=True).start()
        
    def _process_transcription(self, wav_path):
        if not wav_path or not os.path.exists(wav_path):
            return
            
        try:
            speech_lang = config.conf["voiceInput"]["speechLanguage"]
            transcript = self.recognizer.transcribe(wav_path, speech_lang=speech_lang)
            
            if not transcript:
                play_sound("error")
                notify("Voice not recognized.")
                return
                
            if config.conf["voiceInput"]["enablePunctuation"]:
                transcript = apply_punctuations(transcript)
                
            if config.conf["voiceInput"]["enableTranslation"]:
                target_lang = config.conf["voiceInput"]["targetLanguage"]
                transcript = translate_to_target(transcript, speech_lang, target_lang)
                
            play_sound("success")
            type_text(transcript)
            
        except urllib.error.URLError:
            play_sound("error")
            notify("Internet connection error.")
        except ValueError as e:
            play_sound("error")
            notify(str(e))
        except Exception as e:
            play_sound("error")
            notify(f"Error: {str(e)}")
        finally:
            try:
                if os.path.exists(wav_path):
                    os.remove(wav_path)
            except Exception:
                pass
