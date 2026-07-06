"""VPet — 虚拟 AI 宠物桌面养成游戏
CLI 版本：命令行交互界面，用于验证核心玩法。
"""
import sys
# 确保 Windows 终端能正常输出中文
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import sys
from game.game_api import GameAPI


def print_pet_status(pet: dict) -> None:
    if not pet:
        return
    print()
    print(f"🐱 {pet['name']} | {pet['stage']} | 第 {pet['age_days']} 天")
    print(f"   饱腹:{pet['stats']['hunger']:3d}  | 愉悦:{pet['stats']['happiness']:3d}  "
          f"| 精力:{pet['stats']['energy']:3d}  | 健康:{pet['stats']['health']:3d}")
    print(f"   亲密:{pet['growth']['intimacy']:3d}  | 智力:{pet['growth']['intelligence']:3d}  "
          f"| 敏捷:{pet['growth']['agility']:3d}  | 魅力:{pet['growth']['charm']:3d}")
    if pet.get("evolution_branch"):
        print(f"   ✨ 进化方向: {pet['evolution_branch']}")


def print_event(event: dict) -> None:
    print()
    print("=" * 50)
    print(f"📋 {event['title']}")
    print("-" * 50)
    print(event['content'])
    print("-" * 50)
    choices = _get_choices(event)
    for i, choice in enumerate(choices, 1):
        effects_str = ", ".join(
            f"{k}:{'+' if v > 0 else ''}{v}"
            for k, v in choice.get("effects", {}).items()
        )
        print(f"  [{i}] {choice['text']} ({effects_str})")
    print("=" * 50)


def _get_choices(event: dict) -> list:
    """归一化事件选项：兼容 choices 和 choices_json 两种 key。"""
    if "choices" in event and event["choices"]:
        return event["choices"]
    raw = event.get("choices_json", "[]")
    if isinstance(raw, str):
        import json
        return json.loads(raw)
    return raw if isinstance(raw, list) else []


def handle_event_loop(api: GameAPI, event: dict) -> None:
    event_id = event["id"]
    choices = _get_choices(event)
    while True:
        print_event(event)
        choice = input("请选择 (1/2/3): ").strip()
        try:
            idx = int(choice) - 1
        except ValueError:
            print("请输入数字!")
            continue
        if idx < 0 or idx >= len(choices):
            print("选项无效!")
            continue
        result = api.handle_event_choice(event_id, idx)
        if "error" in result:
            print(f"❌ {result['error']}")
            continue
        print(f"\n🐱 {result['message']}")
        sc = result.get("stat_changes", {})
        gc = result.get("growth_changes", {})
        if sc or gc:
            print("  变化:", end=" ")
            for k, v in {**sc, **gc}.items():
                print(f"{k} {'+' if v >= 0 else ''}{v}", end="  ")
            print()
        break


def show_help() -> None:
    print("""
┌──────────────────────────────────────────┐
│         🐱 VPet 虚拟AI宠物 CLI           │
├──────────────────────────────────────────┤
│  命令:                                   │
│    /feed    喂食（猫粮）                  │
│    /snack   喂食（零食）                  │
│    /pet     摸头                         │
│    /play    玩耍                         │
│    /event   查看/处理待处理事件           │
│    /status  查看宠物状态                 │
│    /help    显示此帮助                   │
│    /quit    退出游戏                     │
│                                          │
│  直接输入文字即可聊天！                   │
└──────────────────────────────────────────┘
""")


def main() -> None:
    print("🐱 VPet 虚拟 AI 宠物 v0.1")
    print("正在初始化...")

    api = GameAPI()

    try:
        result = api.initialize()

        if result.get("is_new"):
            print(f"\n✨ 欢迎！你遇到了 {result['pet']['name']}！")
        else:
            offline = result.get("offline_duration_minutes", 0)
            if offline > 0:
                hours = offline // 60
                mins = offline % 60
                if hours > 0:
                    print(f"\n⏰ 你离开了 {hours} 小时 {mins} 分钟。")
                else:
                    print(f"\n⏰ 你离开了 {mins} 分钟。")
            print(f"\n👋 欢迎回来！{result['pet']['name']} 在等你喵~")

        print_pet_status(result.get("pet"))
        show_help()

        pending_event = result.get("pending_event")
        if pending_event:
            print("\n📋 有一个待处理的事件!")
            handle_event_loop(api, pending_event)

        alerts = result.get("alerts", [])
        for alert in alerts:
            print(f"⚠️  {alert}")

        while True:
            try:
                user_input = input("\n你: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\n🐱 再见喵~")
                break

            if not user_input:
                continue

            if user_input.startswith("/"):
                cmd = user_input.lower()

                if cmd == "/quit":
                    print("🐱 主人再见喵~")
                    break
                elif cmd == "/help":
                    show_help()
                    continue
                elif cmd == "/status":
                    state = api.get_state()
                    print_pet_status(state.get("pet"))
                    for a in state.get("alerts", []):
                        print(f"⚠️  {a}")
                    continue
                elif cmd == "/feed":
                    result = api.interact("feed_kibble")
                elif cmd == "/snack":
                    result = api.interact("feed_snack")
                elif cmd == "/pet":
                    result = api.interact("pet")
                elif cmd == "/play":
                    result = api.interact("play")
                elif cmd == "/event":
                    pending = api.get_pending_events()
                    if pending:
                        for evt in pending:
                            handle_event_loop(api, evt)
                    else:
                        print("📋 没有待处理的事件喵~")
                    continue
                else:
                    print(f"未知命令: {cmd}。输入 /help 查看可用命令。")
                    continue

                if result.get("blocked"):
                    print(f"🐱 {result.get('message', '...')}")
                else:
                    print(f"🐱 {result.get('message', '...')}")
                    sc = result.get("stat_changes", {})
                    gc = result.get("growth_changes", {})
                    if sc or gc:
                        print("  数值:", end=" ")
                        for k, v in {**sc, **gc}.items():
                            print(f"{k} {'+' if v >= 0 else ''}{v}", end="  ")
                        print()

                story_event = result.get("story_event")
                if story_event:
                    print("\n📖 剧情事件触发!")
                    handle_event_loop(api, story_event)

                print_pet_status(result.get("pet"))
            else:
                result = api.chat(user_input)
                print(f"🐱 {result.get('message', '...')}")
                print_pet_status(result.get("pet"))

    finally:
        api.close()


if __name__ == "__main__":
    main()
