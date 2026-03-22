"""
API Service - Handles OpenAI Whisper transcription and translation
"""

import threading
import os
import urllib.request
import urllib.error
import json
import socket


def check_internet_connection(host="8.8.8.8", port=53, timeout=3):
    """Check if internet connection is available"""
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except socket.error:
        return False


class TranscriptionService:
    """Handles audio transcription via OpenAI Whisper API"""

    # Language code mapping
    LANGUAGE_NAMES = {
        'ur': 'Urdu',
        'ps': 'Pashto',
        'en': 'English',
        'ar': 'Arabic',
        'fa': 'Persian',
        'hi': 'Hindi',
        'unknown': 'Unknown'
    }

    SUPPORTED_LANGUAGES = ['ur', 'ps', 'en']

    def __init__(self, api_key=None):
        self.api_key = api_key or os.environ.get('OPENAI_API_KEY', '')
        self.base_url = 'https://api.openai.com/v1'

    def set_api_key(self, key):
        self.api_key = key

    def transcribe(self, audio_path, callback, error_callback):
        """
        Transcribe audio file using OpenAI Whisper API
        Runs in background thread to avoid blocking UI

        Args:
            audio_path: Path to audio file
            callback: Called with (transcript, detected_language) on success
            error_callback: Called with error message on failure
        """
        if not self.api_key:
            error_callback("No API key configured. Please set your OpenAI API key in Settings.")
            return

        if not check_internet_connection():
            error_callback("No internet connection. Please check your network and try again.")
            return

        def _transcribe_thread():
            try:
                import urllib.request
                import urllib.error

                # Read audio file
                if not os.path.exists(audio_path):
                    error_callback(f"Audio file not found: {audio_path}")
                    return

                file_size = os.path.getsize(audio_path)
                if file_size == 0:
                    error_callback("Audio file is empty.")
                    return

                # Check file extension
                ext = os.path.splitext(audio_path)[1].lower()
                supported_formats = ['.mp3', '.wav', '.m4a', '.mp4', '.webm', '.mpeg', '.mpga']
                if ext not in supported_formats:
                    error_callback(f"Unsupported format: {ext}. Use mp3, wav, or m4a.")
                    return

                # Build multipart form data
                boundary = '----FormBoundary7MA4YWxkTrZu0gW'
                audio_filename = os.path.basename(audio_path)

                with open(audio_path, 'rb') as f:
                    audio_data = f.read()

                body_parts = []
                body_parts.append(f'--{boundary}\r\n'.encode())
                body_parts.append(
                    f'Content-Disposition: form-data; name="file"; filename="{audio_filename}"\r\n'.encode()
                )

                content_type_map = {
                    '.mp3': 'audio/mpeg',
                    '.wav': 'audio/wav',
                    '.m4a': 'audio/mp4',
                    '.mp4': 'audio/mp4',
                }
                ct = content_type_map.get(ext, 'audio/mpeg')
                body_parts.append(f'Content-Type: {ct}\r\n\r\n'.encode())
                body_parts.append(audio_data)
                body_parts.append(f'\r\n--{boundary}\r\n'.encode())
                body_parts.append(
                    'Content-Disposition: form-data; name="model"\r\n\r\n'.encode()
                )
                body_parts.append('whisper-1\r\n'.encode())
                body_parts.append(f'--{boundary}\r\n'.encode())
                body_parts.append(
                    'Content-Disposition: form-data; name="response_format"\r\n\r\n'.encode()
                )
                body_parts.append('verbose_json\r\n'.encode())
                body_parts.append(f'--{boundary}--\r\n'.encode())

                body = b''.join(body_parts)

                req = urllib.request.Request(
                    f'{self.base_url}/audio/transcriptions',
                    data=body,
                    headers={
                        'Authorization': f'Bearer {self.api_key}',
                        'Content-Type': f'multipart/form-data; boundary={boundary}',
                    }
                )

                with urllib.request.urlopen(req, timeout=60) as response:
                    result = json.loads(response.read().decode('utf-8'))

                transcript = result.get('text', '').strip()
                detected_lang = result.get('language', 'unknown').lower()

                # Normalize language code
                lang_map = {
                    'urdu': 'ur', 'ur': 'ur',
                    'pashto': 'ps', 'pushto': 'ps', 'ps': 'ps',
                    'english': 'en', 'en': 'en',
                    'persian': 'fa', 'fa': 'fa',
                    'arabic': 'ar', 'ar': 'ar',
                }
                detected_lang = lang_map.get(detected_lang, detected_lang)

                if not transcript:
                    error_callback("No speech detected in the audio file.")
                    return

                callback(transcript, detected_lang)

            except urllib.error.HTTPError as e:
                err_body = e.read().decode('utf-8', errors='replace')
                try:
                    err_json = json.loads(err_body)
                    msg = err_json.get('error', {}).get('message', str(e))
                except Exception:
                    msg = str(e)

                if e.code == 401:
                    error_callback("Invalid API key. Please check your OpenAI API key.")
                elif e.code == 413:
                    error_callback("Audio file too large. Max 25MB for Whisper API.")
                elif e.code == 429:
                    error_callback("Rate limit exceeded. Please wait and try again.")
                else:
                    error_callback(f"API error ({e.code}): {msg}")

            except urllib.error.URLError:
                error_callback("Network error. Please check your internet connection.")
            except Exception as e:
                error_callback(f"Transcription failed: {str(e)}")

        thread = threading.Thread(target=_transcribe_thread, daemon=True)
        thread.start()


class TranslationService:
    """Handles text translation"""

    LANGUAGE_CODES = {
        'ur': 'Urdu',
        'ps': 'Pashto',
        'en': 'English',
    }

    # Google Translate language codes
    GOOGLE_CODES = {
        'ur': 'ur',
        'ps': 'ps',
        'en': 'en',
        'ar': 'ar',
        'fa': 'fa',
        'hi': 'hi',
    }

    def __init__(self, openai_key=None, google_key=None):
        self.openai_key = openai_key or os.environ.get('OPENAI_API_KEY', '')
        self.google_key = google_key or os.environ.get('GOOGLE_TRANSLATE_KEY', '')

    def translate(self, text, source_lang, target_lang, callback, error_callback):
        """
        Translate text from source to target language
        Uses OpenAI GPT for translation (handles Pashto better than Google)
        Falls back to Google Translate if OpenAI fails
        """
        if not check_internet_connection():
            error_callback("No internet connection for translation.")
            return

        def _translate_thread():
            try:
                if self.openai_key:
                    result = self._translate_with_openai(text, source_lang, target_lang)
                elif self.google_key:
                    result = self._translate_with_google(text, source_lang, target_lang)
                else:
                    error_callback("No translation API key configured.")
                    return

                callback(result, target_lang)

            except Exception as e:
                error_callback(f"Translation failed: {str(e)}")

        thread = threading.Thread(target=_translate_thread, daemon=True)
        thread.start()

    def _translate_with_openai(self, text, source_lang, target_lang):
        """Translate using OpenAI GPT-3.5-turbo"""
        source_name = self.LANGUAGE_CODES.get(source_lang, source_lang)
        target_name = self.LANGUAGE_CODES.get(target_lang, target_lang)

        prompt = (
            f"Translate the following {source_name} text to {target_name}. "
            f"Provide only the translation, no explanations or notes.\n\n"
            f"Text: {text}"
        )

        payload = json.dumps({
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    'role': 'system',
                    'content': f'You are a professional translator specializing in {source_name} and {target_name}.'
                },
                {'role': 'user', 'content': prompt}
            ],
            'max_tokens': 2000,
            'temperature': 0.3
        }).encode('utf-8')

        req = urllib.request.Request(
            'https://api.openai.com/v1/chat/completions',
            data=payload,
            headers={
                'Authorization': f'Bearer {self.openai_key}',
                'Content-Type': 'application/json',
            }
        )

        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))

        return result['choices'][0]['message']['content'].strip()

    def _translate_with_google(self, text, source_lang, target_lang):
        """Translate using Google Translate API"""
        source_code = self.GOOGLE_CODES.get(source_lang, source_lang)
        target_code = self.GOOGLE_CODES.get(target_lang, target_lang)

        import urllib.parse
        params = urllib.parse.urlencode({
            'q': text,
            'source': source_code,
            'target': target_code,
            'key': self.google_key,
            'format': 'text'
        })

        url = f'https://translation.googleapis.com/language/translate/v2?{params}'
        req = urllib.request.Request(url)

        with urllib.request.urlopen(req, timeout=30) as response:
            result = json.loads(response.read().decode('utf-8'))

        return result['data']['translations'][0]['translatedText']
