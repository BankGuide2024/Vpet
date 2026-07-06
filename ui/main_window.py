"""VPet 主窗口。"""
import tkinter as tk
from game.game_api import GameAPI
from ui.pet_widget import PetWidget
from ui.stat_bars import StatBars
from ui.dialog_panel import DialogPanel


class MainWindow:
    """VPet 桌面应用主窗口。"""

    def __init__(self):
        self.api = GameAPI()
        self._pending_event = None
        self._refresh_timer = None
        self._auto_event_timer = None

        # 初始化游戏
        self._init_result = self.api.initialize()

        # 创建窗口
        self.window = tk.Tk()
        self.window.title(f"🐱 {self._init_result['pet']['name']} - VPet")
        self.window.geometry("640x520")
        self.window.configure(bg="#f0f0f0")
        self.window.protocol("WM_DELETE_WINDOW", self._on_close)

        self._last_stats = {}  # 缓存上次的数值，避免重复刷新导致闪烁
        self.mode_label = None

        self._build_ui()
        self._process_init()
        self._start_refresh()
        self._start_auto_events()

    def _build_ui(self) -> None:
        """构建 UI 布局。"""
        # 顶栏
        top_frame = tk.Frame(self.window, bg="#ff9800", height=32)
        top_frame.pack(fill="x")
        tk.Label(
            top_frame, text="🐱 VPet 虚拟AI宠物",
            font=("Microsoft YaHei", 11, "bold"),
            bg="#ff9800", fg="white",
        ).pack(side="left", padx=10, pady=4)

        self.mode_label = tk.Label(
            top_frame, text="💬 日常", font=("Microsoft YaHei", 9),
            bg="#ff9800", fg="white",
        )
        self.mode_label.pack(side="right", padx=10, pady=4)

        # 中间区域（宠物 + 对话）
        middle = tk.Frame(self.window, bg="#f0f0f0")
        middle.pack(fill="both", expand=True, padx=5, pady=5)

        # 宠物展示区（左侧）
        self.pet_widget = PetWidget(middle, width=320)
        self.pet_widget.pack(side="left", fill="both", padx=(0, 5))

        # 对话面板（右侧）
        self.dialog = DialogPanel(middle, on_send=self._on_chat_send, width=300)
        self.dialog.pack(side="right", fill="both", expand=True)

        # 状态条
        self.stat_bars = StatBars(self.window)
        self.stat_bars.pack(fill="x", padx=5, pady=(0, 5))

        # 按钮栏
        btn_frame = tk.Frame(self.window, bg="#f0f0f0")
        btn_frame.pack(fill="x", padx=5, pady=(0, 8))

        buttons = [
            ("🍖 喂食", self._on_feed),
            ("🍬 零食", self._on_snack),
            ("✋ 摸头", self._on_pet),
            ("🎾 玩耍", self._on_play),
            ("📋 事件", self._on_event),
        ]
        for text, cmd in buttons:
            btn = tk.Button(
                btn_frame, text=text, command=cmd,
                font=("Microsoft YaHei", 10),
                bg="#fff", relief="solid", borderwidth=1,
                padx=8, pady=3,
            )
            btn.pack(side="left", padx=3)

        # 缩小窗口按钮
        tk.Button(
            btn_frame, text="━ 缩小", command=self._on_minimize,
            font=("Microsoft YaHei", 9), bg="#e0e0e0",
            relief="solid", borderwidth=1, padx=6, pady=3,
        ).pack(side="right", padx=3)

    def _process_init(self) -> None:
        """处理初始化结果。"""
        result = self._init_result

        if result.get("is_new"):
            self.dialog.add_message("系统", f"✨ 欢迎！你遇到了 {result['pet']['name']}！")
        else:
            offline = result.get("offline_duration_minutes", 0)
            if offline > 1:
                self.dialog.add_message("系统", f"⏰ 你离开了 {offline} 分钟。{result['pet']['name']} 在等你~")

        # 显示告警
        for alert in result.get("alerts", []):
            self.dialog.add_message("系统", f"⚠️ {alert}")

        # 初始事件
        pending = result.get("pending_event")
        if pending:
            self._show_event(pending)

        self._refresh_all()

    def _refresh_all(self) -> None:
        """刷新所有 UI 组件（仅在数值变化时重绘，避免闪烁）。"""
        state = self.api.get_state()
        pet = state.get("pet")
        if not pet:
            return

        # 更新模式标签
        if self.mode_label and pet:
            if pet.get("stats", {}).get("happiness", 60) < 30:
                mode = "😢 安慰"
            elif pet.get("stats", {}).get("energy", 90) < 30:
                mode = "😴 休息"
            elif pet.get("stats", {}).get("happiness", 60) > 80:
                mode = "🎾 游戏"
            else:
                mode = "💬 日常"
            self.mode_label.configure(text=mode)

        # 只有数值实际变化时才刷新进度条
        current_stats = {**pet.get("stats", {}), "stage": pet.get("stage", ""),
                         "age_days": pet.get("age_days", 0)}
        if current_stats != self._last_stats:
            self._last_stats = current_stats
            self.pet_widget.update_display(pet)
            self.stat_bars.update(pet)

    def _on_chat_send(self, text: str) -> None:
        """发送聊天消息。"""
        self.dialog.add_message("你", text)
        result = self.api.chat(text)
        reply = result.get("message", "喵~")
        self.dialog.add_message(self._init_result["pet"]["name"], reply)
        self.pet_widget.show_bubble(reply[:30] + ("..." if len(reply) > 30 else ""))
        self._refresh_all()

        # 检查剧情事件
        story = result.get("story_event")
        if story:
            self._show_event(story)

    def _on_feed(self) -> None:
        result = self.api.interact("feed_kibble")
        self._handle_interaction(result)

    def _on_snack(self) -> None:
        result = self.api.interact("feed_snack")
        self._handle_interaction(result)

    def _on_pet(self) -> None:
        result = self.api.interact("pet")
        self._handle_interaction(result)

    def _on_play(self) -> None:
        result = self.api.interact("play")
        self._handle_interaction(result)

    def _handle_interaction(self, result: dict) -> None:
        """处理互动结果。"""
        name = self._init_result["pet"]["name"]
        msg = result.get("message", "")
        if result.get("blocked"):
            self.dialog.add_message("系统", msg)
        else:
            self.dialog.add_message(name, msg)
            # 显示数值变化
            sc = result.get("stat_changes", {})
            gc = result.get("growth_changes", {})
            if sc or gc:
                changes = []
                for k, v in {**sc, **gc}.items():
                    changes.append(f"{k} {'+' if v >= 0 else ''}{v}")
                self.dialog.add_message("系统", "  ".join(changes))

        self.pet_widget.show_bubble(msg[:30])
        self._refresh_all()

        # 检查剧情事件
        story = result.get("story_event")
        if story:
            self._show_event(story)

    def _on_event(self) -> None:
        """查看待处理事件。"""
        pending = self.api.get_pending_events()
        if pending:
            self._show_event(pending[0])
        else:
            self.dialog.add_message("系统", "📋 没有待处理的事件喵~")

    def _show_event(self, event: dict) -> None:
        """显示事件选择面板。"""
        self._pending_event = event
        self.dialog.show_event(event, self._on_event_choice)

    def _on_event_choice(self, choice_index: int) -> None:
        """处理事件选择。"""
        if not self._pending_event:
            return

        name = self._init_result["pet"]["name"]
        event_id = self._pending_event["id"]
        result = self.api.handle_event_choice(event_id, choice_index)
        self.dialog.hide_event()
        self._pending_event = None

        if "error" in result:
            self.dialog.add_message("系统", f"❌ {result['error']}")
        else:
            msg = result.get("message", "喵~")
            self.dialog.add_message(name, msg)
            self.pet_widget.show_bubble(msg[:40])
            sc = result.get("stat_changes", {})
            gc = result.get("growth_changes", {})
            if sc or gc:
                changes = []
                for k, v in {**sc, **gc}.items():
                    changes.append(f"{k} {'+' if v >= 0 else ''}{v}")
                self.dialog.add_message("系统", "  ".join(changes))

        self._refresh_all()

    def _start_refresh(self) -> None:
        """启动定时刷新。"""
        self._refresh_all()
        self._refresh_timer = self.window.after(500, self._start_refresh)

    def _start_auto_events(self) -> None:
        """定时检查是否有自动事件触发（每 30 秒）。"""
        try:
            evt = self.api.trigger_random_event()
            if evt:
                self._show_event(evt)
        except Exception:
            pass
        self._auto_event_timer = self.window.after(30000, self._start_auto_events)

    def _on_minimize(self) -> None:
        """缩小窗口。"""
        self.window.iconify()

    def _on_close(self) -> None:
        """关闭窗口。"""
        if self._refresh_timer:
            self.window.after_cancel(self._refresh_timer)
        if self._auto_event_timer:
            self.window.after_cancel(self._auto_event_timer)
        try:
            self.api.close()
        except Exception:
            pass
        self.window.destroy()

    def run(self) -> None:
        """启动主循环。"""
        self.window.mainloop()
