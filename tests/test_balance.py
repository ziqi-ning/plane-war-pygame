import random

import pytest

import balance as B


def test_stage_numbers_scale_monotonically():
    for kind in ("small", "mid", "big"):
        hps = [B.enemy_hp(kind, stage) for stage in range(1, B.TOTAL_STAGES + 1)]
        scores = [B.enemy_score(kind, stage) for stage in range(1, B.TOTAL_STAGES + 1)]
        assert hps == sorted(hps)
        assert scores == sorted(scores)
        assert hps[-1] > hps[0]
        assert scores[-1] > scores[0]

    assert [B.boss_hp(stage) for stage in range(1, 6)] == [70, 115, 160, 205, 250]
    assert [B.boss_score(stage) for stage in range(1, 6)] == [500, 750, 1000, 1250, 1500]
    assert [B.wave_count(stage) for stage in range(1, 6)] == [4, 5, 6, 7, 8]

    intervals = [B.wave_interval(stage) for stage in range(1, 6)]
    assert intervals == sorted(intervals, reverse=True)
    assert intervals[-1] >= B.STAGE_SCALING["wave_interval_min"]


def test_stage_values_match_tables():
    assert B.enemy_hp("small", 1) == 1
    assert B.enemy_hp("mid", 1) == 3
    assert B.enemy_hp("big", 1) == 8
    assert B.enemy_hp("big", 5) == 18
    assert B.enemy_score("small", 1) == 30
    assert B.enemy_score("small", 5) == 48
    assert B.enemy_score("mid", 1) == 60
    assert B.enemy_score("big", 1) == 120
    assert B.stage_clear_bonus(1) == 200
    assert B.stage_clear_bonus(5) == 1000
    assert B.enemy_fire_chance("small", 3) == 0
    assert B.enemy_fire_chance("big", 5) > B.enemy_fire_chance("big", 1)
    assert B.power_drop_chance("big", 5) > B.power_drop_chance("small", 1)
    assert B.boss_attack_interval(5) < B.boss_attack_interval(1)


def test_clamp_stage_bounds():
    assert B.clamp_stage(0) == 1
    assert B.clamp_stage(99) == B.TOTAL_STAGES
    assert B.enemy_hp("big", 99) == B.enemy_hp("big", B.TOTAL_STAGES)


def test_boss_enrage_threshold_and_interval():
    assert B.boss_enraged(100, 100) is False
    assert B.boss_enraged(51, 100) is False
    assert B.boss_enraged(50, 100) is True
    assert B.boss_enraged(0, 100) is True
    assert B.boss_enraged(0, 0) is False

    assert B.boss_attack_interval(1, enraged=True) < B.boss_attack_interval(1)
    assert B.boss_attack_interval(5, enraged=True) < B.boss_attack_interval(5)
    assert B.boss_attack_interval(5, enraged=True) >= B.BOSS["enrage_attack_min"]
    assert all(k in B.POWERUPS for k in ("heal", "power", "energy", "shield", "drone"))


def test_fire_patterns_match_power_levels():
    for level in range(1, B.FIRE["max_power"] + 1):
        shots = B.FIRE["patterns"][level]
        assert len(shots) == level
        assert all(vy < 0 for _, vy in shots)
    assert B.FIRE["patterns"][1] == [(0.0, -10.0)]


def test_unlocked_after_clear_never_regresses():
    assert B.unlocked_after_clear(1, 1) == 2
    assert B.unlocked_after_clear(4, 1) == 4
    assert B.unlocked_after_clear(5, 5) == 5
    assert B.unlocked_after_clear(1, 9) == B.TOTAL_STAGES


@pytest.mark.parametrize("name", B.ALL_FORMATIONS)
@pytest.mark.parametrize("stage", [1, 3, 5])
def test_every_formation_layout_is_spawnable(name, stage):
    layout = B.formation_layout(name, stage, rng=random.Random(stage))
    assert len(layout) >= 3
    for spot in layout:
        assert spot["kind"] in B.ENEMY_SPECS
        assert spot["path"] in (
            "straight", "sine", "sweep_left", "sweep_right", "zigzag", "hover", "dive", "orbit")
        assert isinstance(spot["x"], (int, float))
        assert isinstance(spot["y"], (int, float))


def test_cluster_formation_contains_one_big_enemy():
    layout = B.formation_layout("cluster", 1, rng=random.Random(1))
    kinds = [spot["kind"] for spot in layout]
    assert kinds.count("big") == 1
    assert len(kinds) == 5


def test_choose_formation_and_powerup_use_valid_weights():
    rng = random.Random(7)
    for stage in range(1, B.TOTAL_STAGES + 1):
        for _ in range(30):
            assert B.choose_formation(stage, rng) in B.FORMATION_TABLE[stage]
    kinds = {B.roll_powerup(rng) for _ in range(200)}
    assert kinds == set(B.POWERUPS)


def test_new_enemy_kinds_and_boss_patterns_defined():
    for kind in ("darter", "gunner", "splitter", "bomber", "orbiter", "carrier", "bouncer"):
        assert kind in B.ENEMY_SPECS
        assert kind in B.ENERGY["kill_gain"]
        spec = B.ENEMY_SPECS[kind]
        for key in ("size", "speed", "hp", "score", "fire", "drop", "pattern", "fire_pattern"):
            assert key in spec
    assert B.enemy_hp("gunner", 5) > B.enemy_hp("gunner", 1)
    assert B.enemy_score("splitter", 5) == 160

    assert "trapezoid" in B.boss_pattern_sequence(1, False)
    assert "summon" in B.boss_pattern_sequence(5, True)
    assert "rush" in B.boss_pattern_sequence(5, False)
    for skill in ("wave", "homing", "split", "spiral", "bounce", "mine", "curve", "laser", "trapezoid"):
        assert any(skill in B.boss_pattern_sequence(stage, enraged)
                   for stage in range(1, B.TOTAL_STAGES + 1)
                   for enraged in (False, True))
    for stage in range(1, B.TOTAL_STAGES + 1):
        assert B.boss_pattern_sequence(stage)
        assert B.boss_pattern_sequence(stage, True)
        for name in B.FORMATION_TABLE[stage]:
            assert name in B.ALL_FORMATIONS


def test_boss_profiles_and_stage_assets():
    assert B.boss_profile(1)["asset"] == "boss_battlecruiser.png"
    assert B.boss_profile(2)["asset"] == "boss_battlecruiser.png"
    assert B.boss_profile(3)["asset"] == "boss_dreadnought.png"
    assert B.boss_profile(4)["asset"] == "boss_dreadnought.png"
    assert B.boss_profile(5)["asset"] == "boss_overlord.png"
    assert len({B.boss_profile(s)["size"] for s in range(1, 6)}) == 3
    assert B.boss_profile(5)["target_y"] > B.boss_profile(1)["target_y"]


def test_new_formations_use_expected_kinds():
    darters = B.formation_layout("darters", 1, rng=random.Random(1))
    assert {spot["kind"] for spot in darters} == {"darter"}
    gunners = B.formation_layout("gunners", 1, rng=random.Random(1))
    assert {spot["kind"] for spot in gunners} == {"gunner", "small"}
    assert all(spot["path"] == "hover" for spot in gunners if spot["kind"] == "gunner")
    splitters = B.formation_layout("splitters", 1, rng=random.Random(1))
    assert sum(1 for spot in splitters if spot["kind"] == "splitter") == 2
    bombers = B.formation_layout("bombers", 1, rng=random.Random(1))
    assert sum(1 for spot in bombers if spot["kind"] == "bomber") == 2
    orbiters = B.formation_layout("orbiters", 1, rng=random.Random(1))
    assert sum(1 for spot in orbiters if spot["kind"] == "orbiter") == 2
    assert all(spot["path"] == "orbit" for spot in orbiters if spot["kind"] == "orbiter")
    carriers = B.formation_layout("carriers", 1, rng=random.Random(1))
    assert sum(1 for spot in carriers if spot["kind"] == "carrier") == 1
    bouncers = B.formation_layout("bouncers", 1, rng=random.Random(1))
    assert sum(1 for spot in bouncers if spot["kind"] == "bouncer") == 2


def test_sweep_formations_start_off_screen_and_cover_center():
    layout = B.formation_layout("pincer", 5, rng=random.Random(4))
    paths = {spot["path"] for spot in layout}
    assert paths == {"sweep_left", "sweep_right"}
    for spot in layout:
        if spot["path"] == "sweep_right":
            assert spot["x"] < 0
        else:
            assert spot["x"] > B.SCREEN_W
        assert 0 < spot["y"] < B.SCREEN_H
