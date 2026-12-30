
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.uix.popup import Popup
from kivy.graphics import Color, Line, Ellipse
from kivy.utils import get_color_from_hex
from math import cos, sin, radians
import time

try:
    from jnius import autoclass
    PythonActivity = autoclass("org.kivy.android.PythonActivity")
    Intent = autoclass("android.content.Intent")
    IntentFilter = autoclass("android.content.IntentFilter")
    BatteryManager = autoclass("android.os.BatteryManager")
    ANDROID_AVAILABLE = True
except Exception:
    ANDROID_AVAILABLE = False


def battery_colour(p):
    if p <= 15:
        return (1, 0.15, 0.15, 1)
    elif p <= 50:
        return (0.2, 0.55, 1, 1)
    elif p <= 84:
        return (0.7, 0.3, 1, 1)
    return (0.15, 0.85, 0.35, 1)


class BatteryCircle(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.percent = 0
        self.angle = 0
        Clock.schedule_interval(self.animate, 1 / 30)

    def animate(self, dt):
        self.angle = (self.angle + 2) % 360
        self.draw()

    def draw(self):
        self.canvas.clear()

        with self.canvas:
            cx = self.center_x
            cy = self.center_y
            radius = min(self.width, self.height) * 0.39

            Color(0.25, 0.25, 0.3, 1)
            Line(circle=(cx, cy, radius), width=dp(10))

            colour = battery_colour(self.percent)
            Color(*colour)
            Line(
                circle=(cx, cy, radius, 90,
                        90 + (self.percent * 3.6)),
                width=dp(10),
                cap="round"
            )

            angle = radians(self.angle - 90)
            x = cx + radius * cos(angle)
            y = cy + radius * sin(angle)

            Color(*colour)
            Ellipse(
                pos=(x - dp(6), y - dp(6)),
                size=(dp(12), dp(12))
            )


class PowerGraph(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.values = []
        Clock.schedule_interval(lambda dt: self.draw(), 1)

    def add_value(self, value):
        self.values.append(value)
        self.values = self.values[-30:]
        self.draw()

    def draw(self):
        self.canvas.clear()

        with self.canvas:
            Color(0.3, 0.3, 0.35, 1)
            Line(
                points=[
                    self.x, self.y + dp(5),
                    self.right, self.y + dp(5)
                ],
                width=1
            )

            if len(self.values) > 1:
                maximum = max(max(self.values), 1)
                points = []

                for i, value in enumerate(self.values):
                    x = self.x + (
                        self.width * i / (len(self.values) - 1)
                    )
                    y = self.y + (
                        dp(10) + (value / maximum) *
                        (self.height - dp(20))
                    )
                    points.extend([x, y])

                Color(0.3, 0.65, 1, 1)
                Line(points=points, width=dp(2))


class BatteryApp(App):
    dark_mode = False

    def build(self):
        self.title = "Battery App"
        self.percent = 0

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(10)
        )

        self.apply_theme()

        header = BoxLayout(size_hint_y=None, height=dp(45))

        title = Label(
            text="[b]Battery App[/b]",
            markup=True,
            font_size="22sp"
        )

        settings = Button(
            text="⚙",
            size_hint_x=None,
            width=dp(55),
            on_release=self.settings
        )

        about = Button(
            text="About",
            size_hint_x=None,
            width=dp(75),
            on_release=self.about
        )

        header.add_widget(title)
        header.add_widget(settings)
        header.add_widget(about)
        self.root_layout.add_widget(header)

        circle_area = FloatLayout(size_hint_y=None, height=dp(235))

        self.circle = BatteryCircle(
            size_hint=(None, None),
            size=(dp(220), dp(220)),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )

        self.percentage_label = Label(
            text="Reading...",
            font_size="36sp",
            bold=True,
            size_hint=(None, None),
            size=(dp(180), dp(65)),
            pos_hint={"center_x": 0.5, "center_y": 0.5}
        )

        circle_area.add_widget(self.circle)
        circle_area.add_widget(self.percentage_label)
        self.root_layout.add_widget(circle_area)

        self.status_label = Label(
            text="Checking battery...",
            font_size="19sp",
            size_hint_y=None,
            height=dp(35)
        )
        self.root_layout.add_widget(self.status_label)

        self.details = GridLayout(
            cols=2,
            spacing=dp(10),
            size_hint_y=None,
            height=dp(100)
        )

        self.temperature_label = Label(text="Temperature: --")
        self.voltage_label = Label(text="Voltage: --")
        self.health_label = Label(text="Health: --")
        self.watts_label = Label(text="Power: --")

        for item in [
            self.temperature_label,
            self.voltage_label,
            self.health_label,
            self.watts_label
        ]:
            self.details.add_widget(item)

        self.root_layout.add_widget(self.details)

        self.root_layout.add_widget(
            Label(
                text="Charging power graph",
                size_hint_y=None,
                height=dp(25)
            )
        )

        self.graph = PowerGraph(size_hint_y=None, height=dp(100))
        self.root_layout.add_widget(self.graph)

        self.info_label = Label(
            text="Waiting for battery information",
            font_size="12sp",
            size_hint_y=None,
            height=dp(25)
        )
        self.root_layout.add_widget(self.info_label)

        Clock.schedule_once(self.update_battery, 1)
        Clock.schedule_interval(self.update_battery, 3)

        return self.root_layout

    def apply_theme(self):
        if self.dark_mode:
            self.root_layout.background_color = (0.04, 0.04, 0.07, 1)
            from kivy.core.window import Window
            Window.clearcolor = (0.04, 0.04, 0.07, 1)
        else:
            from kivy.core.window import Window
            Window.clearcolor = (0.10, 0.10, 0.13, 1)

    def get_battery_data(self):
        if not ANDROID_AVAILABLE:
            raise Exception("Android battery access unavailable")

        activity = PythonActivity.mActivity
        intent_filter = IntentFilter(Intent.ACTION_BATTERY_CHANGED)

        intent = activity.registerReceiver(None, intent_filter)

        if intent is None:
            raise Exception("Battery information unavailable")

        level = intent.getIntExtra("level", -1)
        scale = intent.getIntExtra("scale", 100)
        percent = int(level * 100 / scale) if scale > 0 else 0

        status = intent.getIntExtra("status", -1)
        plugged = intent.getIntExtra("plugged", 0)

        voltage = intent.getIntExtra("voltage", 0)
        temperature = intent.getIntExtra("temperature", -1)
        health = intent.getIntExtra("health", -1)

        if status == 5:
            charging_status = "Full"
        elif plugged == 0:
            charging_status = "Discharging"
        elif status == 2:
            charging_status = "Charging"
        elif status == 4:
            charging_status = "Not charging"
        else:
            charging_status = "Connected"

        health_names = {
            1: "Unknown",
            2: "Good",
            3: "Overheat",
            4: "Dead",
            5: "Over voltage",
            6: "Failure",
            7: "Cold"
        }

        current = None
        watts = None

        try:
            manager = activity.getSystemService("batterymanager")
            current = manager.getIntProperty(2)

            if current != -(2**31) and voltage > 0:
                watts = abs(current) * voltage / 1000000000
        except Exception:
            pass

        return {
            "percent": percent,
            "status": charging_status,
            "voltage": voltage,
            "temperature": temperature,
            "health": health_names.get(health, "Unknown"),
            "watts": watts
        }

    def update_battery(self, dt):
        try:
            data = self.get_battery_data()

            self.percent = data["percent"]
            self.circle.percent = self.percent

            colour = battery_colour(self.percent)
            self.percentage_label.text = str(self.percent) + "%"
            self.percentage_label.color = colour

            self.status_label.text = data["status"]

            if data["temperature"] >= 0:
                temp = data["temperature"] / 10
                self.temperature_label.text = (
                    f"Temperature: {temp:.1f} °C"
                )

            if data["voltage"] > 0:
                self.voltage_label.text = (
                    f"Voltage: {data['voltage'] / 1000:.2f} V"
                )

            self.health_label.text = "Health: " + data["health"]

            if data["watts"] is not None:
                self.watts_label.text = (
                    f"Power: {data['watts']:.2f} W"
                )
                self.graph.add_value(data["watts"])
            else:
                self.watts_label.text = "Power: Unavailable"

            self.info_label.text = "Live Android battery information"

        except Exception as error:
            self.status_label.text = "Battery reading unavailable"
            self.info_label.text = str(error)[:65]

    def settings(self, instance):
        content = BoxLayout(
            orientation="vertical",
            padding=dp(15),
            spacing=dp(15)
        )

        toggle = Button(
            text="Toggle dark mode",
            size_hint_y=None,
            height=dp(50)
        )

        close = Button(
            text="Close",
            size_hint_y=None,
            height=dp(45)
        )

        popup = Popup(
            title="Settings",
            content=content,
            size_hint=(0.85, 0.35)
        )

        toggle.bind(on_release=lambda x: self.toggle_theme())
        close.bind(on_release=popup.dismiss)

        content.add_widget(toggle)
        content.add_widget(close)
        popup.open()

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.apply_theme()

    def about(self, instance):
        Popup(
            title="About Battery App",
            content=Label(
                text="Battery App\n\n"
                     "Live Android battery information.\n"
                     "Made with Python and Kivy."
            ),
            size_hint=(0.8, 0.4)
        ).open()


if __name__ == "__main__":
    BatteryApp().run()
