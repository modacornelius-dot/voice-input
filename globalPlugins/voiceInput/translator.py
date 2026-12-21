import json
import urllib.request
import urllib.parse
import urllib.error


def translate_to_target(text, source_lang, target_lang):
	if not text or not target_lang:
		return text
	sl = source_lang.split("-")[0].lower() if source_lang else "auto"
	tl = target_lang.lower()
	if sl != "auto" and sl == tl:
		return text

	try:
		url = (
			"https://clients5.google.com/translate_a/t?client=dict-chrome-ex"
			f"&sl={sl}&tl={tl}&q=" + urllib.parse.quote(text)
		)
		req = urllib.request.Request(
			url,
			headers={
				"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
			}
		)
		with urllib.request.urlopen(req, timeout=8) as response:
			content = response.read().decode("utf-8")
			data = json.loads(content)
			if isinstance(data, list):
				translated = " ".join(str(s) for s in data if s)
				if translated:
					return translated
			elif isinstance(data, str) and data:
				return data
	except Exception:
		pass

	try:
		mm_sl = "autodetect" if sl == "auto" else sl
		url = f"https://api.mymemory.translated.net/get?q={urllib.parse.quote(text)}&langpair={mm_sl}|{tl}"
		req = urllib.request.Request(
			url,
			headers={
				"User-Agent": "Mozilla/5.0"
			}
		)
		with urllib.request.urlopen(req, timeout=8) as response:
			data = json.loads(response.read().decode("utf-8"))
			translated = data.get("responseData", {}).get("translatedText")
			if translated:
				return translated
	except Exception:
		pass

	return text
