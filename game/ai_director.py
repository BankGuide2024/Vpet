"""AI 叙事导演。

负责所有 LLM 调用：对话生成、事件叙事、记忆提取。
所有方法都有降级策略 —— LLM 失败时返回预设内容。
"""

import json
import os
import random

from dotenv import load_dotenv
from openai import OpenAI

import config

load_dotenv()


# ==================== 降级模板 ====================

FALLBACK_REPLIES = {
    "greeting": [
        "喵~主人来啦！",
        "诶嘿~一直在等主人呢！",
        "喵！今天过得怎么样？",
    ],
    "feed": [
        "喵呜~好吃！谢谢主人！",
        "吧唧吧唧...再来一份喵？",
        "这个超好吃的喵~",
    ],
    "pet": [
        "呼噜呼噜...好舒服喵~",
        "主人的手好温暖...",
        "再摸摸嘛~",
    ],
    "play": [
        "耶！最喜欢和主人玩了喵~",
        "看我的！嘿！哈！",
        "好好玩喵！再来！",
    ],
    "bored": [
        "好无聊喵...主人陪我玩嘛~",
        "今天窗户外面有只小鸟，我看了一下午了...",
        "主人~有没有什么好玩的事？",
    ],
    "tired": [
        "哈欠...好困喵...",
        "本喵要去睡觉了zzz",
        "主人晚安...明天见喵~",
    ],
    "hungry": [
        "肚子咕咕叫了喵...",
        "主人，该喂食了吧？",
        "好饿喵~有没有好吃的？",
    ],
    "happy": [
        "今天超开心的喵！",
        "喵哈哈~心情好好~",
        "生活真美好喵~",
    ],
    "sad": [
        "唔...有点难过喵...",
        "主人，我今天心情不太好...",
        "能陪陪我吗喵...",
    ],
    "default": [
        "喵~",
        "嗯嗯！",
        "是的主人！",
    ],
}

FALLBACK_EVENTS = [
    {
        "title": "窗台的蝴蝶",
        "narrative": "一只漂亮的蝴蝶停在了窗台上，小橘眼睛瞪得圆圆的，尾巴轻轻摇晃...",
        "choices": [
            {"text": "跳起来扑过去！", "effects": {"agility": 3, "happiness": 10}},
            {"text": "静静地观察", "effects": {"intelligence": 3, "charm": 2}},
            {"text": "叫主人来看", "effects": {"intimacy": 5, "charm": 3}},
        ],
    },
    {
        "title": "神秘的快递箱",
        "narrative": "主人把一个新快递箱放在了地上。小橘绕着它转圈，对这个新东西充满了好奇...",
        "choices": [
            {"text": "钻进去探险！", "effects": {"agility": 3, "happiness": 10}},
            {"text": "趴在箱子上面", "effects": {"charm": 3, "intimacy": 2}},
            {"text": "不理它", "effects": {"intelligence": 1}},
        ],
    },
    {
        "title": "午后的阳光",
        "narrative": "温暖的阳光透过窗户洒在地板上，正好照出一个小光斑。小橘盯着光斑，爪子蠢蠢欲动...",
        "choices": [
            {"text": "追光斑！", "effects": {"agility": 3, "happiness": 8}},
            {"text": "在阳光下打盹", "effects": {"energy": 15, "health": 2}},
            {"text": "换个阴凉地方", "effects": {"intelligence": 2}},
        ],
    },
    {
        "title": "奇怪的声音",
        "narrative": "门外传来了奇怪的声音！小橘的耳朵竖了起来，警觉地盯着门口...",
        "choices": [
            {"text": "勇敢地去门口查看", "effects": {"intelligence": 3, "agility": 2}},
            {"text": "躲在主人身后", "effects": {"intimacy": 6, "charm": 3}},
            {"text": "大声喵喵叫", "effects": {"charm": 5}},
        ],
    },
    {
        "title": "主人的袜子",
        "narrative": "地上有一只主人的袜子！小橘凑过去闻了闻，这味道...是主人的味道！",
        "choices": [
            {"text": "叼着袜子到处跑", "effects": {"agility": 3, "happiness": 8}},
            {"text": "把袜子藏到窝里", "effects": {"intimacy": 5, "intelligence": 2}},
            {"text": "装没看见", "effects": {"intelligence": 3}},
        ],
    },
    {
        "title": "梳毛时间",
        "narrative": "小橘看到主人拿出了梳子，打了个滚露出肚皮——是时候梳理毛发了！",
        "choices": [
            {"text": "乖乖趴好让主人梳毛", "effects": {"charm": 5, "intimacy": 5, "happiness": 5}},
            {"text": "自己舔毛，不让碰", "effects": {"intelligence": 3, "agility": 2}},
            {"text": "和梳子玩起来", "effects": {"agility": 4, "happiness": 6}},
        ],
    },
    {
        "title": "下雨天",
        "narrative": "窗外下起了雨，雨滴敲打玻璃的声音让小橘想起了那个雨天的巷子...",
        "choices": [
            {"text": "靠近主人寻求安慰", "effects": {"intimacy": 8, "charm": 3}},
            {"text": "勇敢地站在窗边看雨", "effects": {"intelligence": 4, "agility": 2}},
            {"text": "躲进小窝里", "effects": {"energy": 10, "health": 2}},
        ],
    },
    {
        "title": "新玩具",
        "narrative": "主人拿出了一个新玩具——一根带铃铛的逗猫棒！叮铃铃的声音立刻吸引了小橘的注意...",
        "choices": [
            {"text": "全力追逐！", "effects": {"agility": 5, "happiness": 10, "energy": -5}},
            {"text": "先观察一下", "effects": {"intelligence": 3, "charm": 2}},
            {"text": "和主人一起玩", "effects": {"intimacy": 6, "happiness": 8, "energy": -3}},
        ],
    },
    {
        "title": "夜深了",
        "narrative": "夜已经深了，但小橘精力充沛。猫的夜间本能觉醒了——这是狩猎时间！",
        "choices": [
            {"text": "在屋子里疯狂跑酷", "effects": {"agility": 5, "happiness": 8, "energy": -10}},
            {"text": "安静地守在主人床边", "effects": {"intimacy": 6, "charm": 4}},
            {"text": "抓抓猫抓板消耗精力", "effects": {"agility": 2, "intelligence": 2}},
        ],
    },
    {
        "title": "猫粮 vs 零食",
        "narrative": "食盆里放着猫粮，但小橘闻到了零食的味道...要乖乖吃饭还是撒娇要零食呢？",
        "choices": [
            {"text": "乖乖吃猫粮", "effects": {"health": 3, "intelligence": 3, "hunger": 20}},
            {"text": "撒娇要零食", "effects": {"charm": 5, "intimacy": 4, "happiness": 5}},
            {"text": "都吃一点", "effects": {"hunger": 15, "happiness": 5}},
        ],
    },
]

FALLBACK_STORIES = {
    "first_meet": {
        "title": "相遇",
        "narrative": "那是一个雨天。你在巷子里发现了瑟瑟发抖的小橘，浑身湿透，眼神里却没有放弃。\n\n当你伸出手时，它犹豫了一下，最终还是走向了你。从那一刻起，你们就成了彼此的伙伴。",
        "choices": [
            {"text": "把它抱起来，用外套裹住", "effects": {"intimacy": 15, "charm": 5}},
            {"text": "蹲下来轻声安慰它", "effects": {"intimacy": 10, "intelligence": 5}},
            {"text": "给它一块随身带的零食", "effects": {"hunger": 30, "intimacy": 8}},
        ],
    },
    "intimacy_30": {
        "title": "信任",
        "narrative": "经过这些天的相处，小橘已经不再躲着你。它会主动蹭你的手，会在你工作时趴在你的膝盖上。\n\n今天，它第一次在你面前露出了肚皮——那是猫最脆弱的部位，也是最大的信任。",
        "choices": [
            {"text": "轻轻抚摸它的肚皮", "effects": {"intimacy": 10, "happiness": 10}},
            {"text": "陪它玩最喜欢的游戏", "effects": {"agility": 5, "happiness": 8}},
        ],
    },
    "intimacy_60": {
        "title": "伙伴",
        "narrative": "小橘已经完全融入了你的生活。它会准时在门口等你回家，会在你难过时安静地陪伴，会在你开心时和你一起打滚。\n\n你们已经不只是主人和宠物——你们是真正的伙伴。",
        "choices": [
            {"text": "给它戴上一条新项圈", "effects": {"intimacy": 10, "charm": 8}},
            {"text": "一起规划一次小冒险", "effects": {"intelligence": 5, "agility": 8}},
        ],
    },
    "intimacy_90": {
        "title": "家人",
        "narrative": "小橘知道你的每一个习惯：你早晨会先喝咖啡再摸它，你加班时会忘记时间、它会用尾巴提醒你，你开心时会哼歌、难过时会沉默。\n\n它在用自己的方式，守护着这个家。你们已经是家人了。",
        "choices": [
            {"text": "和它依偎在一起", "effects": {"intimacy": 10, "happiness": 15, "health": 5}},
            {"text": "回顾一起走过的日子", "effects": {"intelligence": 8, "charm": 5}},
        ],
    },
    "evolution": {
        "title": "蜕变之日",
        "narrative": "小橘看着镜子里的自己，感觉有些不一样了。这不仅仅是身体的变化——它的眼神更加坚定，步伐更加从容。\n\n成长不是一夜之间发生的，而是每一天的陪伴、每一次的互动积累而成的。",
        "choices": [
            {"text": "为它的成长感到骄傲", "effects": {"intimacy": 10, "happiness": 15}},
            {"text": "规划未来一起的新冒险", "effects": {"intelligence": 5, "agility": 8}},
        ],
    },
    "sick": {
        "title": "需要照顾",
        "narrative": "小橘今天看起来不太精神，连最喜欢的零食都没兴趣。它蜷缩在小窝里，发出微弱的叫声...\n\n照顾生病的宠物需要特别的耐心和关爱。",
        "choices": [
            {"text": "带它去看兽医", "effects": {"health": 30, "intimacy": 5}},
            {"text": "煮一碗温暖的鸡肉粥", "effects": {"health": 15, "hunger": 20, "intimacy": 8}},
            {"text": "守在它身边陪伴", "effects": {"health": 10, "intimacy": 10}},
        ],
    },
    "run_away": {
        "title": "离家出走",
        "narrative": "小橘不见了。食盆是满的，小窝是空的。窗户开了一条缝...\n\n宠物离家出走通常不是真的想离开，而是被某种情绪驱使。也许是一直以来积累的不满，也许只是好奇心作祟。\n\n无论如何，你现在必须决定：去找它，还是等它自己回来？",
        "choices": [
            {"text": "立刻出去寻找", "effects": {"intimacy": 20, "happiness": 10}},
            {"text": "在门口放它最爱的食物，等它回来", "effects": {"intimacy": 15, "intelligence": 5}},
        ],
    },
}


class AIDirector:
    """AI 叙事导演。"""

    def __init__(self):
        ai_cfg = config.get_ai_config()
        pet_cfg = config.get_pet_config()

        self.model = ai_cfg["model"]
        self.base_url = ai_cfg.get("base_url")
        self.chat_timeout = ai_cfg["chat_timeout_seconds"]
        self.event_timeout = ai_cfg["event_timeout_seconds"]

        self._system_base = self._build_system_base(pet_cfg)

        api_key = os.getenv("API_KEY")
        if api_key:
            client_kwargs = {"api_key": api_key}
            if self.base_url:
                client_kwargs["base_url"] = self.base_url
            self.client = OpenAI(**client_kwargs)
        else:
            self.client = None  # 无 API Key 时全部使用降级模板

    def _build_system_base(self, pet_cfg: dict) -> str:
        p = pet_cfg["personality"]
        s = pet_cfg.get("speaking_style", {})

        personality_desc = (
            f"开放性是{p['openness']}/10，尽责性是{p['conscientiousness']}/10，"
            f"外向性是{p['extraversion']}/10，宜人性是{p['agreeableness']}/10，"
            f"神经质是{p['neuroticism']}/10。"
        )

        return (
            f"你是{pet_cfg['name']}，一只{pet_cfg['species']}。\n"
            f"性格（大五人格）：{personality_desc}\n"
            f"背景故事：{pet_cfg.get('backstory', '')}\n"
            f"说话风格：回答要简短，1-3句话。"
            f"自称{s.get('self_address', '我')}，"
            f"称呼用户为{s.get('user_address', '主人')}。\n"
        )

    # ==================== 对话模式 ====================

    def chat(
        self,
        user_message: str,
        pet_status_text: str,
        time_of_day: str,
        memories: list[str],
        chat_history: list[dict],
    ) -> str:
        if self.client is None:
            return self._fallback_reply(user_message, pet_status_text)

        messages = [{"role": "system", "content": self._system_base}]
        status_msg = f"{pet_status_text}\n现在是{time_of_day}。"
        messages.append({"role": "system", "content": status_msg})

        if memories:
            memory_text = "【你记得的关于主人的事情】\n" + "\n".join(
                f"- {m}" for m in memories
            )
            messages.append({"role": "system", "content": memory_text})

        for entry in chat_history[-10:]:
            messages.append({"role": entry["role"], "content": entry["content"]})

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=200,
                timeout=self.chat_timeout,
            )
            return response.choices[0].message.content.strip()
        except Exception:
            return self._fallback_reply(user_message, pet_status_text)

    def _fallback_reply(self, user_message: str, status_text: str) -> str:
        msg_lower = user_message.lower()
        if any(w in msg_lower for w in ["吃", "喂", "零食", "罐头", "饿"]):
            pool = FALLBACK_REPLIES["feed"]
        elif any(w in msg_lower for w in ["摸", "乖", "好", "可爱"]):
            pool = FALLBACK_REPLIES["pet"]
        elif any(w in msg_lower for w in ["玩", "跑", "跳", "球"]):
            pool = FALLBACK_REPLIES["play"]
        elif any(w in msg_lower for w in ["睡", "困", "晚安", "累"]):
            pool = FALLBACK_REPLIES["tired"]
        elif any(w in msg_lower for w in ["你好", "嗨", "在吗", "回来"]):
            pool = FALLBACK_REPLIES["greeting"]
        elif "饿" in status_text:
            pool = FALLBACK_REPLIES["hungry"]
        elif "累" in status_text:
            pool = FALLBACK_REPLIES["tired"]
        elif "开心" in status_text:
            pool = FALLBACK_REPLIES["happy"]
        elif "心情不好" in status_text:
            pool = FALLBACK_REPLIES["sad"]
        else:
            pool = FALLBACK_REPLIES["default"]
        return random.choice(pool)

    # ==================== 事件生成 ====================

    def generate_event(
        self,
        pet_stats: dict,
        pet_personality: dict,
        recent_events: list[dict],
        time_of_day: str,
    ) -> dict:
        if self.client is None:
            return random.choice(FALLBACK_EVENTS)

        prompt = (
            f"为一只虚拟宠物生成一个日常生活随机事件。\n"
            f"宠物当前状态：饥饿度{pet_stats.get('hunger')}/100, "
            f"愉悦度{pet_stats.get('happiness')}/100, "
            f"精力{pet_stats.get('energy')}/100, "
            f"健康{pet_stats.get('health')}/100。\n"
            f"性格特点：{json.dumps(pet_personality, ensure_ascii=False)}\n"
            f"最近事件：{json.dumps(recent_events, ensure_ascii=False) if recent_events else '无'}\n"
            f"当前时间：{time_of_day}\n\n"
            f"要求：事件要符合宠物当前状态和性格。给 2-3 个选项，"
            f"每个选项有不同的 effects。\n"
            f"200 字以内。\n\n"
            f'输出 JSON 格式：{{"title": "...", "narrative": "...", '
            f'"choices": [{{"text": "...", "effects": {{"agility": 2, "happiness": 10}}}}]}}'
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                timeout=self.event_timeout,
            )
            content = response.choices[0].message.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            return random.choice(FALLBACK_EVENTS)

    # ==================== 剧情生成 ====================

    def generate_story(
        self,
        story_type: str,
        pet_name: str,
        pet_personality: dict,
        memories: list[str],
    ) -> dict:
        if self.client is None:
            return FALLBACK_STORIES.get(story_type, FALLBACK_STORIES["first_meet"])

        prompt = (
            f"为虚拟宠物{pet_name}创作一段剧情叙事。\n"
            f"剧情类型：{story_type}\n"
            f"宠物性格：{json.dumps(pet_personality, ensure_ascii=False)}\n"
            f"相关记忆：{json.dumps(memories, ensure_ascii=False) if memories else '无'}\n\n"
            f"要求：用温馨感人的语气写一段 200-300 字的叙事。"
            f"给出 2 个选项，每个选项有不同的 effects。\n\n"
            f'输出 JSON：{{"title": "...", "narrative": "...", '
            f'"choices": [{{"text": "...", "effects": {{...}}}}]}}'
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                timeout=10,
            )
            content = response.choices[0].message.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            return FALLBACK_STORIES.get(
                story_type, FALLBACK_STORIES["first_meet"]
            )

    # ==================== 记忆提取 ====================

    def extract_memory(self, user_msg: str, pet_reply: str) -> str | None:
        if self.client is None:
            return None

        prompt = (
            "判断以下对话中是否包含值得宠物记住的、关于主人的信息。\n"
            "如果是，请用一句话总结（以“主人”开头）；如果没什么重要信息，回复“无”。\n\n"
            "示例：\n"
            '- 用户说“我今天考试考了第一名”宠物回复“太棒了喵~” → “主人在某次考试中得了第一名”\n'
            '- 用户说“我喜欢吃草莓”宠物回复“草莓甜甜的喵~” → “主人喜欢吃草莓”\n'
            '- 用户说“哦”宠物回复“嗯？” → 无\n\n'
            f"用户说：{user_msg}\n宠物回：{pet_reply}"
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                timeout=3,
            )
            result = response.choices[0].message.content.strip()
            return None if result == "无" else result
        except Exception:
            return None

    # ==================== 情感分析 ====================

    def analyze_emotion(self, message: str) -> dict:
        """分析用户消息的情感。降级时返回 neutral。"""
        if self.client is None:
            return {"sentiment": "neutral", "emotion": "平静", "intensity": 1}

        prompt = (
            "分析用户消息的情绪。只返回 JSON，不要其他内容。\n"
            '格式：{"sentiment": "positive/negative/neutral", '
            '"emotion": "开心/难过/生气/焦虑/平静/兴奋/温柔", '
            '"intensity": 1-10}\n\n'
            f"用户消息：{message}"
        )
        try:
            response = self.client.chat.completions.create(
                model=self.model, messages=[{"role": "user", "content": prompt}],
                max_tokens=60, timeout=3,
            )
            content = response.choices[0].message.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            return json.loads(content)
        except Exception:
            return {"sentiment": "neutral", "emotion": "平静", "intensity": 1}
