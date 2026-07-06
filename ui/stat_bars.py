"""数值状态条组件。"""
import tkinter as tk


class StatBars(tk.Frame):
    """显示宠物四项核心数值的进度条。"""

    STATS_CONFIG = [
        ("饱腹", "hunger", "#ff9800"),
        ("愉悦", "happiness", "#ffc107"),
        ("精力", "energy", "#4caf50"),
        ("健康", "health", "#f44336"),
    ]

    BAR_WIDTH = 150
    BAR_HEIGHT = 14

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(height=50, bg="#fafafa")

        self._bars = {}   # stat_key -> (canvas, bar_id, label_widget)
        self._create_bars()

    def _create_bars(self) -> None:
        for i, (name, key, color) in enumerate(self.STATS_CONFIG):
            # 标签
            label = tk.Label(
                self, text=f"{name}:100", font=("Microsoft YaHei", 9),
                bg="#fafafa", fg="#555", width=8, anchor="e"
            )
            label.grid(row=0, column=i * 2, padx=(5, 2), pady=8)

            # 进度条 Canvas
            canvas = tk.Canvas(
                self, width=self.BAR_WIDTH, height=self.BAR_HEIGHT,
                bg="#e0e0e0", highlightthickness=0
            )
            canvas.grid(row=0, column=i * 2 + 1, padx=(0, 8), pady=8)

            # 填充矩形
            bar_id = canvas.create_rectangle(
                0, 0, self.BAR_WIDTH, self.BAR_HEIGHT,
                fill=color, outline="", width=0
            )

            self._bars[key] = (canvas, bar_id, label)

        self.grid_columnconfigure(7, weight=1)

    def update(self, pet_state: dict) -> None:
        """根据宠物状态更新所有进度条。"""
        if not pet_state:
            return
        stats = pet_state.get("stats", {})
        for key, (canvas, bar_id, label) in self._bars.items():
            val = stats.get(key, 0)
            val = max(0, min(100, val))
            # 更新标签
            label.configure(text=f"{self._stat_name(key)}:{val:3d}")
            # 更新进度条宽度
            fill_width = int(self.BAR_WIDTH * val / 100)
            canvas.coords(bar_id, 0, 0, fill_width, self.BAR_HEIGHT)
            # 低数值红色警告
            if val < 20:
                label.configure(fg="#f44336")
            else:
                label.configure(fg="#555")

    def _stat_name(self, key: str) -> str:
        for name, k, _ in self.STATS_CONFIG:
            if k == key:
                return name
        return key
