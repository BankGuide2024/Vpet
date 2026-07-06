"""对话/事件面板组件。"""
import tkinter as tk
from tkinter import scrolledtext


class DialogPanel(tk.Frame):
    """对话显示和输入面板。"""

    def __init__(self, parent, on_send=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(bg="#fff")

        self.on_send = on_send

        # 对话显示区
        self.chat_display = scrolledtext.ScrolledText(
            self, height=12, font=("Microsoft YaHei", 10),
            state="disabled", wrap=tk.WORD, bg="#fffef5"
        )
        self.chat_display.pack(fill="both", expand=True, padx=5, pady=(5, 0))

        # 事件选项区（默认隐藏）
        self.event_frame = tk.Frame(self, bg="#fff3e0", height=120)
        self.event_title = tk.Label(
            self.event_frame, text="", font=("Microsoft YaHei", 11, "bold"),
            bg="#fff3e0", fg="#e65100", wraplength=280,
        )
        self.event_title.pack(pady=(5, 0))
        self.event_buttons_frame = tk.Frame(self.event_frame, bg="#fff3e0")
        self.event_buttons_frame.pack(pady=5)
        self._event_buttons = []

        # 输入区
        input_frame = tk.Frame(self, bg="#fff", height=40)
        input_frame.pack(fill="x", padx=5, pady=5)

        self.entry = tk.Entry(
            input_frame, font=("Microsoft YaHei", 11),
            relief="solid", borderwidth=1
        )
        self.entry.pack(side="left", fill="both", expand=True)
        self.entry.bind("<Return>", self._on_send_click)

        self.send_btn = tk.Button(
            input_frame, text="发送", command=self._on_send_click,
            bg="#ff9800", fg="white", font=("Microsoft YaHei", 10),
            relief="flat", padx=12,
        )
        self.send_btn.pack(side="right", padx=(5, 0))

    def _on_send_click(self, event=None) -> None:
        text = self.entry.get().strip()
        if text and self.on_send:
            self.on_send(text)
            self.entry.delete(0, tk.END)

    def add_message(self, speaker: str, text: str) -> None:
        """添加一条消息到对话区。"""
        self.chat_display.configure(state="normal")
        if speaker == "你":
            self.chat_display.insert(tk.END, f"\n{speaker}: {text}\n", "user")
            self.chat_display.tag_config("user", foreground="#1565c0")
        else:
            self.chat_display.insert(tk.END, f"\n{speaker}: {text}\n", "pet")
            self.chat_display.tag_config("pet", foreground="#e65100")
        self.chat_display.see(tk.END)
        self.chat_display.configure(state="disabled")

    def show_event(self, event: dict, on_choice) -> None:
        """显示事件面板，供用户选择。"""
        # 清理旧按钮
        for btn in self._event_buttons:
            btn.destroy()
        self._event_buttons.clear()

        self.event_title.configure(text=f"{event['title']}\n{event['content']}")

        choices = event.get("choices", [])
        if isinstance(choices, str):
            import json
            choices = json.loads(choices)
        for i, choice in enumerate(choices):
            btn = tk.Button(
                self.event_buttons_frame,
                text=f"{i+1}. {choice['text']}",
                command=lambda idx=i: on_choice(idx),
                font=("Microsoft YaHei", 9),
                bg="#fff", relief="solid", borderwidth=1,
                wraplength=250, anchor="w", justify="left",
            )
            btn.pack(fill="x", pady=2)
            self._event_buttons.append(btn)

        self.event_frame.pack(fill="x", before=self.entry.master, padx=5)

    def hide_event(self) -> None:
        """隐藏事件面板。"""
        self.event_frame.pack_forget()
        for btn in self._event_buttons:
            btn.destroy()
        self._event_buttons.clear()
