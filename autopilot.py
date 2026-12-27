# -*- coding: utf-8 -*-
"""自动游玩 AI：评估未来数帧的移动轨迹，选择安全的走位并决定开火与放大招。

纯 Python 实现，不依赖 Pygame，方便单元测试和模拟运行。
"""

import math
from dataclasses import dataclass

from balance import PLAYER

SPEED = PLAYER["speed"]
DIRECTIONS = 24
HORIZON = 11
BULLET_DANGER = 58.0
BULLET_WEIGHT = 1800.0
ENEMY_WEIGHT = 6000.0
BOSS_WEIGHT = 8000.0
POWERUP_PULL = 0.35
ALIGN_BONUS = 0.22


@dataclass
class Decision:
    dx: float
    dy: float
    fire: bool
    bomb: bool


def decide(px, py, bounds, bullets, enemies, powerups, boss, energy):
    """根据当前局面给出移动方向与操作。

    bullets: (x, y, vx, vy)
    enemies: (x, y, half_w, half_h, vx, vy)
    powerups: (x, y, kind)
    boss: None 或 (x, y, half_w, half_h)
    """
    left, top, right, bottom = bounds

    nearby_bullets = [
        (bx, by, vx, vy)
        for bx, by, vx, vy in bullets
        if abs(bx - px) < 320 and abs(by - py) < 360
    ]

    target = None
    if boss is not None:
        target = (boss[0], boss[1])
    else:
        best_d = 1e18
        for ex, ey, _hw, _hh, _vx, _vy in enemies:
            d = (ex - px) ** 2 + (ey - py) ** 2
            if d < best_d:
                best_d = d
                target = (ex, ey)

    pref_y = bottom - 40.0
    directions = [(0.0, 0.0)]
    for i in range(DIRECTIONS):
        angle = math.tau * i / DIRECTIONS
        directions.append((math.cos(angle), math.sin(angle)))

    danger2 = BULLET_DANGER * BULLET_DANGER
    best_cost = 1e30
    best_dir = (0.0, 0.0)

    for dx, dy in directions:
        x, y = px, py
        cost = 0.0
        for k in range(1, HORIZON + 1):
            nx = x + dx * SPEED
            ny = y + dy * SPEED
            cx = min(max(nx, left), right)
            cy = min(max(ny, top), bottom)
            if cx != nx or cy != ny:
                cost += 8.0
            x, y = cx, cy

            urgency = 1.0 + (HORIZON - k) * 0.12
            for bx, by, bvx, bvy in nearby_bullets:
                fx = bx + bvx * k
                fy = by + bvy * k
                d2 = (x - fx) ** 2 + (y - fy) ** 2
                if d2 < danger2:
                    d = math.sqrt(d2)
                    cost += ((BULLET_DANGER - d) / BULLET_DANGER) ** 2 * BULLET_WEIGHT * urgency

            for ex, ey, hw, hh, evx, evy in enemies:
                fx = ex + evx * k
                fy = ey + evy * k
                if abs(x - fx) < hw + 20 and abs(y - fy) < hh + 24:
                    cost += ENEMY_WEIGHT

            if boss is not None:
                bx, by, hw, hh = boss
                if abs(x - bx) < hw + 20 and abs(y - by) < hh + 24:
                    cost += BOSS_WEIGHT

        cost += abs(y - pref_y) * 0.45
        if target is not None:
            cost -= max(0.0, 180.0 - abs(x - target[0])) * ALIGN_BONUS
        for ux, uy, _kind in powerups:
            d = math.hypot(x - ux, y - uy)
            if d < 200:
                cost -= (200.0 - d) * POWERUP_PULL
        wall = 26.0
        if x - left < wall:
            cost += (wall - (x - left)) * 3.0
        if right - x < wall:
            cost += (wall - (right - x)) * 3.0
        if y - top < wall:
            cost += (wall - (y - top)) * 3.0
        if bottom - y < wall:
            cost += (wall - (bottom - y)) * 3.0

        if cost < best_cost:
            best_cost = cost
            best_dir = (dx, dy)

    close_bullets = 0
    for bx, by, _vx, _vy in bullets:
        if (bx - px) ** 2 + (by - py) ** 2 < 90 * 90:
            close_bullets += 1
    threat_enemies = 0
    for ex, ey, _hw, _hh, _vx, _vy in enemies:
        if abs(ex - px) < 130 and py - 160 < ey < py + 80:
            threat_enemies += 1
    bomb = energy >= 100 and (
        boss is not None
        or close_bullets >= 4
        or (threat_enemies >= 3 and close_bullets >= 2)
    )
    return Decision(best_dir[0], best_dir[1], True, bomb)
