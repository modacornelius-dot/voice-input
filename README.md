# Voice Input for NVDA

* **Author:** CYBER ZEN
* **Version:** 1.0
* **Minimum NVDA Version:** 2019.3
* **Last Tested NVDA Version:** 2026.1
* **Compatibility:** Windows 7 / 8 / 10 / 11 (32-bit and 64-bit)

---

## Overview

**Voice Input** is a powerful and accessible NVDA add-on that enables seamless speech-to-text dictation across any Windows application. With built-in intelligent spoken punctuation parsing and real-time multi-language translation, you can speak naturally and have your words typed directly into the active input field.

---

## Features

* 🎤 **Universal Voice Dictation:** Dictate text directly into any focused edit field (Word, Notepad, browsers, chat apps, terminals, etc.) with a single keystroke.
* 🗣️ **Multi-Language Speech Recognition:** Choose your preferred input language from 15+ supported languages (English, Indonesian, Arabic, Chinese, French, German, Spanish, Japanese, Korean, Portuguese, Russian, Turkish, Vietnamese, Thai, etc.).
* ✍️ **Smart Spoken Punctuation Engine:** Automatically converts spoken punctuation words in both **English** and **Indonesian** into proper punctuation marks, with automatic sentence capitalization and spacing cleanup.
* 🌐 **Real-Time Translation:** Optionally translate transcribed speech into another language on the fly before typing it into your application.
* ⚙️ **Integrated NVDA Settings Panel:** Fully integrated into the native NVDA Settings dialog (`NVDA Menu -> Preferences -> Settings -> Voice Input`).
* 🔊 **Audio & Speech Feedback:** Plays intuitive sound beeps and NVDA speech announcements during recording start, stop, processing, and error states.

---

## Spoken Punctuation Reference

When the **Smart Punctuation** option is enabled, speaking any of the following terms will insert the corresponding symbol:

| Spoken Phrase (English / Indonesian) | Result Symbol |
| :--- | :--- |
| `comma` / `koma` | `,` |
| `period` / `full stop` / `dot` / `titik` | `.` |
| `question mark` / `tanda tanya` | `?` |
| `exclamation mark` / `tanda seru` | `!` |
| `colon` / `titik dua` | `:` |
| `semicolon` / `titik koma` | `;` |
| `open parenthesis` / `buka kurung` | `(` |
| `close parenthesis` / `tutup kurung` | `)` |
| `open quote` / `double quote` / `buka petik` | `"` |
| `close quote` / `tutup petik` | `"` |
| `single quote` / `petik satu` | `'` |
| `new line` / `newline` / `baris baru` | *New line / Enter* |
| `slash` / `garis miring` | `/` |
| `backslash` / `garis miring terbalik` | `\` |
| `underscore` / `garis bawah` | `_` |
| `hyphen` / `dash` / `minus` / `strip` | `-` |
| `plus` / `tambah` | `+` |
| `equals` / `sama dengan` | `=` |
| `percent` / `persen` | `%` |
| `asterisk` / `star` / `bintang` | `*` |
| `at sign` / `at` / `keong` | `@` |

---

## Keyboard Commands

* **`NVDA + Shift + D`**: Start / Stop voice dictation recording.

> **Tip:** You can customize this shortcut at any time via **NVDA Menu -> Preferences -> Input Gestures -> Voice Input category**.

---

## Settings & Configuration

To configure Voice Input:
1. Open the NVDA Menu (`NVDA + N`).
2. Navigate to **Preferences** -> **Settings** (`NVDA + Control + G`).
3. Select the **Voice Input** category from the list.

### Available Options:
* **Speech recognition language:** Select the language you will be speaking into the microphone.
* **Automatically convert spoken punctuation to symbols:** Enable or disable smart punctuation conversion.
* **Translate transcription to another language:** Enable automatic translation before typing.
* **Target translation language:** Select the language to which your speech should be translated.
* **Play sound feedback:** Toggle start/stop/success/error audio beeps.
* **Announce status messages with speech:** Toggle NVDA speech notification messages.

---

## System Requirements

* NVDA Screen Reader (2019.3 or later).
* Working microphone.
* Active Internet connection (required for speech recognition and translation services).

---

## Changelog

### Version 1.0 (Initial Release)
* Modular package architecture for high performance and clean code standard.
* Speech recognition powered by Google Speech API v2.
* Dual-language (English & Indonesian) smart punctuation parsing engine.
* Multi-language real-time translation support.
* Native NVDA Settings Panel and configurable Input Gestures.
