"""
Multi Language Audio Transcriber
Main entry point for the Kivy Android application
"""

import os
os.environ['KIVY_NO_CONSOLELOG'] = '0'

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, FadeTransition
from kivy.core.window import Window
from kivy.utils import platform
from kivy.clock import Clock

from screens.home_screen import HomeScreen
from screens.transcribe_screen import TranscribeScreen
from screens.result_screen import ResultScreen
from screens.history_screen import HistoryScreen
from utils.theme import ThemeManager
from utils.storage import StorageManager

# Set window size for desktop testing
if platform not in ('android', 'ios'):
    Window.size = (400, 750)


class MultiLangTranscriberApp(App):
    """Main Application Class"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.theme = ThemeManager()
        self.storage = StorageManager()
        self.title = "Multi Language Audio Transcriber"

    def build(self):
        """Build and return the root widget"""
        # Apply initial theme
        self.theme.apply_theme(Window)

        # Create screen manager with fade transition
        sm = ScreenManager(transition=FadeTransition(duration=0.3))

        # Add all screens
        sm.add_widget(HomeScreen(name='home'))
        sm.add_widget(TranscribeScreen(name='transcribe'))
        sm.add_widget(ResultScreen(name='result'))
        sm.add_widget(HistoryScreen(name='history'))

        return sm

    def on_start(self):
        """Called when app starts"""
        self.storage.initialize()

    def on_pause(self):
        """Allow app to pause on Android"""
        return True

    def on_resume(self):
        """Resume app"""
        pass


if __name__ == '__main__':
    MultiLangTranscriberApp().run()
