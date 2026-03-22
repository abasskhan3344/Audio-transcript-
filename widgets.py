"""
Custom UI Components for Multi Language Audio Transcriber
"""

from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.graphics import (
    Color, RoundedRectangle, Rectangle, Ellipse,
    Line, Canvas, InstructionGroup
)
from kivy.animation import Animation
from kivy.properties import (
    StringProperty, NumericProperty, ListProperty,
    BooleanProperty, ObjectProperty
)
from kivy.clock import Clock
from kivy.utils import get_color_from_hex
from kivy.metrics import dp, sp
import math


def hex_color(h):
    return get_color_from_hex(h)


# ── Gradient Button ────────────────────────────────────────────────────────────

class GradientButton(Button):
    """Modern gradient button with press animation"""

    grad_start = ListProperty([0.231, 0.510, 0.965, 1])
    grad_end = ListProperty([0.545, 0.361, 0.965, 1])
    corner_radius = NumericProperty(dp(16))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = [0, 0, 0, 0]
        self.background_normal = ''
        self.color = [1, 1, 1, 1]
        self.font_size = sp(15)
        self.bold = True
        self.bind(pos=self._redraw, size=self._redraw)
        Clock.schedule_once(self._redraw, 0)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            # Shadow
            Color(0, 0, 0, 0.25)
            RoundedRectangle(
                pos=(self.x + dp(2), self.y - dp(3)),
                size=(self.width, self.height),
                radius=[self.corner_radius]
            )
            # Gradient simulation (two-tone)
            Color(*self.grad_start)
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[self.corner_radius]
            )

    def on_press(self):
        anim = Animation(opacity=0.8, d=0.08)
        anim.start(self)

    def on_release(self):
        anim = Animation(opacity=1.0, d=0.1)
        anim.start(self)


# ── Outline Button ─────────────────────────────────────────────────────────────

class OutlineButton(Button):
    """Modern outline/ghost button"""

    border_color = ListProperty([0.231, 0.510, 0.965, 1])
    corner_radius = NumericProperty(dp(16))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = [0, 0, 0, 0]
        self.background_normal = ''
        self.font_size = sp(14)
        self.bind(pos=self._redraw, size=self._redraw)
        Clock.schedule_once(self._redraw, 0)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.border_color[:3], 0.15)
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[self.corner_radius]
            )
            Color(*self.border_color)
            Line(
                rounded_rectangle=(
                    self.x, self.y, self.width, self.height,
                    self.corner_radius
                ),
                width=dp(1.5)
            )

    def on_press(self):
        anim = Animation(opacity=0.7, d=0.08)
        anim.start(self)

    def on_release(self):
        anim = Animation(opacity=1.0, d=0.1)
        anim.start(self)


# ── Card Widget ────────────────────────────────────────────────────────────────

class Card(BoxLayout):
    """Modern card with rounded corners and shadow"""

    bg_color = ListProperty([0.109, 0.137, 0.200, 1])
    corner_radius = NumericProperty(dp(20))
    elevation = NumericProperty(dp(8))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._redraw, size=self._redraw, bg_color=self._redraw)
        Clock.schedule_once(self._redraw, 0)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            # Shadow layers
            for i in range(3):
                alpha = 0.08 - i * 0.02
                offset = self.elevation - i * 2
                Color(0, 0, 0, alpha)
                RoundedRectangle(
                    pos=(self.x + dp(1), self.y - offset),
                    size=self.size,
                    radius=[self.corner_radius]
                )
            # Main card
            Color(*self.bg_color)
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[self.corner_radius]
            )


# ── Loading Spinner ────────────────────────────────────────────────────────────

class LoadingSpinner(Widget):
    """Animated loading spinner"""

    color = ListProperty([0.231, 0.510, 0.965, 1])
    line_width = NumericProperty(dp(3))
    speed = NumericProperty(2)  # rotations per second

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._angle = 0
        self._event = None
        self.bind(pos=self._redraw, size=self._redraw)

    def start(self):
        if self._event:
            self._event.cancel()
        self._event = Clock.schedule_interval(self._rotate, 1/60)

    def stop(self):
        if self._event:
            self._event.cancel()
            self._event = None

    def _rotate(self, dt):
        self._angle = (self._angle + self.speed * 360 * dt) % 360
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        cx = self.center_x
        cy = self.center_y
        r = min(self.width, self.height) / 2 - self.line_width

        with self.canvas:
            # Track
            Color(*self.color[:3], 0.2)
            Line(circle=(cx, cy, r), width=self.line_width)

            # Arc
            Color(*self.color)
            start_a = self._angle
            end_a = self._angle + 270
            Line(
                circle=(cx, cy, r, start_a, end_a),
                width=self.line_width,
                cap='round'
            )


# ── Wave Animation ─────────────────────────────────────────────────────────────

class AudioWaveWidget(Widget):
    """Animated audio waveform visualization"""

    active = BooleanProperty(False)
    bar_color = ListProperty([0.231, 0.510, 0.965, 1])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self._phase = 0
        self._event = None
        self.num_bars = 20
        self.bind(pos=self._redraw, size=self._redraw)

    def start(self):
        self.active = True
        self._event = Clock.schedule_interval(self._animate, 1/30)

    def stop(self):
        self.active = False
        if self._event:
            self._event.cancel()
        self._redraw()

    def _animate(self, dt):
        self._phase += dt * 3
        self._redraw()

    def _redraw(self, *args):
        self.canvas.clear()
        if not self.width or not self.height:
            return

        bar_width = self.width / (self.num_bars * 1.6)
        spacing = self.width / self.num_bars

        with self.canvas:
            for i in range(self.num_bars):
                if self.active:
                    h = (math.sin(self._phase + i * 0.4) * 0.5 + 0.5)
                    h = h * self.height * 0.8 + self.height * 0.1
                else:
                    h = self.height * 0.15

                x = self.x + i * spacing + spacing * 0.2
                y = self.center_y - h / 2
                alpha = 0.9 if self.active else 0.3
                Color(*self.bar_color[:3], alpha)
                RoundedRectangle(
                    pos=(x, y),
                    size=(bar_width, h),
                    radius=[dp(3)]
                )


# ── Language Badge ─────────────────────────────────────────────────────────────

class LanguageBadge(BoxLayout):
    """Pill-shaped language indicator badge"""

    lang_code = StringProperty('en')
    lang_name = StringProperty('English')

    LANG_COLORS = {
        'ur': ('#7C3AED', '#8B5CF6'),  # Purple
        'ps': ('#059669', '#10B981'),  # Green
        'en': ('#2563EB', '#3B82F6'),  # Blue
        'ar': ('#D97706', '#F59E0B'),  # Amber
        'fa': ('#DC2626', '#EF4444'),  # Red
        'unknown': ('#475569', '#64748B'),  # Gray
    }

    LANG_NAMES = {
        'ur': '🇵🇰 Urdu',
        'ps': '🏔️ Pashto',
        'en': '🇺🇸 English',
        'ar': '🌙 Arabic',
        'fa': '🌺 Persian',
        'unknown': '❓ Unknown',
    }

    def __init__(self, lang_code='en', **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint = (None, None)
        self.height = dp(36)
        self.padding = [dp(14), dp(6)]
        self.spacing = dp(6)

        self.lang_code = lang_code
        colors = self.LANG_COLORS.get(lang_code, self.LANG_COLORS['unknown'])
        self.bg_color = hex_color(colors[0])
        self.lang_name = self.LANG_NAMES.get(lang_code, f'🌍 {lang_code.upper()}')

        self._build()
        self.bind(pos=self._redraw, size=self._redraw)
        Clock.schedule_once(self._redraw, 0)

    def _build(self):
        self.lbl = Label(
            text=self.lang_name,
            font_size=sp(13),
            bold=True,
            color=[1, 1, 1, 1],
        )
        self.add_widget(self.lbl)
        # Estimate width
        self.width = dp(120)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color[:3], 0.25)
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(18)]
            )
            Color(*self.bg_color)
            Line(
                rounded_rectangle=(self.x, self.y, self.width, self.height, dp(18)),
                width=dp(1.5)
            )


# ── Notification Toast ─────────────────────────────────────────────────────────

class Toast(Label):
    """Brief notification toast message"""

    def __init__(self, message, type='info', **kwargs):
        colors = {
            'success': '#10B981',
            'error': '#EF4444',
            'info': '#3B82F6',
            'warning': '#F59E0B',
        }
        bg = hex_color(colors.get(type, colors['info']))

        super().__init__(
            text=message,
            font_size=sp(14),
            color=[1, 1, 1, 1],
            size_hint=(None, None),
            height=dp(48),
            padding=[dp(20), dp(12)],
            halign='center',
            **kwargs
        )
        self.bg_color = bg
        self.bind(pos=self._redraw, size=self._redraw, texture_size=self._resize)

    def _resize(self, *args):
        self.width = max(self.texture_size[0] + dp(40), dp(200))

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_color[:3], 0.95)
            RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(24)]
            )

    @classmethod
    def show(cls, parent, message, type='info', duration=2.5):
        """Show a toast notification"""
        toast = cls(message=message, type=type)
        toast.opacity = 0
        parent.add_widget(toast)

        # Center it
        def _position(*args):
            toast.center_x = parent.center_x
            toast.y = parent.y + dp(60)

        Clock.schedule_once(_position, 0)
        Clock.schedule_once(lambda dt: _position(), 0.01)

        # Animate in, wait, animate out
        anim_in = Animation(opacity=1, d=0.3)
        anim_wait = Animation(opacity=1, d=duration)
        anim_out = Animation(opacity=0, d=0.3)

        full_anim = anim_in + anim_wait + anim_out
        full_anim.bind(on_complete=lambda *a: parent.remove_widget(toast))
        full_anim.start(toast)


# ── Divider ───────────────────────────────────────────────────────────────────

class Divider(Widget):
    """Horizontal divider line"""

    color = ListProperty([0.18, 0.21, 0.31, 1])

    def __init__(self, **kwargs):
        kwargs.setdefault('size_hint_y', None)
        kwargs.setdefault('height', dp(1))
        super().__init__(**kwargs)
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(*self.color)
            Rectangle(pos=self.pos, size=self.size)


# ── Icon Button ───────────────────────────────────────────────────────────────

class IconButton(Button):
    """Circular icon button"""

    icon_color = ListProperty([0.231, 0.510, 0.965, 1])
    bg_alpha = NumericProperty(0.1)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_color = [0, 0, 0, 0]
        self.background_normal = ''
        self.size_hint = (None, None)
        self.size = (dp(44), dp(44))
        self.bind(pos=self._redraw, size=self._redraw)
        Clock.schedule_once(self._redraw, 0)

    def _redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.icon_color[:3], self.bg_alpha)
            Ellipse(pos=self.pos, size=self.size)

    def on_press(self):
        anim = Animation(opacity=0.6, d=0.08)
        anim.start(self)

    def on_release(self):
        anim = Animation(opacity=1.0, d=0.1)
        anim.start(self)
