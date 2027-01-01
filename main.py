import os
import json
import calendar
from datetime import datetime

import jdatetime
import arabic_reshaper
from bidi.algorithm import get_display

from kivy.app import App
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle


PURPLE = (0.48, 0.25, 0.85, 1)
DARK = (0.07, 0.07, 0.10, 1)
CARD = (0.13, 0.13, 0.18, 1)
WHITE = (1, 1, 1, 1)
GRAY = (0.68, 0.68, 0.73, 1)
SELECTED = (0.35, 0.18, 0.65, 1)

Window.clearcolor = DARK

FONT = (
    "/storage/emulated/0/Download/"
    "Noto_Naskh_Arabic/static/NotoNaskhArabic-Regular.ttf"
)

if os.path.exists(FONT):
    LabelBase.register(name="Persian", fn_regular=FONT)
    FONT_NAME = "Persian"
else:
    FONT_NAME = "Roboto"


def fa(text):
    return get_display(
        arabic_reshaper.reshape(str(text))
    )


def jalali_to_gregorian(date_text):
    year, month, day = map(
        int, date_text.split("-")
    )
    return jdatetime.date(
        year, month, day
    ).togregorian()


def gregorian_to_jalali(date_text):
    date_obj = datetime.strptime(
        date_text, "%Y-%m-%d"
    ).date()

    return jdatetime.date.fromgregorian(
        date=date_obj
    ).strftime("%Y-%m-%d")


MONTHS = [
    "فروردین", "اردیبهشت", "خرداد",
    "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر",
    "دی", "بهمن", "اسفند"
]

WEEKDAYS = [
    "شنبه", "یکشنبه", "دوشنبه",
    "سه‌شنبه", "چهارشنبه", "پنجشنبه",
    "جمعه"
]


class PersianTextInput(TextInput):

    def __init__(self, **kwargs):
        self.raw_text = ""
        self._updating = False
        super().__init__(**kwargs)

    def insert_text(self, substring, from_undo=False):
        if self._updating:
            return

        self.raw_text += substring
        self._update_persian_display()

    def do_backspace(self, from_undo=False, mode="bkspc"):
        if self.raw_text:
            self.raw_text = self.raw_text[:-1]

        self._update_persian_display()

    def _update_persian_display(self):
        self._updating = True
        self.text = fa(self.raw_text)
        self.cursor = (len(self.text), 0)
        self._updating = False

    def clear_input(self):
        self.raw_text = ""
        self._update_persian_display()


class ReminderCard(BoxLayout):

    def __init__(self, note, date_text, time_text, **kwargs):
        super().__init__(**kwargs)

        self.orientation = "vertical"
        self.size_hint_y = None
        self.height = dp(110)
        self.padding = dp(12)
        self.spacing = dp(5)

        with self.canvas.before:
            Color(*CARD)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(14)]
            )

        self.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        note_label = Label(
            text=fa(note),
            font_name=FONT_NAME,
            font_size=dp(18),
            color=WHITE,
            halign="right",
            valign="middle",
            size_hint_y=0.6
        )

        note_label.bind(
            size=lambda obj, value: setattr(
                obj, "text_size", value
            )
        )

        date_label = Label(
            text=fa(
                "تاریخ: " + date_text +
                "    ساعت: " + time_text
            ),
            font_name=FONT_NAME,
            font_size=dp(14),
            color=GRAY,
            halign="right",
            valign="middle",
            size_hint_y=0.4
        )

        date_label.bind(
            size=lambda obj, value: setattr(
                obj, "text_size", value
            )
        )

        self.add_widget(note_label)
        self.add_widget(date_label)

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size


class ReminderApp(App):

    def build(self):

        self.title = "یادآور من"
        self.reminders = []

        self.file_path = os.path.join(
            self.user_data_dir,
            "reminders.json"
        )

        self.load_reminders()

        today = jdatetime.date.today()

        self.selected_year = today.year
        self.selected_month = today.month
        self.selected_day = today.day

        self.selected_hour = 18
        self.selected_minute = 30

        scroll = ScrollView(
            do_scroll_x=False
        )

        root = BoxLayout(
            orientation="vertical",
            padding=dp(16),
            spacing=dp(12),
            size_hint_y=None
        )

        root.bind(
            minimum_height=root.setter("height")
        )

        scroll.add_widget(root)

        # عنوان برنامه

        root.add_widget(self.make_label(
            "یادآور من", 30, WHITE, 55
        ))

        root.add_widget(self.make_label(
            "یادداشت‌ها و کارهای مهمت رو فراموش نکن",
            15, GRAY, 35
        ))

        # متن یادآور

        root.add_widget(self.make_label(
            "متن یادآور", 18, WHITE, 35
        ))

        self.note = PersianTextInput(
            hint_text=fa("متن یادداشت خود را بنویس..."),
            font_name=FONT_NAME,
            font_size=dp(18),
            foreground_color=WHITE,
            hint_text_color=GRAY,
            background_color=CARD,
            cursor_color=PURPLE,
            multiline=True,
            halign="right",
            padding=dp(12),
            size_hint_y=None,
            height=dp(130)
        )

        root.add_widget(self.note)

        # تقویم

        root.add_widget(self.make_label(
            "انتخاب تاریخ شمسی", 20, WHITE, 45
        ))

        self.date_display = self.make_label(
            "", 17, PURPLE, 40
        )
        root.add_widget(self.date_display)

        month_bar = BoxLayout(
            size_hint_y=None,
            height=dp(45),
            spacing=dp(8)
        )

        prev_button = self.make_button(
            "ماه قبل", 14, PURPLE
        )
        prev_button.bind(
            on_release=lambda x: self.change_month(-1)
        )

        next_button = self.make_button(
            "ماه بعد", 14, PURPLE
        )
        next_button.bind(
            on_release=lambda x: self.change_month(1)
        )

        self.month_label = Label(
            text="",
            font_name=FONT_NAME,
            font_size=dp(17),
            color=WHITE
        )

        month_bar.add_widget(prev_button)
        month_bar.add_widget(self.month_label)
        month_bar.add_widget(next_button)

        root.add_widget(month_bar)

        self.calendar_grid = GridLayout(
            cols=7,
            spacing=dp(4),
            size_hint_y=None,
            height=dp(300)
        )

        root.add_widget(self.calendar_grid)

        self.update_calendar()

        # انتخاب ساعت

        root.add_widget(self.make_label(
            "انتخاب ساعت", 20, WHITE, 45
        ))

        self.hour_display = self.make_label(
            "", 18, PURPLE, 40
        )
        root.add_widget(self.hour_display)

        self.hour_grid = GridLayout(
            cols=6,
            spacing=dp(5),
            size_hint_y=None,
            height=dp(180)
        )

        root.add_widget(self.hour_grid)

        for hour in range(24):
            btn = self.make_button(
                f"{hour:02d}", 15, CARD
            )
            btn.bind(
                on_release=lambda x, h=hour: self.select_hour(h)
            )
            self.hour_grid.add_widget(btn)

        self.update_time_buttons()

        # انتخاب دقیقه

        root.add_widget(self.make_label(
            "انتخاب دقیقه", 20, WHITE, 45
        ))

        self.minute_display = self.make_label(
            "", 18, PURPLE, 40
        )
        root.add_widget(self.minute_display)

        self.minute_grid = GridLayout(
            cols=6,
            spacing=dp(5),
            size_hint_y=None,
            height=dp(450)
        )

        root.add_widget(self.minute_grid)

        for minute in range(60):
            btn = self.make_button(
                f"{minute:02d}", 14, CARD
            )
            btn.bind(
                on_release=lambda x, m=minute: self.select_minute(m)
            )
            self.minute_grid.add_widget(btn)

        self.update_minute_buttons()

        # وضعیت

        self.status = self.make_label(
            "", 15, GRAY, 40
        )
        root.add_widget(self.status)

        # ذخیره

        save_button = self.make_button(
            "ذخیره یادآور", 20, PURPLE
        )
        save_button.height = dp(65)
        save_button.bind(
            on_release=self.save_reminder
        )

        root.add_widget(save_button)

        # فهرست یادآورها

        root.add_widget(self.make_label(
            "یادآورهای من", 23, WHITE, 55
        ))

        self.items_box = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None
        )

        self.items_box.bind(
            minimum_height=self.items_box.setter("height")
        )

        root.add_widget(self.items_box)

        self.show_reminders()

        return scroll

    # ساخت برچسب

    def make_label(self, text, size, color, height):

        return Label(
            text=fa(text),
            font_name=FONT_NAME,
            font_size=dp(size),
            color=color,
            size_hint_y=None,
            height=dp(height),
            halign="center",
            valign="middle"
        )

    # ساخت دکمه

    def make_button(self, text, size, color):

        btn = Button(
            text=fa(text),
            font_name=FONT_NAME,
            font_size=dp(size),
            color=WHITE,
            background_normal="",
            background_down="",
            background_color=color,
            size_hint_y=None,
            height=dp(42)
        )

        return btn

    # تغییر ماه

    def change_month(self, amount):

        self.selected_month += amount

        if self.selected_month > 12:
            self.selected_month = 1
            self.selected_year += 1

        elif self.selected_month < 1:
            self.selected_month = 12
            self.selected_year -= 1

        max_day = jdatetime.j_days_in_month[
            self.selected_month - 1
        ]

        if self.selected_month == 12 and jdatetime.date(
            self.selected_year, 1, 1
        ).isleap():
            max_day = 30

        self.selected_day = min(
            self.selected_day, max_day
        )

        self.update_calendar()

    # ساخت تقویم

    def update_calendar(self):

        self.calendar_grid.clear_widgets()

        self.month_label.text = fa(
            MONTHS[self.selected_month - 1] +
            " " + str(self.selected_year)
        )

        self.date_display.text = fa(
            "تاریخ انتخابی: " +
            f"{self.selected_year:04d}-"
            f"{self.selected_month:02d}-"
            f"{self.selected_day:02d}"
        )

        # روزهای هفته

        for day_name in WEEKDAYS:
            label = Label(
                text=fa(day_name),
                font_name=FONT_NAME,
                font_size=dp(11),
                color=PURPLE
            )
            self.calendar_grid.add_widget(label)

        first_day = jdatetime.date(
            self.selected_year,
            self.selected_month,
            1
        )

        # شروع هفته از شنبه
        offset = (first_day.weekday() + 2) % 7

        max_day = jdatetime.j_days_in_month[
            self.selected_month - 1
        ]

        if self.selected_month == 12 and jdatetime.date(
            self.selected_year, 1, 1
        ).isleap():
            max_day = 30

        for _ in range(offset):
            self.calendar_grid.add_widget(
                Label(text="")
            )

        for day in range(1, max_day + 1):

            color = (
                SELECTED
                if day == self.selected_day
                else CARD
            )

            btn = self.make_button(
                str(day), 14, color
            )

            btn.bind(
                on_release=lambda x, d=day: self.select_day(d)
            )

            self.calendar_grid.add_widget(btn)

        # پر کردن خانه‌های باقی‌مانده

        total = 7 * 6
        remaining = total - len(self.calendar_grid.children)

        for _ in range(remaining):
            self.calendar_grid.add_widget(
                Label(text="")
            )

    # انتخاب روز

    def select_day(self, day):

        self.selected_day = day
        self.update_calendar()

    # انتخاب ساعت

    def select_hour(self, hour):

        self.selected_hour = hour
        self.update_time_buttons()

    # انتخاب دقیقه

    def select_minute(self, minute):

        self.selected_minute = minute
        self.update_minute_buttons()

    # به‌روزرسانی دکمه‌های ساعت

    def update_time_buttons(self):

        self.hour_display.text = fa(
            f"ساعت انتخابی: {self.selected_hour:02d}"
        )

        for index, btn in enumerate(self.hour_grid.children):
            hour = 23 - index
            btn.background_color = (
                SELECTED
                if hour == self.selected_hour
                else CARD
            )

    # به‌روزرسانی دکمه‌های دقیقه

    def update_minute_buttons(self):

        self.minute_display.text = fa(
            f"دقیقه انتخابی: {self.selected_minute:02d}"
        )

        for index, btn in enumerate(self.minute_grid.children):
            minute = 59 - index
            btn.background_color = (
                SELECTED
                if minute == self.selected_minute
                else CARD
            )

    # بارگذاری یادآورها

    def load_reminders(self):

        try:
            if os.path.exists(self.file_path):
                with open(
                    self.file_path,
                    "r",
                    encoding="utf-8"
                ) as file:
                    self.reminders = json.load(file)

        except Exception:
            self.reminders = []

    # ذخیره فایل

    def save_to_file(self):

        with open(
            self.file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.reminders,
                file,
                ensure_ascii=False,
                indent=4
            )

    # ذخیره یادآور

    def save_reminder(self, instance):

        note = self.note.raw_text.strip()

        date_text = (
            f"{self.selected_year:04d}-"
            f"{self.selected_month:02d}-"
            f"{self.selected_day:02d}"
        )

        time_text = (
            f"{self.selected_hour:02d}:"
            f"{self.selected_minute:02d}"
        )

        if not note:
            self.status.text = fa(
                "لطفاً متن یادآور را وارد کن"
            )
            return

        try:
            gregorian_date = jalali_to_gregorian(
                date_text
            )

            reminder_time = datetime.strptime(
                time_text, "%H:%M"
            ).time()

            reminder_datetime = datetime.combine(
                gregorian_date,
                reminder_time
            )

        except Exception:
            self.status.text = fa(
                "تاریخ یا ساعت درست نیست"
            )
            return

        if reminder_datetime <= datetime.now():
            self.status.text = fa(
                "این زمان گذشته است؛ زمان دیگری انتخاب کن"
            )
            return

        new_reminder = {
            "note": note,
            "date": date_text,
            "time": time_text
        }

        self.reminders.append(new_reminder)

        try:
            self.save_to_file()

        except Exception:
            self.status.text = fa(
                "ذخیره اطلاعات انجام نشد"
            )
            return

        self.note.clear_input()

        self.status.text = fa(
            "یادآور با موفقیت ذخیره شد"
        )

        self.show_reminders()

    # نمایش یادآورها

    def show_reminders(self):

        self.items_box.clear_widgets()

        if not self.reminders:

            self.items_box.add_widget(
                self.make_label(
                    "هنوز یادآوری ثبت نکردی",
                    16, GRAY, 60
                )
            )
            return

        for item in reversed(self.reminders):

            date_text = item.get("date", "")
            time_text = item.get("time", "")
            note = item.get("note", "")

            try:
                if int(date_text.split("-")[0]) > 1700:
                    date_text = gregorian_to_jalali(
                        date_text
                    )
            except Exception:
                pass

            card = ReminderCard(
                note=note,
                date_text=date_text,
                time_text=time_text
            )

            self.items_box.add_widget(card)


if __name__ == "__main__":
    ReminderApp().run()
