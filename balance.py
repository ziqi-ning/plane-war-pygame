# -*- coding: utf-8 -*-
"""全局数值表与平衡计算。

这里只放可调参数和纯函数，不依赖 pygame，方便单独做单元测试。
"""

import random

SCREEN_W, SCREEN_H = 480, 700
FPS = 60
SAVE_NAME = "high_score.json"

PALETTE = {
    "black": (8, 10, 24),
    "blue": (50, 120, 255),
    "light_blue": (150, 200, 255),
    "red": (220, 45, 45),
    "yellow": (255, 220, 0),
    "white": (255, 255, 255),
    "green": (60, 220, 130),
    "grey": (110, 120, 145),
    "orange": (255, 150, 40),
    "purple": (200, 80, 220),
    "cyan": (80, 220, 255),
}

PLAYER = {
    "start_lives": 3,
    "max_lives": 5,
    "speed": 6.0,
    "focus_factor": 0.45,
    "invincible_frames": 120,
    "shield_frames": 360,
    "hitbox_shrink": (-26, -9),
    "focus_hitbox_shrink": (-34, -17),
}

FIRE = {
    "cooldown_frames": 11,
    "max_power": 3,
    "patterns": {
        1: [(0.0, -10.0)],
        2: [(-2.0, -10.0), (2.0, -10.0)],
        3: [(-3.2, -9.6), (0.0, -10.4), (3.2, -9.6)],
    },
}

ENERGY = {
    "max": 100,
    "pickup_gain": 25,
    "kill_gain": {
        "small": 3, "mid": 6, "big": 12,
        "darter": 4, "gunner": 9, "splitter": 9,
        "bomber": 8, "orbiter": 9, "carrier": 14, "bouncer": 8, "boss": 0,
    },
    "bomb_boss_damage": 25,
}

DRONE = {
    "life_frames": 1200,
    "fire_interval": 20,
    "max_count": 2,
    "bullet_speed": 9.0,
    "follow_offset_x": 38,
    "follow_offset_y": 24,
}

DROP_PITY_KILLS = 10

ENEMY_SPECS = {
    "small": {
        "size": (33, 36),
        "speed": (5.0, 7.5),
        "hp": 1,
        "score": 30,
        "fire": 0.0,
        "drop": 0.06,
        "pattern": "straight",
        "fire_pattern": None,
        "color": PALETTE["red"],
    },
    "mid": {
        "size": (36, 39),
        "speed": (3.2, 4.6),
        "hp": 3,
        "score": 60,
        "fire": 0.0035,
        "drop": 0.15,
        "pattern": "sine",
        "fire_pattern": "single",
        "color": (235, 90, 60),
    },
    "big": {
        "size": (56, 56),
        "speed": (1.8, 2.6),
        "hp": 8,
        "score": 120,
        "fire": 0.006,
        "drop": 0.35,
        "pattern": "straight",
        "fire_pattern": "spread",
        "color": (190, 30, 60),
    },
    "darter": {
        "size": (39, 31),
        "speed": (4.6, 6.2),
        "hp": 1,
        "score": 40,
        "fire": 0.0,
        "drop": 0.05,
        "pattern": "zigzag",
        "fire_pattern": None,
        "color": (210, 130, 255),
    },
    "gunner": {
        "size": (56, 22),
        "speed": (2.4, 3.0),
        "hp": 4,
        "score": 90,
        "fire": 0.008,
        "drop": 0.20,
        "pattern": "hover",
        "fire_pattern": "aimed",
        "color": (255, 120, 90),
    },
    "splitter": {
        "size": (36, 39),
        "speed": (2.8, 3.6),
        "hp": 5,
        "score": 100,
        "fire": 0.005,
        "drop": 0.22,
        "pattern": "sine",
        "fire_pattern": "split",
        "color": (90, 210, 160),
    },
    "bomber": {
        "size": (42, 39),
        "speed": (2.0, 2.8),
        "hp": 6,
        "score": 110,
        "fire": 0.006,
        "drop": 0.25,
        "pattern": "straight",
        "fire_pattern": "mine",
        "color": (140, 200, 120),
    },
    "orbiter": {
        "size": (38, 40),
        "speed": (2.2, 2.8),
        "hp": 5,
        "score": 110,
        "fire": 0.006,
        "drop": 0.22,
        "pattern": "orbit",
        "fire_pattern": "ring",
        "color": (200, 200, 120),
    },
    "carrier": {
        "size": (56, 77),
        "speed": (1.6, 2.2),
        "hp": 7,
        "score": 140,
        "fire": 0.0,
        "drop": 0.40,
        "pattern": "straight",
        "fire_pattern": None,
        "color": (120, 180, 160),
    },
    "bouncer": {
        "size": (46, 36),
        "speed": (3.0, 3.8),
        "hp": 4,
        "score": 95,
        "fire": 0.007,
        "drop": 0.18,
        "pattern": "sine",
        "fire_pattern": "bounce",
        "color": (210, 170, 120),
    },
}

POWERUPS = {
    "heal": {"color": PALETTE["green"], "weight": 20},
    "power": {"color": PALETTE["orange"], "weight": 26},
    "energy": {"color": PALETTE["yellow"], "weight": 28},
    "shield": {"color": PALETTE["cyan"], "weight": 16},
    "drone": {"color": PALETTE["light_blue"], "weight": 10},
}

BOSS = {
    "enrage_ratio": 0.5,
    "enrage_interval_factor": 0.8,
    "enrage_ring_count": 10,
    "enrage_attack_min": 46,
}

BOSS_PATTERNS = {
    "normal": {
        1: ("fan", "aimed", "wave", "trapezoid"),
        2: ("fan", "aimed", "wave", "rush", "bounce", "trapezoid"),
        3: ("fan", "aimed", "split", "rush", "mine", "bounce", "trapezoid"),
        4: ("fan", "aimed", "spiral", "wave", "rush", "curve", "mine", "laser", "trapezoid"),
        5: (
            "fan", "aimed", "spiral", "split", "homing", "rush",
            "bounce", "mine", "curve", "laser", "trapezoid",
        ),
    },
    "enraged": {
        1: ("fan", "aimed", "ring", "wave", "bounce"),
        2: ("fan", "aimed", "ring", "homing", "rush", "mine", "trapezoid"),
        3: ("fan", "aimed", "ring", "split", "rush", "bounce", "mine", "trapezoid", "laser"),
        4: (
            "fan", "aimed", "spiral", "ring", "homing", "rush",
            "bounce", "curve", "mine", "laser", "trapezoid",
        ),
        5: (
            "fan", "aimed", "spiral", "ring", "homing", "summon", "rush",
            "bounce", "mine", "curve", "laser", "trapezoid",
        ),
    },
}

BOSS_PROFILES = {
    "battlecruiser": {
        "asset": "boss_battlecruiser.png",
        "size": (108, 132),
        "target_y": 170.0,
        "sway_amp": 120.0,
        "sway_speed": 0.022,
        "bob": 10.0,
    },
    "dreadnought": {
        "asset": "boss_dreadnought.png",
        "size": (102, 147),
        "target_y": 180.0,
        "sway_amp": 135.0,
        "sway_speed": 0.018,
        "bob": 14.0,
    },
    "overlord": {
        "asset": "boss_overlord.png",
        "size": (144, 194),
        "target_y": 240.0,
        "sway_amp": 140.0,
        "sway_speed": 0.016,
        "bob": 10.0,
    },
}

BOSS_STAGES = {
    1: "battlecruiser",
    2: "battlecruiser",
    3: "dreadnought",
    4: "dreadnought",
    5: "overlord",
}

TOTAL_STAGES = 5

STAGE_SCALING = {
    "hp_per_stage": 0.30,
    "speed_per_stage": 0.08,
    "fire_per_stage": 0.12,
    "score_per_stage": 0.15,
    "wave_count_base": 4,
    "waves_per_stage": 1,
    "wave_interval_base": 290,
    "wave_interval_min": 170,
    "wave_interval_per_stage": -22,
    "boss_hp_base": 70,
    "boss_hp_per_stage": 45,
    "boss_score_base": 500,
    "boss_score_per_stage": 250,
    "boss_attack_base": 96,
    "boss_attack_per_stage": -7,
    "boss_attack_min": 56,
    "stage_clear_bonus_base": 200,
}

FORMATION_TABLE = {
    1: {"line": 2, "diagonal": 2, "v": 2, "darters": 2, "bombers": 1},
    2: {
        "line": 1, "diagonal": 1, "v": 1, "cluster": 1, "sweep": 1,
        "darters": 2, "gunners": 2, "bombers": 1, "bouncers": 1,
    },
    3: {
        "line": 1, "cluster": 1, "sweep": 1, "pincer": 1,
        "darters": 2, "gunners": 2, "splitters": 2, "bombers": 1,
        "orbiters": 1, "bouncers": 2,
    },
    4: {
        "v": 1, "cluster": 2, "sweep": 1, "pincer": 1,
        "darters": 2, "gunners": 2, "splitters": 2, "bombers": 2,
        "orbiters": 2, "bouncers": 2, "carriers": 1,
    },
    5: {
        "v": 1, "cluster": 2, "sweep": 1, "pincer": 1,
        "darters": 2, "gunners": 2, "splitters": 2, "bombers": 2,
        "orbiters": 2, "bouncers": 2, "carriers": 2,
    },
}

ALL_FORMATIONS = (
    "line", "diagonal", "v", "cluster", "sweep", "pincer",
    "darters", "gunners", "splitters", "bombers", "orbiters", "carriers", "bouncers",
)


def clamp_stage(stage):
    return max(1, min(TOTAL_STAGES, int(stage)))


def boss_profile(stage):
    return BOSS_PROFILES[BOSS_STAGES[clamp_stage(stage)]]


def stage_speed_multiplier(stage):
    return 1.0 + STAGE_SCALING["speed_per_stage"] * (clamp_stage(stage) - 1)


def enemy_hp(kind, stage):
    base = ENEMY_SPECS[kind]["hp"]
    return max(1, round(base * (1.0 + STAGE_SCALING["hp_per_stage"] * (clamp_stage(stage) - 1))))


def enemy_speed(kind, stage, rng=random):
    low, high = ENEMY_SPECS[kind]["speed"]
    return rng.uniform(low, high) * stage_speed_multiplier(stage)


def enemy_fire_chance(kind, stage):
    base = ENEMY_SPECS[kind]["fire"]
    scale = 1.0 + STAGE_SCALING["fire_per_stage"] * (clamp_stage(stage) - 1)
    return min(0.02, base * scale)


def enemy_score(kind, stage):
    base = ENEMY_SPECS[kind]["score"]
    return round(base * (1.0 + STAGE_SCALING["score_per_stage"] * (clamp_stage(stage) - 1)))


def power_drop_chance(kind, stage):
    base = ENEMY_SPECS[kind]["drop"]
    return min(0.6, base * (1.0 + 0.1 * (clamp_stage(stage) - 1)))


def boss_hp(stage):
    return STAGE_SCALING["boss_hp_base"] + STAGE_SCALING["boss_hp_per_stage"] * (clamp_stage(stage) - 1)


def boss_score(stage):
    return STAGE_SCALING["boss_score_base"] + STAGE_SCALING["boss_score_per_stage"] * (clamp_stage(stage) - 1)


def boss_enraged(hp, max_hp):
    return max_hp > 0 and hp / max_hp <= BOSS["enrage_ratio"]


def boss_attack_interval(stage, enraged=False):
    interval = max(
        STAGE_SCALING["boss_attack_min"],
        STAGE_SCALING["boss_attack_base"] + STAGE_SCALING["boss_attack_per_stage"] * (clamp_stage(stage) - 1),
    )
    if enraged:
        interval = max(BOSS["enrage_attack_min"], round(interval * BOSS["enrage_interval_factor"]))
    return interval


def boss_pattern_sequence(stage, enraged=False):
    table = BOSS_PATTERNS["enraged" if enraged else "normal"]
    return table[clamp_stage(stage)]


def wave_count(stage):
    return STAGE_SCALING["wave_count_base"] + STAGE_SCALING["waves_per_stage"] * (clamp_stage(stage) - 1)


def wave_interval(stage):
    return max(
        STAGE_SCALING["wave_interval_min"],
        STAGE_SCALING["wave_interval_base"] + STAGE_SCALING["wave_interval_per_stage"] * (clamp_stage(stage) - 1),
    )


def stage_clear_bonus(stage):
    return STAGE_SCALING["stage_clear_bonus_base"] * clamp_stage(stage)


def unlocked_after_clear(highest_unlocked, cleared_stage, total=TOTAL_STAGES):
    return min(total, max(int(highest_unlocked), int(cleared_stage) + 1))


def choose_formation(stage, rng=random):
    table = FORMATION_TABLE[clamp_stage(stage)]
    names = list(table)
    weights = [table[name] for name in names]
    return rng.choices(names, weights=weights)[0]


def roll_powerup(rng=random):
    kinds = list(POWERUPS)
    weights = [POWERUPS[kind]["weight"] for kind in kinds]
    return rng.choices(kinds, weights=weights)[0]


def _clamp_x(x, margin=24):
    return max(margin, min(SCREEN_W - margin, x))


def formation_layout(name, stage, rng=random):
    """返回编队里每个小怪的出生点与移动路径。"""
    stage = clamp_stage(stage)
    layout = []

    if name == "line":
        count = 5
        gap = SCREEN_W // (count + 1)
        for i in range(count):
            layout.append({"kind": "small", "x": gap * (i + 1), "y": -36, "path": "straight"})

    elif name == "v":
        center = rng.randint(150, SCREEN_W - 150)
        for i in range(5):
            offset = i - 2
            layout.append({
                "kind": "small",
                "x": _clamp_x(center + offset * 52),
                "y": -36 - abs(offset) * 42,
                "path": "straight",
            })

    elif name == "diagonal":
        direction = rng.choice([-1, 1])
        start_x = 56 if direction == 1 else SCREEN_W - 56
        for i in range(5):
            layout.append({
                "kind": "small",
                "x": _clamp_x(start_x + direction * i * 68),
                "y": -36 - i * 44,
                "path": "straight",
            })

    elif name == "cluster":
        center = rng.randint(110, SCREEN_W - 110)
        layout.append({"kind": "big", "x": center, "y": -52, "path": "straight"})
        escort_path = "sine" if stage >= 3 else "straight"
        for dx, dy in ((-72, -40), (72, -40), (-40, -100), (40, -100)):
            layout.append({
                "kind": "small",
                "x": _clamp_x(center + dx),
                "y": dy,
                "path": escort_path,
            })

    elif name in ("sweep", "pincer"):
        directions = [1, -1] if name == "pincer" else [rng.choice([1, -1])]
        for direction in directions:
            count = 3 if name == "pincer" else 4
            for i in range(count):
                y = 90 + i * 54 + rng.randint(-10, 10)
                x = -40 if direction == 1 else SCREEN_W + 40
                layout.append({
                    "kind": "small",
                    "x": x,
                    "y": y,
                    "path": "sweep_right" if direction == 1 else "sweep_left",
                })

    elif name == "darters":
        for i in range(6):
            layout.append({
                "kind": "darter",
                "x": _clamp_x(64 + i * 70),
                "y": -36 - (i % 2) * 44,
                "path": "zigzag" if i % 2 == 0 else "dive",
            })

    elif name == "gunners":
        center = rng.randint(170, SCREEN_W - 170)
        for i, dx in enumerate((-90, 90)):
            layout.append({
                "kind": "gunner",
                "x": _clamp_x(center + dx),
                "y": -40 - i * 40,
                "path": "hover",
            })
        layout.append({"kind": "small", "x": center, "y": -90, "path": "straight"})

    elif name == "splitters":
        center = rng.randint(120, SCREEN_W - 120)
        layout.append({"kind": "splitter", "x": _clamp_x(center - 48), "y": -40, "path": "sine"})
        layout.append({"kind": "splitter", "x": _clamp_x(center + 48), "y": -80, "path": "sine"})
        layout.append({"kind": "small", "x": _clamp_x(center), "y": -110, "path": "straight"})

    elif name == "bombers":
        center = rng.randint(130, SCREEN_W - 130)
        layout.append({"kind": "bomber", "x": _clamp_x(center - 60), "y": -44, "path": "straight"})
        layout.append({"kind": "bomber", "x": _clamp_x(center + 60), "y": -88, "path": "straight"})
        layout.append({"kind": "small", "x": center, "y": -120, "path": "straight"})

    elif name == "orbiters":
        center = rng.randint(150, SCREEN_W - 150)
        layout.append({"kind": "orbiter", "x": _clamp_x(center - 70), "y": -44, "path": "orbit"})
        layout.append({"kind": "orbiter", "x": _clamp_x(center + 70), "y": -44, "path": "orbit"})
        layout.append({"kind": "small", "x": center, "y": -100, "path": "straight"})

    elif name == "carriers":
        center = rng.randint(120, SCREEN_W - 120)
        layout.append({"kind": "carrier", "x": center, "y": -64, "path": "straight"})
        layout.append({"kind": "small", "x": _clamp_x(center - 70), "y": -50, "path": "straight"})
        layout.append({"kind": "small", "x": _clamp_x(center + 70), "y": -50, "path": "straight"})

    elif name == "bouncers":
        center = rng.randint(130, SCREEN_W - 130)
        layout.append({"kind": "bouncer", "x": _clamp_x(center - 56), "y": -44, "path": "sine"})
        layout.append({"kind": "bouncer", "x": _clamp_x(center + 56), "y": -84, "path": "sine"})
        layout.append({"kind": "small", "x": center, "y": -112, "path": "straight"})

    else:
        return formation_layout("line", stage, rng)

    return layout
