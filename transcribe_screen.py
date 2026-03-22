"""
Transcribe Screen - Handles transcription process with loading animation
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Rectangle, Ellipse, Line
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from kivy.app import App

from components.widgets import (
    LoadingSpinner, AudioWaveWidget, Card, Toast, GradientButton
)
from utils.api_service import TranscriptionService, check_internet_connection
import os


def hex_c(h):
    return get_color_from_hex(h)


class TranscribeScreen(Screen):
    """Processing screen with loading animation"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.audio_path = None
        self.api_key = None
        self._service = None
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        # Background
        with root.canvas.before:
            Color(*hex_c('#0A0E1A'))
            self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(
            pos=lambda *a: setattr(self._bg, 'pos', root.pos),
            size=lambda *a: setattr(self._bg, 'size', root.size)
        )

        # Center container
        center = BoxLayout(
            orientation='vertical',
            size_hint=(0.9, None),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            spacing=dp(28),
        )
        center.bind(minimum_height=center.setter('height'))

        # ── Main card ──────────────────────────────────────────────
        self.main_card = Card(
            orientation='vertical',
            size_hint=(1, None),
            height=dp(380),
            padding=[dp(30), dp(30)],
            spacing=dp(20),
        )
        self.main_card.bg_color = hex_c('#111827')

        # Status icon area
        icon_area = FloatLayout(size_hint_y=None, height=dp(100))

        # Outer pulse ring
        self.pulse_ring = FloatLayout(
            size_hint=(None, None),
            size=(dp(100), dp(100)),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        with self.pulse_ring.canvas.before:
            Color(*hex_c('#3B82F6')[:3], 0.15)
            Ellipse(pos=(0, 0), size=(dp(100), dp(100)))
        icon_area.add_widget(self.pulse_ring)

        # Spinner
        self.spinner = LoadingSpinner(
            size_hint=(None, None),
            size=(dp(80), dp(80)),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            color=hex_c('#3B82F6'),
        )
        icon_area.add_widget(self.spinner)

        # Center mic icon
        self.center_icon = Label(
            text='🎙',
            font_size=sp(36),
            size_hint=(None, None),
            size=(dp(50), dp(50)),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
        )
        icon_area.add_widget(self.center_icon)

        self.main_card.add_widget(icon_area)

        # Status title
        self.status_title = Label(
            text='[b]Analyzing Audio...[/b]',
            markup=True,
            font_size=sp(20),
            color=hex_c('#F0F4FF'),
            halign='center',
            size_hint_y=None,
            height=dp(36),
        )
        self.main_card.add_widget(self.status_title)

        # Status subtitle
        self.status_sub = Label(
            text='Connecting to AI service',
            font_size=sp(14),
            color=hex_c('#8B9ABB'),
            halign='center',
            size_hint_y=None,
            height=dp(28),
        )
        self.main_card.add_widget(self.status_sub)

        # Wave animation
        self.wave = AudioWaveWidget(
            size_hint_y=None,
            height=dp(60),
            bar_color=hex_c('#3B82F6'),
        )
        self.main_card.add_widget(self.wave)

        # File info
        self.file_label = Label(
            text='',
            font_size=sp(12),
            color=hex_c('#4A5568'),
            halign='center',
            size_hint_y=None,
            height=dp(24),
        )
        self.main_card.add_widget(self.file_label)

        # Progress dots
        self.dots_label = Label(
            text='● ● ●',
            font_size=sp(16),
            color=hex_c('#3B82F6'),
            halign='center',
            size_hint_y=None,
            height=dp(28),
        )
        self.main_card.add_widget(self.dots_label)

        center.add_widget(self.main_card)

        # Cancel button
        cancel_btn = Button(
            text='Cancel',
            font_size=sp(15),
            color=hex_c('#8B9ABB'),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(120), dp(44)),
        )
        cancel_btn.bind(on_press=self._cancel)

        cancel_wrap = BoxLayout(size_hint_y=None, height=dp(44))
        cancel_wrap.add_widget(Widget())
        cancel_wrap.add_widget(cancel_btn)
        cancel_wrap.add_widget(Widget())
        center.add_widget(cancel_wrap)

        root.add_widget(center)
        self.add_widget(root)

    def on_enter(self):
        """Called when screen becomes active"""
        self._start_animations()
        self._begin_transcription()

    def on_leave(self):
        """Called when screen is left"""
        self._stop_animations()

    def _start_animations(self):
        """Start loading animations"""
        self.spinner.start()
        self.wave.start()
        self._pulse_animation()
        self._dots_animation()

    def _stop_animations(self):
        """Stop all animations"""
        self.spinner.stop()
        self.wave.stop()
        Animation.cancel_all(self.pulse_ring)
        Animation.cancel_all(self.dots_label)

    def _pulse_animation(self):
        """Animate the pulse ring"""
        anim = (
            Animation(opacity=0.6, d=0.8) +
            Animation(opacity=0.15, d=0.8)
        )
        anim.repeat = True
        anim.start(self.pulse_ring)

    def _dots_animation(self):
        """Animate status dots"""
        dots_states = ['●  ○  ○', '●  ●  ○', '●  ●  ●', '○  ○  ○']
        self._dot_index = 0

        def _next_dot(dt):
            if self.manager and self.manager.current == 'transcribe':
                self.dots_label.text = dots_states[self._dot_index % len(dots_states)]
                self._dot_index += 1
                Clock.schedule_once(_next_dot, 0.5)

        Clock.schedule_once(_next_dot, 0.5)

    def _begin_transcription(self):
        """Start the transcription process"""
        if not self.audio_path:
            self._show_error('No audio file selected.')
            return

        filename = os.path.basename(self.audio_path)
        short = filename if len(filename) <= 30 else filename[:27] + '...'
        self.file_label.text = f'📄 {short}'

        # Check internet
        if not check_internet_connection():
            self._show_error('No internet connection.\nPlease check your network.')
            return

        # Update status
        self._set_status('Uploading Audio...', 'Sending to Whisper AI')

        # Start transcription
        service = TranscriptionService(api_key=self.api_key)
        Clock.schedule_once(
            lambda dt: service.transcribe(
                self.audio_path,
                callback=self._on_transcription_success,
                error_callback=self._on_transcription_error
            ),
            0.8  # Small delay for UI to settle
        )

        # Cycle through status messages
        Clock.schedule_once(lambda dt: self._set_status(
            'Transcribing Audio...', 'AI is processing your audio'
        ), 3)
        Clock.schedule_once(lambda dt: self._set_status(
            'Detecting Language...', 'Identifying spoken language'
        ), 7)
        Clock.schedule_once(lambda dt: self._set_status(
            'Finalizing...', 'Almost done!'
        ), 12)

    def _set_status(self, title, subtitle):
        """Update status display"""
        if self.manager and self.manager.current == 'transcribe':
            self.status_title.text = f'[b]{title}[/b]'
            self.status_sub.text = subtitle

    def _on_transcription_success(self, transcript, detected_language):
        """Handle successful transcription"""
        def _navigate(dt):
            self._stop_animations()

            # Store result in app
            app = App.get_running_app()
            app.current_transcript = transcript
            app.current_language = detected_language
            app.current_audio_path = self.audio_path

            # Go to result screen
            result_screen = self.manager.get_screen('result')
            result_screen.transcript = transcript
            result_screen.detected_language = detected_language
            result_screen.audio_filename = os.path.basename(self.audio_path)

            self.manager.current = 'result'

        # Use Clock to ensure UI update on main thread
        Clock.schedule_once(_navigate, 0)

    def _on_transcription_error(self, error_message):
        """Handle transcription error"""
        Clock.schedule_once(lambda dt: self._show_error(error_message), 0)

    def _show_error(self, message):
        """Display error state"""
        self._stop_animations()

        self.center_icon.text = '⚠️'
        self.status_title.text = '[b]Transcription Failed[/b]'
        self.status_title.color = hex_c('#EF4444')
        self.status_sub.text = message
        self.status_sub.color = hex_c('#8B9ABB')
        self.dots_label.text = ''
        self.wave.stop()
        self.spinner.stop()

        # Show retry button
        Clock.schedule_once(lambda dt: self._add_retry_button(), 0.3)

    def _add_retry_button(self):
        """Add retry button to the card"""
        retry_btn = GradientButton(
            text='↩ Try Again',
            size_hint_y=None,
            height=dp(52),
            grad_start=hex_c('#EF4444'),
            corner_radius=dp(14),
        )
        retry_btn.bind(on_press=lambda *a: self._go_back())
        self.main_card.add_widget(retry_btn)

    def _go_back(self):
        self._stop_animations()
        self.manager.current = 'home'

    def _cancel(self, *args):
        self._stop_animations()
        self.manager.current = 'home'


from kivy.uix.widget import Widget
