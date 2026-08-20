import threading
import winsound
import time
import config


def play_sound(sound_type):
    if not config.conf.get("voiceInput", {}).get("soundFeedback", True):
        return

    def _run():
        try:
            if sound_type == "start":
                winsound.Beep(880, 100)
                winsound.Beep(1200, 100)
            elif sound_type == "stop":
                winsound.Beep(600, 150)
            elif sound_type == "success":
                winsound.Beep(1200, 80)
                time.sleep(0.04)
                winsound.Beep(1500, 80)
            elif sound_type == "error":
                winsound.Beep(300, 200)
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()
