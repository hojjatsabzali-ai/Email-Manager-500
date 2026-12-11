import json
from pathlib import Path
from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label

DATA_FILE = Path("accounts.json")

KV = r"""
<Root>:
    orientation: "vertical"
    padding: "12dp"
    spacing: "8dp"

    Label:
        text: "Email Manager 500"
        size_hint_y: None
        height: "42dp"
        font_size: "22sp"
        bold: True

    Label:
        text: "مدیریت آدرس‌های ایمیل (بدون ساخت خودکار حساب)"
        size_hint_y: None
        height: "28dp"
        font_size: "14sp"

    TextInput:
        id: email
        hint_text: "آدرس ایمیل"
        multiline: False
        size_hint_y: None
        height: "46dp"

    Spinner:
        id: service
        text: "سرویس ایمیل"
        values: ["Gmail", "Outlook", "Yahoo", "Proton Mail", "سایر"]
        size_hint_y: None
        height: "46dp"

    TextInput:
        id: note
        hint_text: "یادداشت اختیاری (رمز عبور را اینجا وارد نکنید)"
        multiline: False
        size_hint_y: None
        height: "46dp"

    BoxLayout:
        size_hint_y: None
        height: "46dp"
        spacing: "8dp"
        Button:
            text: "افزودن حساب"
            on_release: root.add_account()
        Button:
            text: "پاک کردن فرم"
            on_release: root.clear_form()

    Label:
        id: count
        text: "تعداد حساب‌ها: ۰ از ۵۰۰"
        size_hint_y: None
        height: "30dp"

    ScrollView:
        do_scroll_x: False
        GridLayout:
            id: items
            cols: 1
            spacing: "6dp"
            size_hint_y: None
            height: self.minimum_height
"""

class Root(BoxLayout):
    status = StringProperty("")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.accounts = []
        self.load_accounts()
        self.refresh()

    def load_accounts(self):
        try:
            if DATA_FILE.exists():
                self.accounts = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            self.accounts = []

    def save_accounts(self):
        DATA_FILE.write_text(
            json.dumps(self.accounts, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def add_account(self):
        email = self.ids.email.text.strip()
        service = self.ids.service.text
        note = self.ids.note.text.strip()

        if "@" not in email or "." not in email.split("@")[-1]:
            self.show_message("لطفاً یک آدرس ایمیل معتبر وارد کنید.")
            return
        if service == "سرویس ایمیل":
            self.show_message("لطفاً سرویس ایمیل را انتخاب کنید.")
            return
        if len(self.accounts) >= 500:
            self.show_message("ظرفیت این نسخه ۵۰۰ آدرس است.")
            return
        if any(a["email"].lower() == email.lower() for a in self.accounts):
            self.show_message("این آدرس قبلاً ثبت شده است.")
            return

        self.accounts.append({"email": email, "service": service, "note": note})
        self.save_accounts()
        self.clear_form()
        self.refresh()

    def clear_form(self):
        self.ids.email.text = ""
        self.ids.service.text = "سرویس ایمیل"
        self.ids.note.text = ""

    def refresh(self):
        if "items" not in self.ids:
            return
        self.ids.items.clear_widgets()
        self.ids.count.text = f"تعداد حساب‌ها: {len(self.accounts)} از ۵۰۰"
        for index, account in enumerate(self.accounts):
            row = BoxLayout(size_hint_y=None, height="62dp", spacing="6dp")
            label = Label(
                text=f'{account["email"]}  •  {account["service"]}',
                halign="left",
                valign="middle",
                size_hint_x=0.78
            )
            label.bind(size=lambda inst, val: setattr(inst, "text_size", val))
            delete_btn = Button(text="حذف", size_hint_x=0.22)
            delete_btn.bind(on_release=lambda btn, i=index: self.delete_account(i))
            row.add_widget(label)
            row.add_widget(delete_btn)
            self.ids.items.add_widget(row)

    def delete_account(self, index):
        del self.accounts[index]
        self.save_accounts()
        self.refresh()

    def show_message(self, message):
        Popup(
            title="پیام",
            content=Label(text=message),
            size_hint=(0.85, 0.3)
        ).open()

class EmailManagerApp(App):
    def build(self):
        Builder.load_string(KV)
        return Root()

if __name__ == "__main__":
    EmailManagerApp().run()
