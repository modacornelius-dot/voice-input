# Voice Input for NVDA

* **Author:** CYBER ZEN
* **Version:** 1.0.3
* **Speech Engine:** OpenAI Whisper Large v3 (via Groq Cloud API)
* **Minimum NVDA Version:** 2019.3
* **Last Tested NVDA Version:** 2026.1
* **Compatibility:** Windows 7 / 8 / 10 / 11 (32-bit and 64-bit)

---

## Overview

**Voice Input** is an NVDA add-on that provides ultra-fast (<0.5s), focus-independent speech-to-text dictation with smart spoken punctuation parsing and real-time multi-language translation directly into any active Windows application.

### Key Accessibility Advantages:
1. **Focus-Preserving Direct Injection:** Injects transcribed text directly into the focused application control via low-level `SendInput`, without stealing focus or disturbing NVDA review cursors.
2. **Screen-Reader-Centric Spoken Punctuation:** Bilingual parser (English & Indonesian) translates spoken commands (e.g. `koma`, `titik`, `tanda tanya`, `comma`, `new line`) into proper symbols, complete with automatic capitalization and spacing formatting.
3. **Instant Translation:** Speak in your native language and have translated text immediately typed into any chat or document.
4. **State-of-the-Art Whisper Engine:** Powered by OpenAI Whisper Large v3 on Groq Cloud LPU hardware for sub-second recognition speed.
5. **User Key Management:** Users configure their own free Groq Cloud API key in NVDA Settings or click the built-in "Get free Groq API key..." button to open the console directly. Zero hardcoded developer credentials exist in the source code.
6. **One-Click Update Checker:** Integrated "Check for updates..." button in Voice Input Settings automatically checks the latest GitHub releases without leaving NVDA.

---

## Spoken Punctuation Reference

| Spoken Words (English / Indonesian) | Symbol Inserted |
| :--- | :---: |
| `period` / `full stop` / `dot` / `titik` | `.` |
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
| `asterisk` / `star` / `bintang` | `*` |
| `at sign` / `at` / `keong` | `@` |

---

## Keyboard Commands

* **`NVDA + Alt + V`**: Start / Stop voice dictation recording.

You can customize this shortcut at any time via **NVDA Menu -> Preferences -> Input Gestures -> Voice Input**.

---

## Getting Your Free Groq API Key (1-Minute Setup)

1. In NVDA, open **Preferences** -> **Settings** -> select **Voice Input** and click **Get free Groq API key...** (or visit [Groq Cloud Console](https://console.groq.com/keys)).
2. Sign in with your Google account.
3. Click **Create API Key**, enter any name, and copy your key (starts with `gsk_...`).
4. Paste your API key into the **Groq API key** field in Voice Input Settings and press **OK**.

---

## System Requirements

* NVDA Screen Reader 2019.3 or later.
* Working microphone.
* Active Internet connection.
