"""宠物形象展示组件。"""
import tkinter as tk
import random


class PetWidget(tk.Frame):
    """显示宠物形象的 Canvas 组件。"""

    STAGE_EMOJI = {
        "幼年期": "🐱",
        "少年期": "😺",
        "成年期": "😸",
    }

    MOOD_COLORS = {
        "happy": "#ffe0b2",    # 开心 - 暖橙
        "neutral": "#f5f5dc",  # 中性 - 米色
        "sad": "#b3d9ff",      # 难过 - 淡蓝
        "tired": "#d9d9d9",    # 疲惫 - 灰色
        "hungry": "#ffccbc",   # 饿 - 浅红
        "sick": "#ffcdd2",     # 生病 - 粉色
    }

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(height=280, bg="#f5f5dc")

        self.canvas = tk.Canvas(self, height=260, bg="#f5f5dc", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        # 宠物文字
        self.pet_text = self.canvas.create_text(
            160, 110, text="🐱", font=("Segoe UI Emoji", 80), anchor="center"
        )
        # 名字标签
        self.name_text = self.canvas.create_text(
            160, 185, text="小橘", font=("Microsoft YaHei", 14, "bold"),
            fill="#555", anchor="center"
        )
        # 状态标签
        self.stage_text = self.canvas.create_text(
            160, 208, text="幼年期 · 第0天", font=("Microsoft YaHei", 10),
            fill="#888", anchor="center"
        )
        # 气泡文字（宠物说话时显示）
        self.bubble_bg = self.canvas.create_rectangle(
            80, 10, 240, 60, fill="#fff", outline="#ddd", state="hidden"
        )
        self.bubble_text = self.canvas.create_text(
            160, 35, text="", font=("Microsoft YaHei", 10),
            fill="#333", width=150, state="hidden"
        )

        self._blink_timer = None

    def update_display(self, pet_state: dict) -> None:
        """根据宠物状态更新显示。"""
        if not pet_state:
            return

        stage = pet_state.get("stage", "幼年期")
        emoji = self.STAGE_EMOJI.get(stage, "🐱")
        self.canvas.itemconfig(self.pet_text, text=emoji)
        self.canvas.itemconfig(self.name_text, text=pet_state.get("name", ""))
        self.canvas.itemconfig(
            self.stage_text,
            text=f"{stage} · 第{pet_state.get('age_days', 0)}天"
        )

        # 根据状态切换背景色
        stats = pet_state.get("stats", {})
        if stats.get("health", 100) < 30:
            mood = "sick"
        elif stats.get("happiness", 60) > 80:
            mood = "happy"
        elif stats.get("hunger", 80) < 30:
            mood = "hungry"
        elif stats.get("energy", 90) < 30:
            mood = "tired"
        elif stats.get("happiness", 60) < 30:
            mood = "sad"
        else:
            mood = "neutral"

        color = self.MOOD_COLORS.get(mood, "#f5f5dc")
        self.configure(bg=color)
        self.canvas.configure(bg=color)

        # 进化标识
        evo = pet_state.get("evolution_branch")
        if evo:
            self.canvas.itemconfig(self.stage_text, text=f"{stage} · ✨{evo}✨")

    def show_bubble(self, text: str, duration_ms: int = 3000) -> None:
        """显示气泡文字，自动消失。"""
        self.canvas.itemconfig(self.bubble_bg, state="normal")
        self.canvas.itemconfig(self.bubble_text, text=text, state="normal")
        if self._blink_timer:
            self.after_cancel(self._blink_timer)
        self._blink_timer = self.after(duration_ms, self._hide_bubble)

    def _hide_bubble(self) -> None:
        self.canvas.itemconfig(self.bubble_bg, state="hidden")
        self.canvas.itemconfig(self.bubble_text, state="hidden")
