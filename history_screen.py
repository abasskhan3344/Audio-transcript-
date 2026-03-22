"""
History Screen - Shows saved transcript history
"""

from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.metrics import dp, sp
from kivy.utils import get_color_from_hex
from kivy.app import App

from components.widgets import Card, Toast, GradientButton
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


class HistoryScreen(Screen):
    """Transcript history screen"""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._build_ui()

    def _build_ui(self):
        root = FloatLayout()

        with root.canvas.before:
            Color(*hex_c('#0A0E1A'))
            self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(
            pos=lambda *a: setattr(self._bg, 'pos', root.pos),
            size=lambda *a: setattr(self._bg, 'size', root.size)
        )

        # Main layout
        main = BoxLayout(
            orientation='vertical',
            size_hint=(1, 1),
            padding=[dp(20), dp(50), dp(20), dp(20)],
            spacing=dp(16),
        )

        # Top bar
        top_bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(52),
        )

        back_btn = Button(
            text='← Back',
            font_size=sp(14),
            color=hex_c('#3B82F6'),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(90), dp(44)),
        )
        back_btn.bind(on_press=lambda *a: setattr(self.manager, 'current', 'home'))

        title_lbl = Label(
            text='[b]Transcript History[/b]',
            markup=True,
            font_size=sp(18),
            color=hex_c('#F0F4FF'),
            halign='center',
        )

        clear_btn = Button(
            text='Clear All',
            font_size=sp(13),
            color=hex_c('#EF4444'),
            background_color=[0, 0, 0, 0],
            background_normal='',
            size_hint=(None, None),
            size=(dp(80), dp(44)),
        )
        clear_btn.bind(on_press=self._clear_history)

        top_bar.add_widget(back_btn)
        top_bar.add_widget(title_lbl)
        top_bar.add_widget(clear_btn)
        main.add_widget(top_bar)

        # Scrollable history list
        self.scroll = ScrollView(size_hint=(1, 1))
        self.list_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(12),
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        main.add_widget(self.scroll)

        root.add_widget(main)
        self.add_widget(root)

    def on_enter(self):
        """Refresh history when entering"""
        self._load_history()

    def _load_history(self):
        """Load and display history entries"""
        self.list_layout.clear_widgets()

        app = App.get_running_app()
        history = app.storage.get_history()

        if not history:
            self._show_empty_state()
            return

        for entry in history:
            card = self._build_history_card(entry)
            self.list_layout.add_widget(card)

    def _show_empty_state(self):
        """Show empty state"""
        wrap = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(300),
            spacing=dp(12),
            padding=[dp(40), dp(60)],
        )

        wrap.add_widget(Label(
            text='📭',
            font_size=sp(54),
            size_hint_y=None,
            height=dp(80),
        ))
        wrap.add_widget(Label(
            text='[b]No transcripts yet[/b]',
            markup=True,
            font_size=sp(18),
            color=hex_c('#8B9ABB'),
            halign='center',
            size_hint_y=None,
            height=dp(36),
        ))
        wrap.add_widget(Label(
            text='Your transcript history will\nappear here after transcription',
            font_size=sp(14),
            color=hex_c('#4A5568'),
            halign='center',
            size_hint_y=None,
            height=dp(52),
        ))

        self.list_layout.add_widget(wrap)

    def _build_history_card(self, entry):
        """Build a history entry card"""
        lang_code = entry.get('detected_language', 'unknown')
        emoji, name, color = LANG_DISPLAY.get(lang_code, LANG_DISPLAY['unknown'])

        card = Card(
            orientation='vertical',
            size_hint_y=None,
            height=dp(140),
            padding=[dp(16), dp(14)],
            spacing=dp(8),
        )
        card.bg_color = hex_c('#111827')

        # Top row: language + date
        top_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(30),
        )

        lang_label = Label(
            text=f'{emoji} {name}',
            font_size=sp(13),
            bold=True,
            color=hex_c(color),
            halign='left',
            valign='center',
        )

        date_lbl = Label(
            text=entry.get('created_at', ''),
            font_size=sp(11),
            color=hex_c('#4A5568'),
            halign='right',
            valign='center',
        )

        top_row.add_widget(lang_label)
        top_row.add_widget(date_lbl)

        # File name
        filename_lbl = Label(
            text=f'📄 {entry.get("audio_filename", "Unknown")}',
            font_size=sp(12),
            color=hex_c('#8B9ABB'),
            halign='left',
            size_hint_y=None,
            height=dp(24),
        )
        filename_lbl.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))

        # Transcript preview
        transcript = entry.get('transcript', '')
        preview = transcript[:80] + '...' if len(transcript) > 80 else transcript
        preview_lbl = Label(
            text=preview or '(empty)',
            font_size=sp(13),
            color=hex_c('#E2E8F0'),
            halign='left',
            valign='top',
            size_hint_y=None,
            height=dp(40),
        )
        preview_lbl.bind(size=lambda w, s: setattr(w, 'text_size', (s[0], None)))

        # Bottom row: translation count + delete
        bottom_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(28),
        )

        trans_count = len(entry.get('translations', {}))
        trans_lbl = Label(
            text=f'🌐 {trans_count} translation{"s" if trans_count != 1 else ""}' if trans_count else '',
            font_size=sp(11),
            color=hex_c('#4A5568'),
            halign='left',
            valign='center',
        )

        del_btn = Button(
            text='🗑',
            font_size=sp(16),
            background_color=[0, 0, 0, 0],
            background_normal='',
            color=hex_c('#EF4444'),
            size_hint=(None, None),
            size=(dp(32), dp(28)),
        )
        entry_id = entry.get('id')
        del_btn.bind(on_press=lambda b, eid=entry_id: self._delete_entry(eid))

        bottom_row.add_widget(trans_lbl)
        bottom_row.add_widget(Widget())
        bottom_row.add_widget(del_btn)

        card.add_widget(top_row)
        card.add_widget(filename_lbl)
        card.add_widget(preview_lbl)
        card.add_widget(bottom_row)

        return card

    def _delete_entry(self, entry_id):
        """Delete a history entry"""
        app = App.get_running_app()
        app.storage.delete_entry(entry_id)
        self._load_history()
        Toast.show(self, '🗑 Entry deleted', type='info')

    def _clear_history(self, *args):
        """Clear all history"""
        app = App.get_running_app()
        app.storage.clear_history()
        self._load_history()
        Toast.show(self, '✓ History cleared', type='success')
