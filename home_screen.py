"""
Home Screen - Main landing screen with audio upload functionality
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line, Ellipse
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex, platform
from kivy.app import App

from components.widgets import (
    GradientButton, Card, LoadingSpinner,
    AudioWaveWidget, Toast, IconButton, Divider
)
from utils.theme import theme
import os


def hex_c(h):
    return get_color_from_hex(h)


class HomeScreen(Screen):
    """Main home screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_file = None
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        # Background
        with root.canvas.before:
            self._bg_color = Color(*hex_c('#0A0E1A'))
            self._bg_rect = Rectangle(pos=root.pos, size=root.size)

        root.bind(
            pos=lambda *a: setattr(self._bg_rect, 'pos', root.pos),
            size=lambda *a: setattr(self._bg_rect, 'size', root.size)
        )

        # Decorative circles (background accent)
        self._add_bg_accents(root)

        # Main scroll container
        scroll = ScrollView(size_hint=(1, 1), pos_hint={'x': 0, 'y': 0})
        content = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            padding=[dp(24), dp(50), dp(24), dp(30)],
            spacing=dp(24),
        )
        content.bind(minimum_height=content.setter('height'))

        # ── Header ──────────────────────────────────────────────────
        header = self._build_header()
        content.add_widget(header)

        # ── Hero Section ─────────────────────────────────────────────
        hero = self._build_hero()
        content.add_widget(hero)

        # ── API Key Input Card ────────────────────────────────────────
        api_card = self._build_api_card()
        content.add_widget(api_card)

        # ── Upload Section ────────────────────────────────────────────
        upload_section = self._build_upload_section()
        content.add_widget(upload_section)

        # ── Quick Tips Card ───────────────────────────────────────────
        tips = self._build_tips_card()
        content.add_widget(tips)

        scroll.add_widget(content)
        root.add_widget(scroll)

        # ── Floating History Button ───────────────────────────────────
        history_btn = self._build_history_button()
        root.add_widget(history_btn)

        self.add_widget(root)

    def _add_bg_accents(self, parent):
        """Add subtle background decorative elements"""
        with parent.canvas.before:
            Color(*hex_c('#3B82F6')[:3], 0.04)
            self._circle1 = Ellipse(
                pos=(-dp(80), parent.height * 0.6),
                size=(dp(300), dp(300))
            )
            Color(*hex_c('#8B5CF6')[:3], 0.04)
            self._circle2 = Ellipse(
                pos=(parent.width - dp(100), -dp(50)),
                size=(dp(250), dp(250))
            )

    def _build_header(self):
        """Build top header bar"""
        header = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(56),
        )

        # App icon + name
        brand = BoxLayout(
            orientation='horizontal',
            spacing=dp(10),
            size_hint_x=0.7,
        )

        # Icon circle
        icon_wrap = FloatLayout(size_hint=(None, None), size=(dp(40), dp(40)))
        with icon_wrap.canvas.before:
            Color(*hex_c('#3B82F6')[:3], 0.2)
            Ellipse(pos=(0, 0), size=(dp(40), dp(40)))
            Color(*hex_c('#3B82F6'))
            Ellipse(pos=(dp(8), dp(8)), size=(dp(24), dp(24)))
        icon_wrap.add_widget(Label(
            text='🎙',
            font_size=sp(18),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        ))
        brand.add_widget(icon_wrap)

        app_name = Label(
            text='[b]Transcriber[/b]',
            markup=True,
            font_size=sp(18),
            color=hex_c('#F0F4FF'),
            halign='left',
            valign='center',
        )
        brand.add_widget(app_name)
        header.add_widget(brand)

        # Theme toggle
        toggle = Button(
            text='☀',
            font_size=sp(20),
            background_color=[0, 0, 0, 0],
            background_normal='',
            color=hex_c('#8B9ABB'),
            size_hint=(None, None),
            size=(dp(44), dp(44)),
        )
        toggle.bind(on_press=self._toggle_theme)
        header.add_widget(toggle)

        return header

    def _build_hero(self):
        """Build hero/title section"""
        hero = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(200),
            spacing=dp(12),
            padding=[0, dp(20), 0, dp(10)],
        )

        title = Label(
            text='[b]Multi-Language\nAudio Transcriber[/b]',
            markup=True,
            font_size=sp(28),
            color=hex_c('#F0F4FF'),
            halign='center',
            valign='center',
            size_hint_y=None,
            height=dp(90),
        )
        title.bind(size=lambda *a: setattr(title, 'text_size', title.size))

        subtitle = Label(
            text='Transcribe & translate Urdu, Pashto and English audio\nwith AI-powered accuracy',
            font_size=sp(14),
            color=hex_c('#8B9ABB'),
            halign='center',
            valign='center',
            size_hint_y=None,
            height=dp(50),
        )
        subtitle.bind(size=lambda *a: setattr(subtitle, 'text_size', subtitle.size))

        # Language pills row
        pills_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(36),
            spacing=dp(10),
        )
        pills_row.add_widget(Widget())
        for lang, color in [('🇵🇰 Urdu', '#7C3AED'), ('🏔️ Pashto', '#059669'), ('🇺🇸 English', '#2563EB')]:
            pill = self._make_pill(lang, color)
            pills_row.add_widget(pill)
        pills_row.add_widget(Widget())

        hero.add_widget(title)
        hero.add_widget(subtitle)
        hero.add_widget(pills_row)

        return hero

    def _make_pill(self, text, color):
        """Create a language pill widget"""
        pill = BoxLayout(size_hint=(None, None), height=dp(32), width=dp(90))
        lbl = Label(
            text=text,
            font_size=sp(12),
            color=hex_c('#FFFFFF'),
            bold=True,
        )
        with pill.canvas.before:
            Color(*hex_c(color)[:3], 0.2)
            RoundedRectangle(pos=pill.pos, size=pill.size, radius=[dp(16)])
            Color(*hex_c(color))
            Line(
                rounded_rectangle=(0, 0, dp(90), dp(32), dp(16)),
                width=dp(1)
            )

        def redraw(*a):
            pill.canvas.before.clear()
            with pill.canvas.before:
                Color(*hex_c(color)[:3], 0.2)
                RoundedRectangle(pos=pill.pos, size=pill.size, radius=[dp(16)])
                Color(*hex_c(color))
                Line(
                    rounded_rectangle=(pill.x, pill.y, pill.width, pill.height, dp(16)),
                    width=dp(1)
                )
        pill.bind(pos=redraw, size=redraw)
        pill.add_widget(lbl)
        return pill

    def _build_api_card(self):
        """Build API key configuration card"""
        card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(140),
            padding=[dp(20), dp(16)],
            spacing=dp(10),
        )
        card.bg_color = hex_c('#1C2333')

        card.add_widget(Label(
            text='[b]OpenAI API Key[/b]',
            markup=True,
            font_size=sp(14),
            color=hex_c('#F0F4FF'),
            halign='left',
            size_hint_y=None,
            height=dp(24),
        ))

        key_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(52),
            spacing=dp(10),
        )

        self.api_input = TextInput(
            hint_text='sk-...',
            font_size=sp(13),
            foreground_color=hex_c('#F0F4FF'),
            hint_text_color=hex_c('#4A5568'),
            background_color=[0, 0, 0, 0],
            cursor_color=hex_c('#3B82F6'),
            multiline=False,
            password=True,
            padding=[dp(14), dp(14)],
            size_hint_x=0.75,
        )
        with self.api_input.canvas.before:
            Color(*hex_c('#1A2035'))
            RoundedRectangle(
                pos=self.api_input.pos,
                size=self.api_input.size,
                radius=[dp(12)]
            )
        self.api_input.bind(
            pos=lambda *a: self._redraw_input(),
            size=lambda *a: self._redraw_input()
        )

        save_btn = GradientButton(
            text='Save',
            size_hint_x=0.25,
            height=dp(52),
            grad_start=hex_c('#3B82F6'),
            corner_radius=dp(12),
        )
        save_btn.bind(on_press=self._save_api_key)

        key_row.add_widget(self.api_input)
        key_row.add_widget(save_btn)
        card.add_widget(key_row)

        card.add_widget(Label(
            text='Your key is stored locally and never shared',
            font_size=sp(11),
            color=hex_c('#4A5568'),
            halign='left',
            size_hint_y=None,
            height=dp(20),
        ))

        return card

    def _redraw_input(self, *args):
        self.api_input.canvas.before.clear()
        with self.api_input.canvas.before:
            Color(*hex_c('#1A2035'))
            RoundedRectangle(
                pos=self.api_input.pos,
                size=self.api_input.size,
                radius=[dp(12)]
            )

    def _build_upload_section(self):
        """Build the main upload area"""
        section = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(260),
            spacing=dp(16),
        )

        # Upload zone card
        upload_card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(180),
            padding=[dp(20), dp(20)],
            spacing=dp(12),
        )
        upload_card.bg_color = hex_c('#111827')
        self.upload_card = upload_card

        # Dashed border overlay
        with upload_card.canvas.after:
            Color(*hex_c('#2D3748'))
            self._dash_line = Line(
                rounded_rectangle=(0, 0, 1, 1, dp(20)),
                dash_offset=8,
                dash_length=12,
                width=dp(1.5)
            )

        def update_dash(*a):
            self._dash_line.rounded_rectangle = (
                upload_card.x + dp(10), upload_card.y + dp(10),
                upload_card.width - dp(20), upload_card.height - dp(20),
                dp(16)
            )
        upload_card.bind(pos=update_dash, size=update_dash)
        Clock.schedule_once(update_dash, 0)

        # Upload icon
        icon_lbl = Label(
            text='📁',
            font_size=sp(42),
            size_hint_y=None,
            height=dp(60),
        )

        # Upload text
        self.upload_lbl = Label(
            text='[b]Tap to select audio file[/b]',
            markup=True,
            font_size=sp(15),
            color=hex_c('#8B9ABB'),
            size_hint_y=None,
            height=dp(28),
        )

        format_lbl = Label(
            text='Supports MP3 · WAV · M4A',
            font_size=sp(12),
            color=hex_c('#4A5568'),
            size_hint_y=None,
            height=dp(24),
        )

        upload_card.add_widget(icon_lbl)
        upload_card.add_widget(self.upload_lbl)
        upload_card.add_widget(format_lbl)

        # Make card tappable
        upload_btn = Button(
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(1, 1),
            pos_hint={'x': 0, 'y': 0},
        )
        upload_btn.bind(on_press=self._pick_file)

        wrap = FloatLayout(size_hint_y=None, height=dp(180))
        wrap.add_widget(upload_card)
        wrap.add_widget(upload_btn)

        # Main transcribe button
        self.transcribe_btn = GradientButton(
            text='🎯  Start Transcription',
            size_hint_y=None,
            height=dp(60),
            grad_start=hex_c('#3B82F6'),
            corner_radius=dp(18),
            font_size=sp(16),
        )
        self.transcribe_btn.bind(on_press=self._start_transcription)
        self.transcribe_btn.disabled = True
        self.transcribe_btn.opacity = 0.5

        section.add_widget(wrap)
        section.add_widget(self.transcribe_btn)

        return section

    def _build_tips_card(self):
        """Build tips/info card"""
        card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(160),
            padding=[dp(20), dp(16)],
            spacing=dp(8),
        )
        card.bg_color = hex_c('#111827')

        card.add_widget(Label(
            text='[b]💡 Tips for best results[/b]',
            markup=True,
            font_size=sp(14),
            color=hex_c('#F0F4FF'),
            halign='left',
            size_hint_y=None,
            height=dp(28),
        ))

        tips = [
            '🎙 Use clear audio with minimal background noise',
            '📏 Files up to 25MB supported (Whisper API limit)',
            '🌐 Internet connection required for AI transcription',
        ]
        for tip in tips:
            lbl = Label(
                text=tip,
                font_size=sp(12),
                color=hex_c('#8B9ABB'),
                halign='left',
                size_hint_y=None,
                height=dp(26),
            )
            lbl.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))
            card.add_widget(lbl)

        return card

    def _build_history_button(self):
        """Build floating history button"""
        btn = Button(
            text='📋 History',
            font_size=sp(13),
            bold=True,
            color=hex_c('#3B82F6'),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(110), dp(40)),
            pos_hint={'right': 0.97, 'top': 0.98},
        )

        with btn.canvas.before:
            Color(*hex_c('#3B82F6')[:3], 0.15)
            RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])
            Color(*hex_c('#3B82F6')[:3], 0.5)
            Line(
                rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(20)),
                width=dp(1)
            )

        def redraw(*a):
            btn.canvas.before.clear()
            with btn.canvas.before:
                Color(*hex_c('#3B82F6')[:3], 0.15)
                RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(20)])
                Color(*hex_c('#3B82F6')[:3], 0.5)
                Line(
                    rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(20)),
                    width=dp(1)
                )
        btn.bind(pos=redraw, size=redraw)
        btn.bind(on_press=lambda *a: self._go_history())
        return btn

    def _save_api_key(self, *args):
        """Save API key to environment"""
        key = self.api_input.text.strip()
        if key:
            os.environ['OPENAI_API_KEY'] = key
            app = App.get_running_app()
            app.transcription_service = None  # reset service
            Toast.show(self, '✓ API key saved!', type='success')
        else:
            Toast.show(self, 'Please enter your API key', type='warning')

    def _pick_file(self, *args):
        """Open file picker"""
        if platform == 'android':
            self._pick_file_android()
        else:
            self._pick_file_desktop()

    def _pick_file_android(self):
        """Android file picker using Intent"""
        try:
            from android.permissions import request_permissions, Permission
            from android import activity
            from jnius import autoclass, cast

            Intent = autoclass('android.content.Intent')
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType('audio/*')
            intent.addCategory(Intent.CATEGORY_OPENABLE)

            activity.startActivityForResult(intent, 1)
            activity.bind(on_activity_result=self._on_android_file_result)
        except Exception as e:
            Toast.show(self, f'File picker error: {str(e)[:40]}', type='error')

    def _on_android_file_result(self, requestCode, resultCode, intent):
        """Handle Android file pick result"""
        try:
            if resultCode == -1 and intent:  # RESULT_OK
                uri = intent.getData()
                # Copy to temp location
                from android.storage import primary_external_storage_path
                temp_path = os.path.join(primary_external_storage_path(), 'temp_audio')

                context = autoclass('org.kivy.android.PythonActivity').mActivity
                content_resolver = context.getContentResolver()

                import_stream = content_resolver.openInputStream(uri)
                # Read bytes
                data = []
                buf = bytearray(4096)
                while True:
                    n = import_stream.read(buf)
                    if n <= 0:
                        break
                    data.append(bytes(buf[:n]))
                import_stream.close()

                # Get filename from URI
                filename = str(uri.getLastPathSegment())
                if not any(filename.endswith(ext) for ext in ['.mp3', '.wav', '.m4a']):
                    filename += '.m4a'

                temp_path = os.path.join(
                    primary_external_storage_path(),
                    f'temp_{filename}'
                )
                with open(temp_path, 'wb') as f:
                    for chunk in data:
                        f.write(chunk)

                self._set_selected_file(temp_path)
        except Exception as e:
            Toast.show(self, f'Error: {str(e)[:40]}', type='error')

    def _pick_file_desktop(self):
        """Desktop file picker using tkinter (for testing)"""
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            file_path = filedialog.askopenfilename(
                title='Select Audio File',
                filetypes=[
                    ('Audio Files', '*.mp3 *.wav *.m4a'),
                    ('MP3 Files', '*.mp3'),
                    ('WAV Files', '*.wav'),
                    ('M4A Files', '*.m4a'),
                    ('All Files', '*.*'),
                ]
            )
            root.destroy()
            if file_path:
                self._set_selected_file(file_path)
        except Exception as e:
            # Try plyer if tkinter not available
            try:
                from plyer import filechooser
                filechooser.open_file(
                    title='Select Audio File',
                    filters=[['Audio Files', '*.mp3', '*.wav', '*.m4a']],
                    on_selection=lambda selection: self._set_selected_file(selection[0]) if selection else None
                )
            except Exception:
                Toast.show(self, 'Please install tkinter or plyer', type='warning')

    def _set_selected_file(self, file_path):
        """Update UI with selected file"""
        self.selected_file = file_path
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].upper()

        # Shorten display name
        display = filename if len(filename) <= 28 else filename[:25] + '...' + ext

        self.upload_lbl.text = f'[b]✓ {display}[/b]'
        self.upload_lbl.color = get_color_from_hex('#10B981')

        # Enable transcribe button
        self.transcribe_btn.disabled = False
        self.transcribe_btn.opacity = 1.0

        # Bounce animation
        anim = (
            Animation(opacity=0.7, d=0.1) +
            Animation(opacity=1.0, d=0.1)
        )
        anim.start(self.transcribe_btn)

        Toast.show(self, f'✓ File selected', type='success')

    def _start_transcription(self, *args):
        """Navigate to transcription screen"""
        if not self.selected_file:
            Toast.show(self, 'Please select an audio file first', type='warning')
            return

        api_key = self.api_input.text.strip() or os.environ.get('OPENAI_API_KEY', '')
        if not api_key:
            Toast.show(self, 'Please enter your OpenAI API key first', type='error')
            return

        os.environ['OPENAI_API_KEY'] = api_key

        app = App.get_running_app()
        # Pass data to transcribe screen
        transcribe_screen = self.manager.get_screen('transcribe')
        transcribe_screen.audio_path = self.selected_file
        transcribe_screen.api_key = api_key

        self.manager.current = 'transcribe'

    def _go_history(self):
        self.manager.current = 'history'

    def _toggle_theme(self, *args):
        theme.toggle()
        Toast.show(self, f'{"🌙 Dark" if theme.is_dark else "☀️ Light"} mode', type='info')
