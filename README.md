# Voice Input for NVDA

* **Author:** CYBER ZEN
* **Version:** 1.0.4
* **Supported Speech Providers:** Groq Cloud, Google Gemini, OpenAI, Deepgram, and any Custom OpenAI-Compatible API
* **Minimum NVDA Version:** 2019.3
* **Last Tested NVDA Version:** 2026.2
* **Compatibility:** Windows 7 / 8 / 10 / 11 (32-bit and 64-bit)

---

## Overview

**Voice Input** is an NVDA add-on that provides ultra-fast, focus-independent speech-to-text dictation with smart spoken punctuation parsing and real-time multi-language translation directly into any active Windows application.

### What's New in v1.0.4:
* **Multi-Provider API Support:** No longer limited to Groq! Use **Groq Cloud** (`whisper-large-v3-turbo` / `whisper-large-v3`), **Google Gemini** (`gemini-2.5-flash` / `gemini-2.0-flash`), **OpenAI** (`gpt-4o-mini-transcribe` / `gpt-4o-transcribe` / `whisper-1`), **Deepgram** (`nova-3` / `nova-2`), or **any Custom OpenAI-compatible API** (Together AI, Fireworks, Mistral, local Faster-Whisper, etc.).
* **Auto-Detect Speech Language:** Dictate naturally in any language without switching language settings manually.
* **New Quick Shortcuts:** Cancel active recording (`NVDA+Alt+Shift+V`), toggle real-time translation (`NVDA+Alt+Shift+T`), and copy the last transcription to clipboard (`NVDA+Alt+Shift+C`).
* **English Punctuation & Error Fixes:** Fixed a bug where the English word `at` was replaced with `@`, and improved API error reporting so provider error details are announced clearly.

### Key Accessibility Advantages:
1. **Focus-Preserving Direct Injection:** Injects transcribed text directly into the focused application control via low-level `SendInput`, without stealing focus or disturbing NVDA review cursors.
2. **Screen-Reader-Centric Spoken Punctuation:** Bilingual parser (English & Indonesian) translates spoken commands (e.g. `koma`, `titik`, `tanda tanya`, `comma`, `new line`) into proper symbols, complete with automatic capitalization and spacing formatting.
3. **Instant Translation:** Speak in your native language and have translated text immediately typed into any chat or document.
4. **Flexible AI Provider & Model Selection:** Switch providers and models anytime in NVDA Settings while keeping each provider's API key saved separately.
5. **One-Click Update Checker:** Integrated "Check for updates..." button in Voice Input Settings automatically checks the latest GitHub releases without leaving NVDA.

---

## Spoken Punctuation Reference

| Spoken Words (English / Indonesian) | Symbol Inserted |
| :--- | :---: |
| `period` / `full stop` / `titik` | `.` |
| `comma` / `koma` | `,` |
| `question mark` / `tanda tanya` | `?` |
| `exclamation mark` / `tanda seru` | `!` |
| `colon` / `titik dua` | `:` |
| `semicolon` / `titik koma` | `;` |
| `open parenthesis` / `buka kurung` | `(` |
| `close parenthesis` / `tutup kurung` | `)` |
| `open quote` / `buka petik` / `kutip dua` | `"` |
| `close quote` / `tutup petik` | `"` |
| `single quote` / `petik satu` / `kutip satu` | `'` |
| `new line` / `baris baru` / `paragraf baru` | `\n` |
| `slash` / `garis miring` | `/` |
| `backslash` / `garis miring terbalik` | `\` |
| `underscore` / `garis bawah` | `_` |
| `hyphen` / `dash` / `minus` / `strip` | `-` |
| `plus` / `tambah` | `+` |
| `equals` / `sama dengan` | `=` |
| `percent` / `persen` | `%` |
| `asterisk` / `bintang` | `*` |
| `at sign` / `tanda at` / `keong` | `@` |

---

## Keyboard Commands

* **`NVDA + Alt + V`**: Start / Stop voice dictation recording.
* **`NVDA + Alt + Shift + V`**: Cancel active recording without transcribing.
* **`NVDA + Alt + Shift + T`**: Toggle real-time translation on or off.
* **`NVDA + Alt + Shift + C`**: Copy the last dictated transcription to the clipboard.

You can customize any shortcut at any time via **NVDA Menu -> Preferences -> Input Gestures -> Voice Input**.

---

## Quick Setup (1-Minute Configuration)

1. In NVDA, open **Preferences** -> **Settings** -> select **Voice Input**.
2. Choose your preferred **Speech recognition provider** (Groq Cloud, Google Gemini, OpenAI, Deepgram, or Custom OpenAI-Compatible API) and **Speech model**.
3. Click **Get API key...** to open the provider's console, create a key, paste it into the **API key** field, and press **OK**.
   * Groq Cloud and Google Gemini require an API key even when using a free tier.
   * For **Custom OpenAI-Compatible API**, enter your endpoint URL (e.g. `https://api.fireworks.ai/inference/v1/audio/transcriptions` or `http://localhost:8000/v1/audio/transcriptions`) and custom model name.

---

## Support & Donations

Voice Input is completely free and open-source. If this add-on helps your daily work or studies, consider supporting ongoing development:

* **Donate Worldwide (PayPal, Visa/Mastercard, Google Pay, Apple Pay, & Local E-Wallets):** [https://sociabuzz.com/corneliusmoda/tribe](https://sociabuzz.com/corneliusmoda/tribe)
* **Direct Contact (for donations or inquiries):**
  * **WhatsApp:** [+62 896-2603-0498](https://wa.me/6289626030498)
  * **Email:** [modacornelius@gmail.com](mailto:modacornelius@gmail.com)

---

## System Requirements

* NVDA Screen Reader 2019.3 or later.
* Working microphone.
* Active Internet connection (or local OpenAI-compatible Whisper server).

## Translating the add-on

The interface uses NVDA's gettext translation system. Open
`locale/uk/LC_MESSAGES/nvda.po` in Poedit to translate into Ukrainian, or
use `locale/voiceInput.pot` to create a catalog for another language.
Keep named placeholders (such as `{version}`) and keyboard mnemonics (`&`)
in the translated messages. Save the catalog and compile it as `nvda.mo`
in the same `locale/<language>/LC_MESSAGES/` folder. NVDA uses the current
interface language and falls back to English for untranslated messages.

Translate the add-on name and description in `locale/<language>/manifest.ini`
(see the Ukrainian localization). For the help file, translate `doc/en/readme.html`
and save it under `doc/<language>/readme.html`.

To update the gettext template and merge the Ukrainian catalog from the
repository root, run the following commands with GNU gettext:

```powershell
xgettext --language=Python --from-code=UTF-8 --keyword=_ --add-comments=Translators: --package-name=voiceInput --package-version=1.0.4 --copyright-holder="CYBER ZEN" --output=locale/voiceInput.pot globalPlugins/voiceInput/__init__.py globalPlugins/voiceInput/settings.py globalPlugins/voiceInput/recognizer.py globalPlugins/voiceInput/donate.py
msgmerge --update --backup=none locale/uk/LC_MESSAGES/nvda.po locale/voiceInput.pot
msgfmt --check-format --output-file=locale/uk/LC_MESSAGES/nvda.mo locale/uk/LC_MESSAGES/nvda.po
```
