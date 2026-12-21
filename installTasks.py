import os
import sys
import globalVars
import gui


def onInstall():
	if getattr(globalVars.appArgs, "secure", False):
		return

	addon_dir = os.path.dirname(os.path.abspath(__file__))
	plugin_dir = os.path.join(addon_dir, "globalPlugins", "voiceInput")
	added_path = False
	if plugin_dir not in sys.path:
		sys.path.insert(0, plugin_dir)
		added_path = True

	try:
		from donate import request_donations
		request_donations(gui.mainFrame)
	except Exception:
		pass
	finally:
		if added_path and plugin_dir in sys.path:
			sys.path.remove(plugin_dir)
