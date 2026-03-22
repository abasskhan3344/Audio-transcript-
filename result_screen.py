"""
Result Screen - Displays transcription result with translation options
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle, Rectangle, Ellipse, Line
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex, platform
from kivy.app import App

from components.widgets import (
    GradientButton, OutlineButton, Card, Toast, LoadingSpinner, Divider
)
from utils.api_service import TranslationService
from utils.storage import StorageManager
import os


def hex_c(h):
    return get_color_from_hex(h)


LANG_DISPLAY = {
    'ur': ('🇵🇰', 'Urdu', '#7C3AED'),
    'ps': ('🏔️', 'Pashto', '#059669'),
    'en': ('🇺🇸', 'English', '#2563EB'),
    'ar': ('🌙', 'Arabic', '#D97706'),
    'fa': ('🌺', 'Persian', '#DC2626'),
    'unknown': ('🌍', 'Unknown', '#475569'),
}

TRANSLATION_MAP = {
    'ur': [('en', '🇺🇸 English'), ('ps', '🏔️ Pashto')],
    'ps': [('ur', '🇵🇰 Urdu'), ('en', '🇺🇸 English')],
    'en': [('ur', '🇵🇰 Urdu'), ('ps', '🏔️ Pashto')],
    'ar': [('en', '🇺🇸 English'), ('ur', '🇵🇰 Urdu')],
    'fa': [('en', '🇺🇸 English'), ('ur', '🇵🇰 Urdu')],
    'unknown': [('en', '🇺🇸 English'), ('ur', '🇵🇰 Urdu')],
}


class ResultScreen(Screen):
    """Shows transcription results and translation options"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.transcript = ''
        self.detected_language = 'unknown'
        self.audio_filename = ''
        self.translations = {}
        self._current_view = 'original'  # or target lang code
        self._translation_service = None
        self._transcript_id = None
        self._storage = None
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

        # Main scroll
        scroll = ScrollView(size_hint=(1, 1))
        self.content = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            padding=[dp(20), dp(50), dp(20), dp(40)],
            spacing=dp(16),
        )
        self.content.bind(minimum_height=self.content.setter('height'))
        scroll.add_widget(self.content)
        root.add_widget(scroll)
        self.add_widget(root)

    def on_enter(self):
        """Build result UI when entering screen"""
        self._rebuild()

    def _rebuild(self):
        """Rebuild content area with current data"""
        self.content.clear_widgets()

        # Save to storage
        self._save_to_history()

        # ── Back button row ──────────────────────────────────────────
        self.content.add_widget(self._build_top_bar())

        # ── Language detection badge ─────────────────────────────────
        self.content.add_widget(self._build_lang_header())

        # ── Audio info ───────────────────────────────────────────────
        if self.audio_filename:
            self.content.add_widget(self._build_audio_info())

        # ── Transcript card ──────────────────────────────────────────
        self.content.add_widget(self._build_transcript_card())

        # ── Translation buttons ──────────────────────────────────────
        self.content.add_widget(self._build_translation_section())

        # ── Action buttons ───────────────────────────────────────────
        self.content.add_widget(self._build_action_buttons())

        # ── Translation result card (hidden initially) ────────────────
        self._translation_card_wrap = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=0,
            opacity=0,
        )
        self.content.add_widget(self._translation_card_wrap)

    def _build_top_bar(self):
        """Back button and title row"""
        bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(52),
            spacing=dp(12),
        )

        back_btn = Button(
            text='← Back',
            font_size=sp(14),
            color=hex_c('#3B82F6'),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(90), dp(44)),
            halign='left',
        )
        back_btn.bind(on_press=lambda *a: self._go_home())

        title = Label(
            text='[b]Transcription[/b]',
            markup=True,
            font_size=sp(18),
            color=hex_c('#F0F4FF'),
            halign='center',
            valign='center',
        )

        bar.add_widget(back_btn)
        bar.add_widget(title)
        bar.add_widget(Widget(size_hint_x=None, width=dp(90)))
        return bar

    def _build_lang_header(self):
        """Language detection display"""
        lang_info = LANG_DISPLAY.get(self.detected_language, LANG_DISPLAY['unknown'])
        emoji, name, color = lang_info

        wrap = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(100),
            spacing=dp(8),
        )

        # Detected label
        detected_lbl = Label(
            text='Detected Language',
            font_size=sp(12),
            color=hex_c('#4A5568'),
            halign='center',
            size_hint_y=None,
            height=dp(22),
        )

        # Language badge
        badge_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(56),
        )

        badge = self._make_lang_badge(emoji, name, color)
        badge_row.add_widget(Widget())
        badge_row.add_widget(badge)
        badge_row.add_widget(Widget())

        wrap.add_widget(detected_lbl)
        wrap.add_widget(badge_row)
        return wrap

    def _make_lang_badge(self, emoji, name, color):
        """Create a language detection badge"""
        badge = BoxLayout(
            orientation='horizontal',
            size_hint=(None, None),
            height=dp(52),
            width=dp(160),
            spacing=dp(8),
            padding=[dp(16), dp(8)],
        )
        with badge.canvas.before:
            Color(*hex_c(color)[:3], 0.15)
            RoundedRectangle(pos=badge.pos, size=badge.size, radius=[dp(26)])
            Color(*hex_c(color))
            Line(
                rounded_rectangle=(0, 0, dp(160), dp(52), dp(26)),
                width=dp(1.5)
            )

        def redraw(*a):
            badge.canvas.before.clear()
            with badge.canvas.before:
                Color(*hex_c(color)[:3], 0.15)
                RoundedRectangle(pos=badge.pos, size=badge.size, radius=[dp(26)])
                Color(*hex_c(color))
                Line(
                    rounded_rectangle=(badge.x, badge.y, badge.width, badge.height, dp(26)),
                    width=dp(1.5)
                )
        badge.bind(pos=redraw, size=redraw)

        badge.add_widget(Label(text=emoji, font_size=sp(24), size_hint=(None, None), size=(dp(32), dp(36))))
        badge.add_widget(Label(
            text=f'[b]{name}[/b]',
            markup=True,
            font_size=sp(16),
            color=hex_c(color),
        ))
        return badge

    def _build_audio_info(self):
        """Audio filename info row"""
        info = Label(
            text=f'📄 {self.audio_filename}',
            font_size=sp(12),
            color=hex_c('#4A5568'),
            halign='center',
            size_hint_y=None,
            height=dp(28),
        )
        return info

    def _build_transcript_card(self):
        """Build the main transcript display card"""
        outer = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(10),
        )

        # Card header
        header_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(36),
        )
        header_row.add_widget(Label(
            text='[b]Original Transcript[/b]',
            markup=True,
            font_size=sp(14),
            color=hex_c('#F0F4FF'),
            halign='left',
            valign='center',
        ))

        # Word count
        words = len(self.transcript.split()) if self.transcript else 0
        header_row.add_widget(Label(
            text=f'{words} words',
            font_size=sp(12),
            color=hex_c('#4A5568'),
            halign='right',
            valign='center',
        ))

        # Transcript text card
        card = Card(
            orientation='vertical',
            size_hint_y=None,
            padding=[dp(20), dp(16)],
        )
        card.bg_color = hex_c('#111827')

        # Determine text alignment (RTL for Urdu/Arabic)
        is_rtl = self.detected_language in ('ur', 'ar', 'fa')
        halign = 'right' if is_rtl else 'left'

        self.transcript_label = Label(
            text=self.transcript or '(No transcript)',
            font_size=sp(15),
            color=hex_c('#E2E8F0'),
            halign=halign,
            valign='top',
            markup=False,
        )
        self.transcript_label.bind(
            size=lambda w, s: setattr(w, 'text_size', (s[0], None)),
            texture_size=lambda w, ts: setattr(w, 'height', ts[1])
        )

        card.add_widget(self.transcript_label)
        # Set minimum height
        card.height = max(dp(100), dp(50))
        self.transcript_card = card

        # Update height after texture loads
        def _update_card(*a):
            card.height = max(
                dp(80),
                self.transcript_label.texture_size[1] + dp(40)
            )
        self.transcript_label.bind(texture_size=_update_card)

        outer.height = dp(36) + dp(10) + dp(120)  # initial estimate
        outer.add_widget(header_row)
        outer.add_widget(card)

        def _update_outer(*a):
            outer.height = dp(36) + dp(10) + card.height

        card.bind(height=_update_outer)
        Clock.schedule_once(lambda dt: _update_outer(), 0.1)

        return outer

    def _build_translation_section(self):
        """Build translation button section"""
        section = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(110),
            spacing=dp(10),
        )

        section.add_widget(Label(
            text='[b]Translate To[/b]',
            markup=True,
            font_size=sp(14),
            color=hex_c('#F0F4FF'),
            halign='left',
            size_hint_y=None,
            height=dp(28),
        ))

        btn_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(56),
            spacing=dp(12),
        )

        targets = TRANSLATION_MAP.get(self.detected_language, TRANSLATION_MAP['unknown'])
        self._trans_buttons = {}

        for code, label in targets:
            _, _, color = LANG_DISPLAY.get(code, LANG_DISPLAY['unknown'])
            btn = self._make_translate_btn(code, label, color)
            btn_row.add_widget(btn)
            self._trans_buttons[code] = btn

        section.add_widget(btn_row)
        return section

    def _make_translate_btn(self, code, label, color):
        """Create a translation button"""
        btn = Button(
            text=label,
            font_size=sp(14),
            bold=True,
            color=hex_c(color),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint_y=None,
            height=dp(52),
        )
        with btn.canvas.before:
            Color(*hex_c(color)[:3], 0.12)
            RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(14)])
            Color(*hex_c(color)[:3], 0.6)
            Line(
                rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(14)),
                width=dp(1.5)
            )

        def redraw(*a):
            btn.canvas.before.clear()
            with btn.canvas.before:
                Color(*hex_c(color)[:3], 0.12)
                RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(14)])
                Color(*hex_c(color)[:3], 0.6)
                Line(
                    rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(14)),
                    width=dp(1.5)
                )
        btn.bind(pos=redraw, size=redraw)
        btn.bind(on_press=lambda b: self._translate_to(code))
        return btn

    def _build_action_buttons(self):
        """Build copy/download/share buttons"""
        row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(52),
            spacing=dp(12),
        )

        actions = [
            ('📋 Copy', '#3B82F6', self._copy_text),
            ('💾 Save', '#10B981', self._download_text),
            ('📤 Share', '#8B5CF6', self._share_text),
        ]

        for text, color, handler in actions:
            btn = self._make_action_btn(text, color, handler)
            row.add_widget(btn)

        return row

    def _make_action_btn(self, text, color, handler):
        """Create an action button"""
        btn = Button(
            text=text,
            font_size=sp(13),
            bold=True,
            color=hex_c(color),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint_y=None,
            height=dp(52),
        )
        with btn.canvas.before:
            Color(*hex_c(color)[:3], 0.12)
            RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(14)])
            Color(*hex_c(color)[:3], 0.5)
            Line(
                rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(14)),
                width=dp(1)
            )

        def redraw(*a):
            btn.canvas.before.clear()
            with btn.canvas.before:
                Color(*hex_c(color)[:3], 0.12)
                RoundedRectangle(pos=btn.pos, size=btn.size, radius=[dp(14)])
                Color(*hex_c(color)[:3], 0.5)
                Line(
                    rounded_rectangle=(btn.x, btn.y, btn.width, btn.height, dp(14)),
                    width=dp(1)
                )
        btn.bind(pos=redraw, size=redraw)
        btn.bind(on_press=lambda b: handler())
        return btn

    def _translate_to(self, target_lang):
        """Start translation to target language"""
        # Check if we already have this translation
        if target_lang in self.translations:
            self._show_translation(target_lang, self.translations[target_lang])
            return

        api_key = os.environ.get('OPENAI_API_KEY', '')
        if not api_key:
            Toast.show(self, 'API key required for translation', type='error')
            return

        # Show loading state
        self._show_translation_loading(target_lang)

        service = TranslationService(openai_key=api_key)
        service.translate(
            text=self.transcript,
            source_lang=self.detected_language,
            target_lang=target_lang,
            callback=lambda text, lang: Clock.schedule_once(
                lambda dt: self._on_translation_done(text, lang), 0
            ),
            error_callback=lambda err: Clock.schedule_once(
                lambda dt: self._on_translation_error(err), 0
            )
        )

    def _show_translation_loading(self, target_lang):
        """Show loading state for translation"""
        self._translation_card_wrap.clear_widgets()
        self._translation_card_wrap.height = dp(120)
        self._translation_card_wrap.opacity = 1

        lang_info = LANG_DISPLAY.get(target_lang, LANG_DISPLAY['unknown'])
        _, name, color = lang_info

        loading_card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(100),
            padding=[dp(20), dp(20)],
            spacing=dp(10),
        )
        loading_card.bg_color = hex_c('#111827')

        row = BoxLayout(
            orientation='horizontal',
            spacing=dp(14),
            size_hint_y=None,
            height=dp(44),
        )
        spinner = LoadingSpinner(
            size_hint=(None, None),
            size=(dp(32), dp(32)),
            color=hex_c(color),
        )
        spinner.start()

        row.add_widget(spinner)
        row.add_widget(Label(
            text=f'Translating to {name}...',
            font_size=sp(14),
            color=hex_c('#8B9ABB'),
            halign='left',
            valign='center',
        ))

        loading_card.add_widget(row)
        self._translation_card_wrap.add_widget(loading_card)

        # Store spinner to stop it later
        self._loading_spinner = spinner

        # Animate in
        self._translation_card_wrap.opacity = 0
        Animation(opacity=1, d=0.3).start(self._translation_card_wrap)

    def _on_translation_done(self, translated_text, target_lang):
        """Handle successful translation"""
        if hasattr(self, '_loading_spinner'):
            self._loading_spinner.stop()

        # Cache translation
        self.translations[target_lang] = translated_text

        # Save to storage
        if self._transcript_id and self._storage:
            self._storage.add_translation(self._transcript_id, target_lang, translated_text)

        self._show_translation(target_lang, translated_text)

    def _on_translation_error(self, error):
        """Handle translation error"""
        if hasattr(self, '_loading_spinner'):
            self._loading_spinner.stop()

        self._translation_card_wrap.clear_widgets()
        self._translation_card_wrap.height = 0
        self._translation_card_wrap.opacity = 0

        Toast.show(self, f'Translation failed: {error[:50]}', type='error')

    def _show_translation(self, target_lang, translated_text):
        """Display translated text"""
        self._translation_card_wrap.clear_widgets()

        lang_info = LANG_DISPLAY.get(target_lang, LANG_DISPLAY['unknown'])
        emoji, name, color = lang_info

        # Determine RTL
        is_rtl = target_lang in ('ur', 'ar', 'fa')
        halign = 'right' if is_rtl else 'left'

        # Card
        card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(50),
            padding=[dp(20), dp(16)],
            spacing=dp(12),
        )
        card.bg_color = hex_c('#111827')

        # Header with badge
        header = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(36),
            spacing=dp(8),
        )

        badge = Label(
            text=f'{emoji} {name} Translation',
            font_size=sp(13),
            bold=True,
            color=hex_c(color),
            halign='left',
            valign='center',
        )
        header.add_widget(badge)

        # Copy translation button
        copy_btn = Button(
            text='📋',
            font_size=sp(18),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(36), dp(36)),
        )
        copy_btn.bind(on_press=lambda *a: self._copy_specific(translated_text))
        header.add_widget(copy_btn)

        card.add_widget(header)
        card.add_widget(Divider(color=hex_c('#1E2A40')))

        # Translation text
        trans_lbl = Label(
            text=translated_text,
            font_size=sp(15),
            color=hex_c('#E2E8F0'),
            halign=halign,
            valign='top',
        )
        trans_lbl.bind(
            size=lambda w, s: setattr(w, 'text_size', (s[0], None)),
            texture_size=lambda w, ts: setattr(w, 'height', ts[1])
        )

        card.add_widget(trans_lbl)

        def _update_card(*a):
            card.height = max(dp(80), trans_lbl.texture_size[1] + dp(80))
            self._translation_card_wrap.height = card.height + dp(16)

        trans_lbl.bind(texture_size=_update_card)
        Clock.schedule_once(lambda dt: _update_card(), 0.1)

        self._translation_card_wrap.add_widget(card)
        self._translation_card_wrap.opacity = 0
        self._translation_card_wrap.height = dp(160)
        Animation(opacity=1, d=0.4).start(self._translation_card_wrap)

    def _copy_text(self):
        """Copy transcript to clipboard"""
        try:
            from kivy.core.clipboard import Clipboard
            Clipboard.copy(self.transcript)
            Toast.show(self, '📋 Transcript copied!', type='success')
        except Exception:
            Toast.show(self, 'Copy not available on this device', type='warning')

    def _copy_specific(self, text):
        """Copy specific text to clipboard"""
        try:
            from kivy.core.clipboard import Clipboard
            Clipboard.copy(text)
            Toast.show(self, '📋 Translation copied!', type='success')
        except Exception:
            Toast.show(self, 'Copy not available', type='warning')

    def _download_text(self):
        """Save transcript to file"""
        if self._transcript_id and self._storage:
            path = self._storage.export_transcript(self._transcript_id)
            if path:
                Toast.show(self, f'✓ Saved to {os.path.basename(path)}', type='success')
            else:
                Toast.show(self, 'Save failed', type='error')
        else:
            # Fallback: save directly
            try:
                from kivy.app import App
                app = App.get_running_app()
                storage = app.storage
                tid = storage.save_transcript(
                    self.audio_filename,
                    self.detected_language,
                    self.transcript,
                    self.translations
                )
                path = storage.export_transcript(tid)
                if path:
                    Toast.show(self, '✓ Transcript saved!', type='success')
            except Exception as e:
                Toast.show(self, f'Save error: {str(e)[:30]}', type='error')

    def _share_text(self):
        """Share transcript text"""
        if platform == 'android':
            try:
                from jnius import autoclass
                Intent = autoclass('android.content.Intent')
                String = autoclass('java.lang.String')

                share_text = f"Transcript ({LANG_DISPLAY.get(self.detected_language, ('', 'Unknown'))[1]}):\n\n{self.transcript}"
                if self.translations:
                    for lang, text in self.translations.items():
                        share_text += f"\n\n{LANG_DISPLAY.get(lang, ('', lang))[1]} Translation:\n{text}"

                intent = Intent(Intent.ACTION_SEND)
                intent.setType('text/plain')
                intent.putExtra(Intent.EXTRA_TEXT, String(share_text))

                PythonActivity = autoclass('org.kivy.android.PythonActivity')
                currentActivity = PythonActivity.mActivity
                currentActivity.startActivity(Intent.createChooser(intent, String('Share via')))

            except Exception as e:
                Toast.show(self, f'Share error: {str(e)[:40]}', type='error')
        else:
            # Desktop: copy to clipboard
            try:
                from kivy.core.clipboard import Clipboard
                share_text = f"Transcript:\n{self.transcript}"
                Clipboard.copy(share_text)
                Toast.show(self, '✓ Copied to clipboard for sharing', type='success')
            except Exception:
                Toast.show(self, 'Share: text copied', type='info')

    def _save_to_history(self):
        """Save current transcript to history"""
        try:
            app = App.get_running_app()
            self._storage = app.storage
            self._transcript_id = self._storage.save_transcript(
                self.audio_filename or 'Unknown',
                self.detected_language,
                self.transcript,
            )
        except Exception as e:
            print(f"History save error: {e}")

    def _go_home(self):
        self.manager.current = 'home'
