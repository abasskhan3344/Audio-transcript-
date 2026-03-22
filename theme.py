"""
Theme Manager - Handles dark/light mode theming
"""

from kivy.utils import get_color_from_hex
from kivy.core.window import Window


class ThemeManager:
    """Manages application themes"""

    THEMES = {
        'dark': {
            # Backgrounds
            'bg_primary': '#0A0E1A',
            'bg_secondary': '#111827',
            'bg_card': '#1C2333',
            'bg_card2': '#242D42',
            'bg_input': '#1A2035',

            # Text
            'text_primary': '#F0F4FF',
            'text_secondary': '#8B9ABB',
            'text_muted': '#4A5568',
            'text_accent': '#60A5FA',

            # Accents
            'accent_primary': '#3B82F6',
            'accent_secondary': '#8B5CF6',
            'accent_success': '#10B981',
            'accent_warning': '#F59E0B',
            'accent_error': '#EF4444',
            'accent_info': '#06B6D4',

            # Gradients (start, end)
            'grad_primary': ('#3B82F6', '#8B5CF6'),
            'grad_success': ('#10B981', '#059669'),
            'grad_warning': ('#F59E0B', '#D97706'),

            # Borders
            'border': '#2D3748',
            'border_active': '#3B82F6',

            # Button
            'btn_primary': '#3B82F6',
            'btn_secondary': '#1C2333',
            'btn_text': '#FFFFFF',

            # Status
            'is_dark': True,
        },
        'light': {
            # Backgrounds
            'bg_primary': '#F8FAFF',
            'bg_secondary': '#EEF2FF',
            'bg_card': '#FFFFFF',
            'bg_card2': '#F1F5FE',
            'bg_input': '#EEF2FF',

            # Text
            'text_primary': '#0F172A',
            'text_secondary': '#475569',
            'text_muted': '#94A3B8',
            'text_accent': '#2563EB',

            # Accents
            'accent_primary': '#2563EB',
            'accent_secondary': '#7C3AED',
            'accent_success': '#059669',
            'accent_warning': '#D97706',
            'accent_error': '#DC2626',
            'accent_info': '#0891B2',

            # Gradients (start, end)
            'grad_primary': ('#2563EB', '#7C3AED'),
            'grad_success': ('#059669', '#047857'),
            'grad_warning': ('#D97706', '#B45309'),

            # Borders
            'border': '#CBD5E1',
            'border_active': '#2563EB',

            # Button
            'btn_primary': '#2563EB',
            'btn_secondary': '#EEF2FF',
            'btn_text': '#FFFFFF',

            # Status
            'is_dark': False,
        }
    }

    def __init__(self):
        self._current_theme = 'dark'
        self._callbacks = []

    @property
    def current(self):
        return self.THEMES[self._current_theme]

    @property
    def is_dark(self):
        return self._current_theme == 'dark'

    def get(self, key):
        """Get a color value by key"""
        color = self.current.get(key, '#FFFFFF')
        if isinstance(color, str):
            return get_color_from_hex(color)
        return color

    def get_hex(self, key):
        """Get hex color string"""
        color = self.current.get(key, '#FFFFFF')
        if isinstance(color, str):
            return color
        return '#FFFFFF'

    def toggle(self):
        """Toggle between dark and light themes"""
        self._current_theme = 'light' if self._current_theme == 'dark' else 'dark'
        for cb in self._callbacks:
            cb(self._current_theme)

    def apply_theme(self, window):
        """Apply theme to window background"""
        bg = self.get('bg_primary')
        window.clearcolor = (*bg[:3], 1)

    def on_theme_change(self, callback):
        """Register callback for theme changes"""
        self._callbacks.append(callback)


# Global theme instance
theme = ThemeManager()
