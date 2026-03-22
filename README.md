# 🎙 Multi Language Audio Transcriber

A modern Android app built with Python (Kivy) that transcribes and translates audio in **Urdu**, **Pashto**, and **English** using the OpenAI Whisper API.

---

## 📁 Project Structure

```
multi_lang_transcriber/
├── main.py                      # App entry point
├── buildozer.spec               # Android build config
├── requirements.txt             # Python dependencies
│
├── screens/
│   ├── home_screen.py           # Landing screen with file upload
│   ├── transcribe_screen.py     # Processing/loading screen
│   ├── result_screen.py         # Transcript + translation screen
│   └── history_screen.py        # Saved transcripts history
│
├── components/
│   └── widgets.py               # Custom UI: buttons, cards, animations
│
├── utils/
│   ├── theme.py                 # Dark/light theme manager
│   ├── storage.py               # Local history persistence
│   └── api_service.py           # OpenAI Whisper + translation API
│
└── assets/                      # Icons, splash screen (optional)
```

---

## 🚀 Quick Start (Desktop Testing)

### Prerequisites

```bash
# Install Python 3.9+
python --version

# Install dependencies
pip install kivy plyer requests
```

### Run on Desktop

```bash
cd multi_lang_transcriber
python main.py
```

---

## 🔑 API Keys Required

### 1. OpenAI API Key (Required)
- Go to: https://platform.openai.com/api-keys
- Create a new key
- Enter it in the app's **API Key** field on the home screen

**Used for:**
- 🎙 Audio transcription (Whisper API)
- 🌐 Translation (GPT-3.5-turbo)

### 2. Google Translate API Key (Optional Alternative)
- Go to: https://console.cloud.google.com/
- Enable "Cloud Translation API"
- Set: `GOOGLE_TRANSLATE_KEY=your_key` in environment

---

## 📱 Building Android APK

### Step 1 — Install Buildozer

```bash
# Ubuntu/Debian (recommended for builds)
sudo apt update
sudo apt install -y python3-pip git openjdk-17-jdk unzip zip

pip install buildozer cython
```

### Step 2 — Install Android dependencies

```bash
sudo apt install -y autoconf libtool libffi-dev libssl-dev \
    zlib1g-dev libltdl-dev libpng-dev libfreetype6-dev \
    libharfbuzz-dev libicu-dev cmake ninja-build
```

### Step 3 — Build Debug APK

```bash
cd multi_lang_transcriber

# First build (downloads Android SDK/NDK ~2GB, takes 15-30 min)
buildozer android debug

# APK will be at:
# bin/multilang_transcriber-1.0.0-arm64-v8a-debug.apk
```

### Step 4 — Install on Device

```bash
# Via ADB (USB debugging enabled on phone)
adb install bin/multilang_transcriber-*.apk

# OR copy APK to phone and install manually
```

### Step 5 — Build Release APK (for Play Store)

```bash
buildozer android release

# Sign the APK:
keytool -genkey -v -keystore my-release-key.jks \
    -keyalg RSA -keysize 2048 -validity 10000 -alias mykey

jarsigner -verbose -sigalg SHA256withRSA -digestalg SHA-256 \
    -keystore my-release-key.jks \
    bin/multilang_transcriber-*.apk mykey

zipalign -v 4 \
    bin/multilang_transcriber-*.apk \
    bin/multilang_transcriber-signed.apk
```

---

## 🎨 App Features

### 🏠 Home Screen
- App title and language pills (Urdu / Pashto / English)
- OpenAI API key input field (stored locally, never shared)
- File picker: tap the upload zone to select MP3/WAV/M4A
- "Start Transcription" button (enabled after file selection)
- History button (top right)
- Dark/light mode toggle

### ⚙️ Transcription Screen
- Animated loading spinner with pulsing ring
- Audio waveform animation
- Status messages: "Uploading → Transcribing → Detecting Language"
- Cancel button

### 📄 Result Screen
- **Detected Language badge** (🇵🇰 Urdu / 🏔️ Pashto / 🇺🇸 English)
- Audio filename displayed
- Full transcript with word count
- **Translate To** buttons (language-specific options):
  - Urdu → English, Pashto
  - English → Urdu, Pashto
  - Pashto → Urdu, English
- Translation displayed below with language badge
- **Copy** / **Save** / **Share** action buttons
- RTL text support for Urdu/Arabic

### 📋 History Screen
- List of all past transcriptions
- Language badge, date, filename for each entry
- Preview of transcript text
- Translation count indicator
- Delete individual entries
- Clear all history

---

## 🌐 API Details

### OpenAI Whisper (Transcription)
```
Endpoint: POST https://api.openai.com/v1/audio/transcriptions
Model: whisper-1
Response: verbose_json (includes language detection)
Max file size: 25MB
Formats: mp3, wav, m4a, mp4, webm
```

### OpenAI GPT-3.5 (Translation)
```
Endpoint: POST https://api.openai.com/v1/chat/completions
Model: gpt-3.5-turbo
Used for: Urdu ↔ Pashto ↔ English translation
Pashto support is better with GPT than Google Translate
```

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| `kivy not found` | `pip install kivy` |
| File picker crash on desktop | Install tkinter: `sudo apt install python3-tk` |
| API key error | Verify key at platform.openai.com/api-keys |
| Build fails | Check Java 17: `java -version` |
| APK won't install | Enable "Install from unknown sources" on phone |
| Pashto not detected | Whisper may detect as Dari/Pashto variant — translation still works |

---

## 📋 Supported Audio Formats

| Format | Extension | Notes |
|--------|-----------|-------|
| MP3 | `.mp3` | Most common, recommended |
| WAV | `.wav` | Uncompressed, large files |
| M4A | `.m4a` | iPhone default format |

**Max file size**: 25MB (Whisper API limit)

---

## 🔒 Privacy

- API key stored locally on device only
- Audio sent to OpenAI Whisper API for transcription
- Transcripts stored in local app storage
- No data sent to third parties except OpenAI/Google APIs

---

## 📄 License

MIT License — Free to use and modify.
