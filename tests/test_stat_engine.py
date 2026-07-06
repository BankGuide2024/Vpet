"""StatEngine 测试。"""
import pytest
from game.pet_state import PetState, GrowthStage
from game.stat_engine import StatEngine


@pytest.fixture
def pet():
    return PetState(name="小橘", species="橘猫")


@pytest.fixture
def engine():
    return StatEngine()


class TestInteractionCalculations:
    """测试互动效果计算。"""

    def test_feed_kibble_effects(self, engine):
        effects = engine.get_interaction_effects("feed_kibble")
        assert effects["hunger"] == 30
        assert effects["happiness"] == 5
        assert effects["intimacy"] == 3

    def test_feed_snack_effects(self, engine):
        effects = engine.get_interaction_effects("feed_snack")
        assert effects["hunger"] == 10
        assert effects["happiness"] == 15

    def test_pet_effects(self, engine):
        effects = engine.get_interaction_effects("pet")
        assert effects["happiness"] == 10
        assert effects["intimacy"] == 5

    def test_play_effects(self, engine):
        effects = engine.get_interaction_effects("play")
        assert effects["happiness"] == 15
        assert effects["energy"] == -15
        assert effects["intimacy"] == 8

    def test_chat_effects(self, engine):
        effects = engine.get_interaction_effects("chat")
        assert effects["happiness"] == 5
        assert effects["intimacy"] == 5

    def test_apply_interaction_updates_pet(self, engine, pet):
        result = engine.apply_interaction(pet, "feed_kibble")
        assert result.stat_changes["hunger"] == 30
        assert pet.stats["hunger"] == 100  # 80 + 30 = 110 -> 100 (clamped)

    def test_apply_interaction_with_insufficient_energy(self, engine, pet):
        pet.stats["energy"] = 5  # 很低，不够玩
        result = engine.apply_interaction(pet, "play")
        assert result.blocked is True
        assert "精力不足" in result.message


class TestThresholdChecks:
    """测试阈值检查。"""

    def test_hunger_critical(self, engine, pet):
        pet.stats["hunger"] = 15
        alerts = engine.check_thresholds(pet)
        assert any("饿" in a for a in alerts)

    def test_health_critical(self, engine, pet):
        pet.stats["health"] = 10
        alerts = engine.check_thresholds(pet)
        assert any("病" in a for a in alerts)

    def test_no_alerts_when_fine(self, engine, pet):
        alerts = engine.check_thresholds(pet)
        assert len(alerts) == 0

    def test_energy_low(self, engine, pet):
        pet.stats["energy"] = 10
        alerts = engine.check_thresholds(pet)
        assert any("累" in a for a in alerts)


class TestIntimacyMilestones:
    """测试亲密度的里程碑检查。"""

    def test_no_milestone_at_start(self, engine, pet):
        milestone = engine.check_intimacy_milestone(10, 15)
        assert milestone == 0  # 没有跨过任何阈值

    def test_milestone_30_crossed(self, engine, pet):
        milestone = engine.check_intimacy_milestone(25, 35)
        assert milestone == 30

    def test_milestone_60_crossed(self, engine, pet):
        milestone = engine.check_intimacy_milestone(55, 65)
        assert milestone == 60

    def test_milestone_90_crossed(self, engine, pet):
        milestone = engine.check_intimacy_milestone(85, 95)
        assert milestone == 90

    def test_multiple_milestones_returns_first(self, engine, pet):
        milestone = engine.check_intimacy_milestone(20, 70)
        assert milestone == 30


class TestEvolution:
    """测试进化判定。"""

    def test_no_evolution_before_adult(self, engine, pet):
        pet.age_days = 5
        pet.stage = GrowthStage.TEEN
        branch = engine.determine_evolution(pet, {"feed": 2, "pet": 1})
        assert branch is None

    def test_social_evolution_high_intimacy(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 80
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 10})
        assert branch == "社交型"

    def test_adventure_evolution_high_intelligence(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intelligence"] = 80
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 5})
        assert branch == "冒险型"

    def test_foodie_evolution(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 15
        pet.growth["intelligence"] = 15
        pet.growth["agility"] = 15
        pet.growth["charm"] = 15
        branch = engine.determine_evolution(
            pet, {"feed": 50, "pet": 10, "play": 10, "chat": 20}
        )
        assert branch == "吃货型"

    def test_balanced_evolution(self, engine, pet):
        pet.stage = GrowthStage.ADULT
        pet.growth["intimacy"] = 25
        pet.growth["intelligence"] = 20
        pet.growth["agility"] = 20
        pet.growth["charm"] = 18
        branch = engine.determine_evolution(pet, {"feed": 5, "pet": 5})
        assert branch == "均衡型"
