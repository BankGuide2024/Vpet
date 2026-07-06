"""VPet — 虚拟 AI 宠物桌面养成游戏。"""
import sys
import io

# 确保 Windows 终端能正常输出中文
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from ui.main_window import MainWindow


def main() -> None:
    """启动 VPet 桌面应用。"""
    print("🐱 正在启动 VPet...")
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
