"""
Storage Manager - Handles local data persistence for transcript history
"""

import json
import os
from datetime import datetime
from kivy.utils import platform


class StorageManager:
    """Manages local storage for transcript history"""

    def __init__(self):
        self.history = []
        self.data_dir = self._get_data_dir()
        self.history_file = os.path.join(self.data_dir, 'transcript_history.json')

    def _get_data_dir(self):
        """Get platform-appropriate data directory"""
        if platform == 'android':
            from android.storage import app_storage_path
            return app_storage_path()
        elif platform == 'ios':
            from pyobjus import autoclass
            NSSearchPathForDirectoriesInDomains = autoclass(
                'NSSearchPathForDirectoriesInDomains'
            )
            paths = NSSearchPathForDirectoriesInDomains(
                9, 1, True  # NSDocumentDirectory, NSUserDomainMask
            )
            return paths[0]
        else:
            # Desktop - use user home directory
            data_dir = os.path.join(os.path.expanduser('~'), '.multilang_transcriber')
            os.makedirs(data_dir, exist_ok=True)
            return data_dir

    def initialize(self):
        """Initialize storage and load existing history"""
        self.load_history()

    def save_transcript(self, audio_filename, detected_language, transcript, translations=None):
        """Save a transcript to history"""
        entry = {
            'id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'timestamp': datetime.now().isoformat(),
            'audio_filename': audio_filename,
            'detected_language': detected_language,
            'transcript': transcript,
            'translations': translations or {},
            'created_at': datetime.now().strftime('%b %d, %Y %I:%M %p')
        }
        self.history.insert(0, entry)  # newest first

        # Keep only last 50 entries
        if len(self.history) > 50:
            self.history = self.history[:50]

        self._save_to_file()
        return entry['id']

    def add_translation(self, transcript_id, target_language, translated_text):
        """Add translation to an existing transcript"""
        for entry in self.history:
            if entry['id'] == transcript_id:
                entry['translations'][target_language] = translated_text
                break
        self._save_to_file()

    def get_history(self):
        """Get all transcript history"""
        return self.history.copy()

    def delete_entry(self, transcript_id):
        """Delete a history entry"""
        self.history = [e for e in self.history if e['id'] != transcript_id]
        self._save_to_file()

    def clear_history(self):
        """Clear all history"""
        self.history = []
        self._save_to_file()

    def load_history(self):
        """Load history from file"""
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.history = []
        else:
            self.history = []

    def _save_to_file(self):
        """Save history to file"""
        try:
            os.makedirs(self.data_dir, exist_ok=True)
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"Storage error: {e}")

    def export_transcript(self, transcript_id, export_path=None):
        """Export a transcript to a text file"""
        for entry in self.history:
            if entry['id'] == transcript_id:
                content = f"Multi Language Audio Transcriber\n"
                content += f"{'=' * 40}\n"
                content += f"Date: {entry['created_at']}\n"
                content += f"File: {entry['audio_filename']}\n"
                content += f"Language: {entry['detected_language']}\n"
                content += f"{'=' * 40}\n\n"
                content += f"TRANSCRIPT:\n{entry['transcript']}\n"

                if entry.get('translations'):
                    content += f"\nTRANSLATIONS:\n"
                    for lang, text in entry['translations'].items():
                        content += f"\n[{lang.upper()}]:\n{text}\n"

                if export_path is None:
                    export_path = os.path.join(
                        self.data_dir,
                        f"transcript_{transcript_id}.txt"
                    )

                with open(export_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                return export_path
        return None
