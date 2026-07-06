"""配置加载器。

从 config.yaml 读取所有游戏配置，提供类型安全的访问。
"""

import yaml
from pathlib import Path


def _load_config() -> dict:
    config_path = Path(__file__).parent / "config.yaml"
    if not config_path.exists():
        raise FileNotFoundError(f"配置文件不存在: {config_path}")
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


_config = _load_config()

REQUIRED_SECTIONS = ["pet", "growth", "stats", "interactions", "events", "ai", "storage"]


def _validate_config(cfg: dict) -> None:
    """验证配置文件包含所有必需的节。"""
    for section in REQUIRED_SECTIONS:
        if section not in cfg:
            raise ValueError(
                f"config.yaml 缺少必需的配置节: '{section}'。"
                f"请检查配置文件是否完整。"
            )


_validate_config(_config)


def get_pet_config() -> dict:
    """获取宠物基础设定。"""
    return _config["pet"]


def get_growth_config() -> dict:
    """获取成长阶段配置。"""
    return _config["growth"]


def get_stats_config() -> dict:
    """获取数值系统配置。"""
    return _config["stats"]


def get_interactions_config() -> dict:
    """获取互动效果配置。"""
    return _config["interactions"]


def get_events_config() -> dict:
    """获取事件系统配置。"""
    return _config["events"]


def get_ai_config() -> dict:
    """获取 AI 配置。"""
    return _config["ai"]


def get_storage_config() -> dict:
    """获取存储配置。"""
    return _config["storage"]
