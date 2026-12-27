import math

import autopilot

BOUNDS = (38, 76, 442, 644)


def test_always_fires():
    decision = autopilot.decide(240, 590, BOUNDS, [], [], [], None, 0)
    assert decision.fire is True


def test_dodges_bullet_heading_at_player():
    decision = autopilot.decide(240, 590, BOUNDS, [(240, 510, 0.0, 5.0)], [], [], None, 0)
    assert math.hypot(decision.dx, decision.dy) > 0.5
    x, y = 240.0, 590.0
    closest = 1e9
    for k in range(1, 10):
        x = max(38.0, min(442.0, x + decision.dx * 6))
        y = max(76.0, min(644.0, y + decision.dy * 6))
        closest = min(closest, math.hypot(x - 240.0, y - (510.0 + 5.0 * k)))
    assert closest > 45


def test_aligns_under_nearest_enemy():
    decision = autopilot.decide(
        240, 590, BOUNDS, [], [(100, 300, 16, 18, 0.0, 5.0)], [], None, 0)
    assert decision.dx < -0.3


def test_moves_away_from_enemy_body():
    decision = autopilot.decide(
        240, 400, BOUNDS, [], [(240, 365, 28, 28, 0.0, 6.0)], [], None, 0)
    assert math.hypot(decision.dx, decision.dy) > 0.5
    assert decision.dy > 0 or abs(decision.dx) > 0.5


def test_powerup_attracts_player():
    decision = autopilot.decide(
        120, 590, BOUNDS, [], [], [(360, 590, "heal")], None, 0)
    assert decision.dx > 0.3


def test_bomb_decision_rules():
    boss = (240, 175, 66, 73)
    assert autopilot.decide(240, 590, BOUNDS, [], [], [], boss, 100).bomb is True
    assert autopilot.decide(240, 590, BOUNDS, [], [], [], boss, 99).bomb is False
    assert autopilot.decide(240, 590, BOUNDS, [], [], [], None, 100).bomb is False
    bullets = [(240 - 30 + i * 15, 560, 0.0, 4.0) for i in range(4)]
    assert autopilot.decide(240, 590, BOUNDS, bullets, [], [], None, 100).bomb is True
