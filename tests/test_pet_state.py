"""PetState 测试。"""
import json
from game.pet_state import PetState, GrowthStage


class TestPetStateCreation:
    """测试创建宠物状态。"""

    def test_create_with_defaults(self):
        pet = PetState(name="小橘", species="橘猫")
        assert pet.name == "小橘"
        assert pet.species == "橘猫"
        assert pet.stage == GrowthStage.BABY
        assert pet.age_days == 0
        assert pet.stats["hunger"] == 80
        assert pet.stats["happiness"] == 60

    def test_create_with_custom_stats(self):
        pet = PetState(
            name="小黑",
            species="狗",
            stats={"hunger": 50, "happiness": 30, "energy": 40, "health": 90},
        )
        assert pet.stats["hunger"] == 50
        assert pet.stats["happiness"] == 30

    def test_create_defaults_fill_missing(self):
        pet = PetState(name="小白", species="兔子", stats={"hunger": 10})
        # happiness 和 energy 应该用默认值填充
        assert pet.stats["happiness"] == 60
        assert pet.stats["energy"] == 90


class TestPetStateUpdate:
    """测试更新状态。"""

    def test_update_single_stat(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": 30})
        assert pet.stats["hunger"] == 100  # 80 + 30 = 110 -> clamp to 100

    def test_update_multiple_stats(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": -50, "happiness": -70})
        assert pet.stats["hunger"] == 30  # 80 - 50
        assert pet.stats["happiness"] == 0  # 60 - 70 -> clamp to 0

    def test_update_growth_stat(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_growth("intimacy", 5)
        assert pet.growth["intimacy"] == 15

    def test_update_does_not_exceed_bounds(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_stats({"hunger": 999})
        assert pet.stats["hunger"] == 100


class TestGrowthStage:
    """测试成长阶段。"""

    def test_baby_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 2
        pet.update_stage()  # 2 < 3 (BABY_DAYS)
        assert pet.stage == GrowthStage.BABY

    def test_teen_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 5
        pet.update_stage()  # 5 >= 3 and < 14
        assert pet.stage == GrowthStage.TEEN

    def test_adult_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 20
        pet.update_stage()  # 20 >= 14
        assert pet.stage == GrowthStage.ADULT

    def test_stage_transition_triggers(self):
        """测试阶段变化事件标记。"""
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 3
        changed = pet.update_stage()
        assert changed is True
        assert pet.stage == GrowthStage.TEEN

    def test_stage_no_change_for_same_stage(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.age_days = 5
        pet.update_stage()  # 变成少年期
        pet.age_days = 6
        changed = pet.update_stage()  # 还在少年期
        assert changed is False


class TestPetStateSerialization:
    """测试序列化/反序列化。"""

    def test_to_dict_contains_all_fields(self):
        pet = PetState(name="小橘", species="橘猫")
        d = pet.to_dict()
        assert d["name"] == "小橘"
        assert "stats" in d
        assert "growth" in d
        assert "personality" in d

    def test_from_dict_restores_state(self):
        original = PetState(name="小橘", species="橘猫")
        original.age_days = 10
        original.update_stats({"hunger": -20})
        d = original.to_dict()
        restored = PetState.from_dict(d)
        assert restored.name == original.name
        assert restored.age_days == original.age_days
        assert restored.stats == original.stats

    def test_json_roundtrip(self):
        pet = PetState(name="小橘", species="橘猫")
        pet.update_growth("intimacy", 10)
        d = pet.to_dict()
        json_str = json.dumps(d)
        restored_d = json.loads(json_str)
        restored = PetState.from_dict(restored_d)
        assert restored.growth["intimacy"] == 20
