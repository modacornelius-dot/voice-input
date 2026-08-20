import re

PUNCTUATION_RULES = [
    (r'\b(question mark|tanda tanya)\b', '?'),
    (r'\b(exclamation mark|exclamation point|tanda seru)\b', '!'),
    (r'\b(colon|titik dua)\b', ':'),
    (r'\b(semicolon|titik koma)\b', ';'),
    (r'\b(open parenthesis|open bracket|kurung buka|buka kurung)\b', '('),
    (r'\b(close parenthesis|close bracket|kurung tutup|tutup kurung)\b', ')'),
    (r'\b(open quote|double quote|quotes|buka petik|buka kutip|tanda petik|tanda kutip|kutip dua)\b', '"'),
    (r'\b(close quote|tutup petik|tutup kutip)\b', '"'),
    (r'\b(single quote|petik satu|kutip satu)\b', "'"),
    (r'\b(new line|newline|baris baru|paragraf baru|ganti baris)\b', '\n'),
    (r'\b(slash|forward slash|garis miring)\b', '/'),
    (r'\b(backslash|garis miring terbalik)\b', '\\\\'),
    (r'\b(underscore|garis bawah)\b', '_'),
    (r'\b(hyphen|dash|minus|strip|tanda hubung)\b', '-'),
    (r'\b(plus|tambah)\b', '+'),
    (r'\b(equals|equal to|sama dengan)\b', '='),
    (r'\b(percent|persen)\b', '%'),
    (r'\b(asterisk|star|bintang)\b', '*'),
    (r'\b(at sign|at|keong)\b', '@'),
    (r'\b(comma|koma)\b', ','),
    (r'\b(period|full stop|dot|titik)\b', '.')
]


def apply_punctuations(text):
    if not text:
        return text

    for pat, rep in PUNCTUATION_RULES:
        text = re.sub(pat, rep, text, flags=re.IGNORECASE)

    text = re.sub(r'\s+([,.:;?!%)_\]\}])', r'\1', text)
    text = re.sub(r'([(\[{])\s+', r'\1', text)

    text = re.sub(r'[,.\s]+\?', '?', text)
    text = re.sub(r'[,.\s]+!', '!', text)
    text = re.sub(r'[,.\s]+:', ':', text)
    text = re.sub(r'[,.\s]+;', ';', text)
    text = re.sub(r'\?+[\.,]+', '?', text)
    text = re.sub(r'!+[\.,]+', '!', text)
    text = re.sub(r',\s*,+', ',', text)
    text = re.sub(r'\.\s*\.+', '.', text)
    text = re.sub(r',\s*\.', '.', text)
    text = re.sub(r'\.\s*,', '.', text)

    text = re.sub(r'([,.:;?!])([a-zA-Z0-9])', r'\1 \2', text)
    text = re.sub(r'[ \t]+\n', '\n', text)
    text = re.sub(r'\n[ \t]+', '\n', text)
    text = re.sub(r'[ \t]{2,}', ' ', text)

    text = re.sub(r'\bguw\b', 'gua', text)
    text = re.sub(r'\bGuw\b', 'Gua', text)
    text = re.sub(r'\bGUW\b', 'GUA', text)
    text = re.sub(r'\bgue\b', 'gua', text)
    text = re.sub(r'\bGue\b', 'Gua', text)
    text = re.sub(r'\bGUE\b', 'GUA', text)

    text = re.sub(r'^[,\.\?!:;\s]+', '', text)

    def _capitalize_sentences(s):
        chunks = re.split(r'([.?!]\s+|\n+)', s)
        result = []
        for i, chunk in enumerate(chunks):
            if i % 2 == 0:
                if chunk:
                    result.append(chunk[0].upper() + chunk[1:] if len(chunk) > 1 else chunk.upper())
                else:
                    result.append('')
            else:
                result.append(chunk)
        return ''.join(result)

    text = _capitalize_sentences(text)
    return text.strip()
