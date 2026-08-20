import json
import urllib.request
import urllib.parse
import urllib.error


def translate_to_target(text, source_lang, target_lang):
    if not text or not target_lang:
        return text
    sl = source_lang.split("-")[0]
    if sl == target_lang:
        return text

    url = (
        "https://translate.googleapis.com/translate_a/single?client=gtx"
        f"&sl={sl}&tl={target_lang}&dt=t&q=" + urllib.parse.quote(text)
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        content = response.read().decode("utf-8")
        data = json.loads(content)
        translated_segments = []
        if isinstance(data, list) and len(data) > 0 and isinstance(data[0], list):
            for seg in data[0]:
                if isinstance(seg, list) and len(seg) > 0 and seg[0]:
                    translated_segments.append(seg[0])
        if translated_segments:
            return "".join(translated_segments)
    return text
