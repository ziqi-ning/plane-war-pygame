import json
import random

import pygame

import balance as B
from entities import Boss, Bullet, Drone, Enemy, EnemyBullet, Player, PowerBall
from plane_war import PlaneWar


def make_game(tmp_path, unlocked=1, high=0):
    path = tmp_path / "save.json"
    path.write_text(json.dumps({
        "high_score": high,
        "highest_unlocked_stage": unlocked,
    }), encoding="utf-8")
    return PlaneWar(save_path=str(path))


class FakeKeys:
    def __init__(self, *pressed):
        self.pressed = set(pressed)

    def __getitem__(self, key):
        return key in self.pressed


def post_key(key):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))


def bring_boss_on_screen(game):
    boss = game.boss
    boss.entered = True
    boss.x = B.SCREEN_W / 2
    boss.y = boss.target_y
    boss.rect.center = (int(boss.x), int(boss.y))


def test_player_damage_grants_invincibility_and_drops_firepower():
    player = Player()
    player.firepower = 3
    assert player.apply_damage() is True
    assert player.lives == B.PLAYER["start_lives"] - 1
    assert player.firepower == 2
    assert player.invincible == B.PLAYER["invincible_frames"]
    assert player.apply_damage() is False
    assert player.lives == B.PLAYER["start_lives"] - 1

    player.invincible = 0
    player.shield = 10
    assert player.apply_damage() is False
    assert player.lives == B.PLAYER["start_lives"] - 1


def test_player_upgrade_caps_and_hitbox():
    player = Player()
    assert player.heal() is True
    assert player.lives == B.PLAYER["start_lives"] + 1
    for _ in range(10):
        player.heal()
    assert player.lives == B.PLAYER["max_lives"]
    assert player.heal() is False

    assert player.add_power() is True
    assert player.firepower == 2
    assert player.add_power() is True
    assert player.add_power() is False
    assert player.firepower == B.FIRE["max_power"]
    assert player.hitbox.width < player.rect.width


def test_enemy_takes_hp_damage_and_flashes():
    enemy = Enemy("mid", 100, -40, stage=1)
    assert enemy.hp == 3
    assert enemy.hit(1) is False
    assert enemy.hp == 2
    assert enemy.flash > 0
    assert enemy.hit(2) is True
    assert enemy.hp <= 0


def test_enemy_paths_move_as_expected():
    straight = Enemy("small", 100, -40, stage=1, path="straight")
    y0 = straight.y
    straight.update()
    assert straight.y > y0

    sine = Enemy("mid", 100, -40, stage=1, path="sine")
    x0 = sine.x
    for _ in range(10):
        sine.update()
    assert sine.x != x0

    sweep = Enemy("small", -40, 100, stage=1, path="sweep_right")
    sweep.update()
    assert sweep.x > -40
    assert sweep.rect.centerx == int(sweep.x)


def test_enemy_fires_into_group():
    random.seed(0)
    enemy = Enemy("big", 200, 200, stage=1, path="straight")
    enemy.fire_chance = 1.0
    bullets = pygame.sprite.Group()
    enemy.update(bullets)
    assert len(bullets) == 3


def test_new_enemy_paths_behave_differently():
    zigzag = Enemy("darter", 200, -40, stage=1, path="zigzag")
    base_x = zigzag.x
    for _ in range(20):
        zigzag.update()
    assert zigzag.y > -40
    assert zigzag.x != base_x

    hover = Enemy("gunner", 200, -40, stage=1, path="hover")
    hover.hover_y = 100
    for _ in range(120):
        hover.update()
    assert abs(hover.y - hover.hover_y) < 30
    assert hover.x != hover.base_x

    dive = Enemy("darter", 200, -40, stage=1, path="dive")
    speed_before = dive.speed
    for _ in range(20):
        dive.update()
    assert dive.speed > speed_before

    orbiter = Enemy("orbiter", 200, -40, stage=1, path="orbit")
    orbiter.orbit_cy = 200
    orbiter.orbit_radius = 60
    start_x = orbiter.x
    for _ in range(150):
        orbiter.update()
    assert orbiter.orbit_active is True
    assert abs(orbiter.x - start_x) > 10
    assert abs(orbiter.y - 200) <= 65


def test_enemy_fire_patterns_aimed_and_split():
    gunner = Enemy("gunner", 200, 200, stage=1, path="hover")
    gunner.fire_chance = 1.0
    gunner.y = 100
    gunner.hover_y = 100
    bullets = pygame.sprite.Group()
    gunner.update(bullets, target_pos=(100, 400))
    assert len(bullets) == 1
    shot = next(iter(bullets))
    assert shot.vx < 0 and shot.vy > 0

    splitter = Enemy("splitter", 200, 200, stage=1, path="sine")
    splitter.fire_chance = 1.0
    split_bullets = pygame.sprite.Group()
    splitter.update(split_bullets, target_pos=(240, 600))
    assert len(split_bullets) == 1
    assert next(iter(split_bullets)).effect == "split"


def test_enemy_bullet_effects():
    wave = EnemyBullet((100, 100), vx=0.0, vy=4.0, effect="wave")
    for _ in range(4):
        wave.update()
    assert wave.y > 100
    assert abs(wave.x - 100) > 1

    homing = EnemyBullet((100, 100), vx=0.0, vy=3.0, effect="homing")
    for _ in range(20):
        homing.update(target_pos=(300, 100))
    assert homing.vx > 0.5

    accelerate = EnemyBullet((100, 100), vx=0.0, vy=3.0, effect="accelerate")
    for _ in range(20):
        accelerate.update()
    assert accelerate.vy > 3.5

    group = pygame.sprite.Group()
    split = EnemyBullet((100, 100), vx=0.0, vy=3.0, effect="split")
    split.split_at = 5
    group.add(split)
    for _ in range(5):
        split.update(None, group)
    assert not split.alive()
    assert len(group) == 3
    assert all(bullet.effect == "straight" for bullet in group)


def test_boss_uses_all_pattern_types():
    boss = Boss(5)
    boss.entered = True
    boss.y = boss.target_y
    boss.rect.center = (int(boss.x), int(boss.y))
    expected_counts = {
        "fan": 5, "aimed": 3, "ring": 10, "wave": 5,
        "homing": 3, "split": 2, "spiral": 5, "rush": 5,
        "bounce": 5, "mine": 2, "curve": 4, "laser": 1,
    }
    for name, count in expected_counts.items():
        bullets = pygame.sprite.Group()
        boss.use_pattern(name, bullets, target_pos=(240, 600))
        assert len(bullets) == count
        if name == "wave":
            assert all(b.effect == "wave" for b in bullets)
        if name == "homing":
            assert all(b.effect == "homing" for b in bullets)
        if name == "split":
            assert all(b.effect == "split" for b in bullets)
        if name == "rush":
            assert all(b.effect == "accelerate" for b in bullets)
        if name == "bounce":
            assert all(b.effect == "bounce" for b in bullets)
        if name == "mine":
            assert all(b.effect == "mine" for b in bullets)
        if name == "curve":
            assert all(b.effect == "curve" for b in bullets)
        if name == "laser":
            shot = next(iter(bullets))
            assert shot.effect == "laser" and not shot.is_dangerous()

    enemies = pygame.sprite.Group()
    boss.use_pattern("summon", pygame.sprite.Group(), (240, 600), enemies)
    assert len(enemies) == 2
    assert all(en.kind == "darter" for en in enemies)


def test_boss_trapezoid_pattern_widens():
    boss = Boss(1)
    boss.entered = True
    boss.y = boss.target_y
    boss.rect.center = (int(boss.x), int(boss.y))
    counts = []
    for _ in range(4):
        bullets = pygame.sprite.Group()
        boss.use_pattern("trapezoid", bullets, (240, 600))
        counts.append(len(bullets))
    assert counts == [1, 3, 5, 7]


def test_boss_profiles_by_stage():
    assert Boss(1).size == (108, 132)
    assert Boss(2).size == (108, 132)
    assert Boss(3).size == (102, 147)
    assert Boss(4).size == (102, 147)
    assert Boss(5).size == (144, 194)
    assert Boss(5).profile["asset"] == "boss_overlord.png"


def test_new_enemy_fire_patterns():
    bomber = Enemy("bomber", 200, 200, stage=1, path="straight")
    bomber.fire_chance = 1.0
    bullets = pygame.sprite.Group()
    bomber.update(bullets, (240, 600))
    assert len(bullets) == 1
    assert next(iter(bullets)).effect == "mine"

    orbiter = Enemy("orbiter", 200, 200, stage=1, path="orbit")
    orbiter.fire_chance = 1.0
    ring = pygame.sprite.Group()
    orbiter.update(ring, (240, 600))
    assert len(ring) == 8

    bouncer = Enemy("bouncer", 200, 200, stage=1, path="sine")
    bouncer.fire_chance = 1.0
    bounce = pygame.sprite.Group()
    bouncer.update(bounce, (240, 600))
    assert len(bounce) == 2
    assert all(b.effect == "bounce" for b in bounce)


def test_new_bullet_effects_mine_bounce_curve_laser():
    group = pygame.sprite.Group()
    mine = EnemyBullet((100, 100), vx=0.0, vy=1.8, effect="mine")
    group.add(mine)
    for _ in range(60):
        mine.update(None, group)
    assert mine.vx == 0.0 and mine.vy == 0.0
    for _ in range(30):
        mine.update(None, group)
    assert not mine.alive()
    assert len(group) == 8

    bounce_group = pygame.sprite.Group()
    bounce = EnemyBullet((12, 100), vx=-3.0, vy=0.0, effect="bounce")
    bounce_group.add(bounce)
    for _ in range(5):
        bounce.update()
    assert bounce.vx > 0 and bounce.bounces == 1
    steps = 0
    while bounce_group and steps < 2000:
        bounce.update()
        steps += 1
    assert bounce.bounces == 4

    curve = EnemyBullet((100, 100), vx=3.0, vy=0.0, effect="curve", turn=1)
    for _ in range(20):
        curve.update()
    assert curve.vy > 0.3

    laser_group = pygame.sprite.Group()
    laser = EnemyBullet((240, 300), vx=0.0, vy=0.0, effect="laser")
    laser_group.add(laser)
    assert laser.is_dangerous() is False
    for _ in range(44):
        laser.update()
    assert laser.is_dangerous() is False
    for _ in range(5):
        laser.update()
    assert laser.is_dangerous() is True
    assert laser.image.get_size() == (26, 560)
    for _ in range(20):
        laser.update()
    assert not laser.alive()


def test_carrier_spawns_two_darters_on_death(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    carrier = Enemy("carrier", 200, 300, 1, "straight")
    game.enemies.add(carrier)
    game.on_enemy_killed(carrier)
    darters = [en for en in game.enemies if en.kind == "darter"]
    assert len(darters) == 2


def test_boss_enraged_final_stage_summon_pattern():
    random.seed(4)
    boss = Boss(5)
    boss.entered = True
    boss.y = boss.target_y
    boss.rect.center = (int(boss.x), int(boss.y))
    boss.hp = boss.max_hp // 2
    sequence = B.boss_pattern_sequence(5, enraged=True)
    boss.attacks_fired = sequence.index("summon")
    boss.attack_timer = 1
    bullets = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    boss.update(bullets, target_pos=(240, 600), enemies=enemies)
    assert len(enemies) == 2
    assert all(en.kind == "darter" for en in enemies)


def test_powerball_moves_down_for_every_kind():
    for kind in B.POWERUPS:
        ball = PowerBall(kind, (240, 100))
        assert ball.kind == kind
        y0 = ball.y
        ball.update()
        assert ball.y > y0


def test_boss_enters_fires_and_takes_damage():
    random.seed(3)
    boss = Boss(1)
    assert boss.max_hp == 70
    bullets = pygame.sprite.Group()
    for _ in range(220):
        boss.update(bullets, target_pos=(240, 600))
    assert boss.entered is True
    for _ in range(200):
        boss.update(bullets, target_pos=(240, 600))
    assert len(bullets) > 0
    assert boss.attacks_fired >= 1
    assert boss.hit(1) is False
    assert boss.hit(boss.hp) is True
    assert boss.hp == 0


def test_asset_files_exist_with_expected_sizes():
    from entities import load_background, load_sprite

    expected = {
        "player_full.png": (60, 53),
        "player_slight.png": (60, 53),
        "player_damaged.png": (60, 53),
        "player_very.png": (60, 53),
        "enemy_small.png": (33, 36),
        "enemy_mid.png": (36, 39),
        "enemy_big.png": (56, 56),
        "enemy_darter.png": (39, 31),
        "enemy_gunner.png": (56, 22),
        "enemy_splitter.png": (36, 39),
        "enemy_bomber.png": (42, 39),
        "enemy_orbiter.png": (38, 40),
        "enemy_carrier.png": (56, 77),
        "enemy_bouncer.png": (46, 36),
        "boss_battlecruiser.png": (108, 132),
        "boss_dreadnought.png": (102, 147),
        "boss_overlord.png": (144, 194),
        "drone.png": (28, 28),
        "powerup_heal.png": (36, 36),
        "powerup_power.png": (36, 36),
        "powerup_energy.png": (36, 36),
        "powerup_shield.png": (36, 36),
        "powerup_drone.png": (36, 36),
        "bullet_player.png": (6, 32),
        "bullet_drone.png": (6, 32),
        "bullet_enemy.png": (14, 14),
        "bullet_accelerate.png": (14, 14),
        "bullet_wave.png": (14, 14),
        "bullet_homing.png": (14, 14),
        "bullet_split.png": (22, 22),
        "bullet_mine.png": (22, 22),
        "bullet_bounce.png": (14, 14),
        "bullet_curve.png": (14, 14),
        "bullet_laser_warn.png": (10, 560),
        "bullet_laser.png": (26, 560),
    }
    for name, size in expected.items():
        assert load_sprite(name).get_size() == size
    for i in range(1, B.TOTAL_STAGES + 1):
        assert load_background(f"bg_stage{i}.jpg").get_size() == (B.SCREEN_W, B.SCREEN_H)
    assert load_background("bg_menu.jpg").get_size() == (B.SCREEN_W, B.SCREEN_H)


def test_enemy_flash_uses_white_silhouette():
    enemy = Enemy("small", 100, 100)
    w, h = enemy.flash_image.get_size()
    colors = [enemy.flash_image.get_at((x, y)) for y in range(0, h, 2) for x in range(0, w, 2)]
    assert any(c.a > 0 and c.r == c.g == c.b == 255 for c in colors)
    assert any(c.a == 0 for c in colors)


def test_start_menu_selects_only_unlocked_stages(tmp_path):
    game = make_game(tmp_path, unlocked=3)
    assert game.state == PlaneWar.START
    assert game.selected_stage == 3
    post_key(pygame.K_LEFT)
    game.handle_events()
    assert game.selected_stage == 2
    post_key(pygame.K_RIGHT)
    post_key(pygame.K_RIGHT)
    game.handle_events()
    assert game.selected_stage == 3


def test_enter_starts_selected_stage(tmp_path):
    game = make_game(tmp_path, unlocked=2)
    post_key(pygame.K_RETURN)
    assert game.handle_events() is True
    assert game.state == PlaneWar.PLAY
    assert game.stage == 2
    assert game.waves_left == B.wave_count(2)
    assert game.player.lives == B.PLAYER["start_lives"]


def test_pause_resume_and_back_to_menu(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    post_key(pygame.K_p)
    game.handle_events()
    assert game.state == PlaneWar.PAUSE
    post_key(pygame.K_RETURN)
    game.handle_events()
    assert game.state == PlaneWar.PLAY
    post_key(pygame.K_ESCAPE)
    game.handle_events()
    assert game.state == PlaneWar.PAUSE
    post_key(pygame.K_ESCAPE)
    game.handle_events()
    assert game.state == PlaneWar.START


def test_wave_spawns_and_boss_appears_after_clear(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.wave_timer = 0
    game.update_play()
    assert len(game.enemies) > 0
    assert game.waves_left == B.wave_count(1) - 1

    game.enemies.empty()
    game.waves_left = 0
    game.update_play()
    assert game.boss is not None
    assert game.boss.hp == B.boss_hp(1)


def test_boss_kill_advances_stage_and_unlocks_next(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.waves_left = 0
    game.enemies.empty()
    game.update_play()
    assert game.boss is not None
    bring_boss_on_screen(game)

    game.boss.hp = 1
    game.bullets.add(Bullet((game.boss.rect.centerx, game.boss.rect.centery + 30)))
    game.update_play()
    assert game.state == PlaneWar.STAGE_CLEAR
    assert game.boss is None
    assert game.score >= B.boss_score(1) + B.stage_clear_bonus(1)
    assert game.unlocked == 2
    saved = json.loads((tmp_path / "save.json").read_text(encoding="utf-8"))
    assert saved["highest_unlocked_stage"] == 2

    post_key(pygame.K_RETURN)
    game.handle_events()
    assert game.state == PlaneWar.PLAY
    assert game.stage == 2
    assert game.waves_left == B.wave_count(2)


def test_final_stage_boss_win_shows_victory(tmp_path):
    game = make_game(tmp_path, unlocked=B.TOTAL_STAGES)
    game.start_run(B.TOTAL_STAGES)
    game.waves_left = 0
    game.enemies.empty()
    game.update_play()
    bring_boss_on_screen(game)
    game.boss.hp = 1
    game.bullets.add(Bullet((game.boss.rect.centerx, game.boss.rect.centery + 30)))
    game.update_play()
    assert game.state == PlaneWar.VICTORY
    assert game.unlocked == B.TOTAL_STAGES

    post_key(pygame.K_RETURN)
    game.handle_events()
    assert game.state == PlaneWar.START


def test_game_over_saves_high_score(tmp_path):
    game = make_game(tmp_path, high=100)
    game.start_run(1)
    game.score = 999
    game.player.lives = 1
    game.player.invincible = 0
    game.player.shield = 0
    game.hurt()
    assert game.state == PlaneWar.OVER
    assert game.high == 999
    saved = json.loads((tmp_path / "save.json").read_text(encoding="utf-8"))
    assert saved["high_score"] == 999

    post_key(pygame.K_RETURN)
    game.handle_events()
    assert game.state == PlaneWar.START


def test_bomb_clears_enemies_and_damages_boss(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    enemy = Enemy("small", 200, 200)
    game.enemies.add(enemy)
    game.enemy_bullets.add(EnemyBullet((200, 300)))
    game.energy = B.ENERGY["max"]
    score_before = game.score
    game.use_bomb()
    assert len(game.enemies) == 0
    assert len(game.enemy_bullets) == 0
    assert game.energy == 0
    assert game.score == score_before + enemy.score

    game.energy = B.ENERGY["max"]
    game.spawn_boss()
    boss = game.boss
    hp_before = boss.hp
    game.use_bomb()
    assert boss.hp == hp_before - B.ENERGY["bomb_boss_damage"]


def test_powerups_apply_effects(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.collect_power(PowerBall("energy", (240, 300)))
    assert game.energy == B.ENERGY["pickup_gain"]
    game.collect_power(PowerBall("power", (240, 300)))
    assert game.player.firepower == 2
    game.collect_power(PowerBall("shield", (240, 300)))
    assert game.player.shield == B.PLAYER["shield_frames"]
    game.player.lives = 3
    game.collect_power(PowerBall("heal", (240, 300)))
    assert game.player.lives == 4


def test_boss_enrage_adds_ring_pattern_and_faster_attacks():
    random.seed(2)
    boss = Boss(1)
    boss.entered = True
    boss.y = boss.target_y
    boss.rect.center = (int(boss.x), int(boss.y))
    boss.hp = boss.max_hp // 2
    assert boss.enraged is True

    bullets = pygame.sprite.Group()
    for _ in range(3):
        boss.attack_timer = 1
        boss.update(bullets, (240, 600))
    assert boss.attacks_fired == 3
    assert len(bullets) >= 5 + 3 + 10
    assert boss.attack_timer <= B.boss_attack_interval(1, enraged=True) + 8


def test_drone_powerup_spawns_caps_and_expires(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.collect_power(PowerBall("drone", (240, 300)))
    assert len(game.drones) == 1
    game.collect_power(PowerBall("drone", (240, 300)))
    assert len(game.drones) == 2
    assert {drone.side for drone in game.drones} == {-1, 1}
    game.collect_power(PowerBall("drone", (240, 300)))
    assert len(game.drones) == 2
    for drone in game.drones:
        drone.life = 1
        drone.update(game.player, [], game.bullets)
    assert len(game.drones) == 0


def test_drone_fires_at_nearest_target_and_follows_player():
    player = Player()
    drone = Drone(-1)
    bullets = pygame.sprite.Group()
    drone.fire_timer = 0
    drone.update(player, [(100, 100), (400, 50)], bullets)
    assert len(bullets) == 1
    bullet = next(iter(bullets))
    assert bullet.vx < 0 and bullet.vy < 0
    assert drone.rect.centerx < player.rect.centerx

    straight = pygame.sprite.Group()
    drone.fire_timer = 0
    drone.update(player, [], straight)
    shot = next(iter(straight))
    assert shot.vx == 0 and shot.vy < 0


def test_shift_focus_slows_movement_and_shrinks_hitbox(tmp_path, monkeypatch):
    game = make_game(tmp_path)
    game.start_run(1)

    x0 = game.player.rect.x
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: FakeKeys(pygame.K_RIGHT))
    game.update_play()
    normal_dx = game.player.rect.x - x0
    assert normal_dx == round(B.PLAYER["speed"])
    normal_hitbox = game.player.hitbox.size

    x1 = game.player.rect.x
    monkeypatch.setattr(pygame.key, "get_pressed",
                        lambda: FakeKeys(pygame.K_LSHIFT, pygame.K_RIGHT))
    game.update_play()
    focus_dx = game.player.rect.x - x1
    assert focus_dx == round(B.PLAYER["speed"] * B.PLAYER["focus_factor"])
    assert focus_dx < normal_dx
    assert game.player.focused is True
    assert game.player.hitbox.width < normal_hitbox[0]
    assert game.player.hitbox.height < normal_hitbox[1]


def test_shift_shrinks_collision_hitbox_against_bullets(tmp_path, monkeypatch):
    game = make_game(tmp_path)
    game.start_run(1)
    game.player.rect.center = (240, 590)

    game.enemy_bullets.add(EnemyBullet((220, 590), vx=0.0, vy=0.0))
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: FakeKeys(pygame.K_LSHIFT))
    game.update_play()
    assert game.player.lives == B.PLAYER["start_lives"]
    assert len(game.enemy_bullets) == 1

    game.enemy_bullets.empty()
    game.enemy_bullets.add(EnemyBullet((220, 590), vx=0.0, vy=0.0))
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: FakeKeys())
    game.update_play()
    assert game.player.lives == B.PLAYER["start_lives"] - 1
    assert len(game.enemy_bullets) == 0


def test_space_fires_bullets_by_firepower_with_cooldown(tmp_path, monkeypatch):
    game = make_game(tmp_path)
    game.start_run(1)
    game.player.firepower = 3
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: FakeKeys(pygame.K_SPACE))
    game.update_play()
    assert len(game.bullets) == len(B.FIRE["patterns"][3])
    assert game.fire_cooldown == B.FIRE["cooldown_frames"]
    game.update_play()
    assert len(game.bullets) == len(B.FIRE["patterns"][3])


def test_q_without_energy_shows_feedback(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.energy = 0
    enemy = Enemy("small", 200, 200)
    game.enemies.add(enemy)
    post_key(pygame.K_q)
    game.handle_events()
    assert game.banner_timer == 40
    assert game.banner
    assert len(game.enemies) == 1
    assert game.energy == 0


def test_q_with_full_energy_fires_bomb(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    enemy = Enemy("small", 200, 200)
    game.enemies.add(enemy)
    game.enemy_bullets.add(EnemyBullet((200, 300)))
    game.energy = B.ENERGY["max"]
    score_before = game.score
    post_key(pygame.K_q)
    game.handle_events()
    assert len(game.enemies) == 0
    assert len(game.enemy_bullets) == 0
    assert game.energy == 0
    assert game.score == score_before + enemy.score


def test_mouse_control_toggle_persists(tmp_path):
    game = make_game(tmp_path)
    assert game.control_mode == 0
    post_key(pygame.K_m)
    game.handle_events()
    assert game.control_mode == 1
    saved = json.loads((tmp_path / "save.json").read_text(encoding="utf-8"))
    assert saved["control_mode"] == 1
    loaded = PlaneWar(save_path=str(tmp_path / "save.json"))
    assert loaded.control_mode == 1


def test_m_toggles_control_mode_during_play_with_banner(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    post_key(pygame.K_m)
    game.handle_events()
    assert game.control_mode == 1
    assert game.banner_timer == 70
    assert game.banner
    assert json.loads((tmp_path / "save.json").read_text(encoding="utf-8"))["control_mode"] == 1
    post_key(pygame.K_m)
    game.handle_events()
    assert game.control_mode == 0


def test_pity_drop_guarantees_first_drone_of_stage(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    random.seed(0)
    game.kills_since_drop = B.DROP_PITY_KILLS - 1
    game.on_enemy_killed(Enemy("small", 200, 200))
    assert [ball.kind for ball in game.powers] == ["drone"]
    assert game.drone_dropped_this_stage is True
    assert game.kills_since_drop == 0

    game.kills_since_drop = B.DROP_PITY_KILLS - 1
    game.on_enemy_killed(Enemy("small", 200, 200))
    assert len(game.powers) == 2
    assert game.kills_since_drop == 0


def test_boss_enrage_shows_banner(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    game.waves_left = 0
    game.enemies.empty()
    game.update_play()
    bring_boss_on_screen(game)
    game.boss.hp = game.boss.max_hp // 2
    game.update_play()
    assert game.boss is not None
    assert game.boss.enraged is True
    assert game.boss_enrage_announced is True
    assert game.banner_timer == 100
    assert game.banner


def test_mouse_mode_follows_cursor(tmp_path, monkeypatch):
    game = make_game(tmp_path)
    game.control_mode = 1
    game.start_run(1)
    monkeypatch.setattr(pygame.mouse, "get_focused", lambda: True)
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (120, 220))
    game.update_play()
    assert game.player.rect.center == (120, 220)


def test_mouse_mode_ignores_unfocused_cursor(tmp_path, monkeypatch):
    game = make_game(tmp_path)
    game.control_mode = 1
    game.start_run(1)
    expected = game.player.rect.center
    monkeypatch.setattr(pygame.mouse, "get_focused", lambda: False)
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: (0, 0))
    game.update_play()
    assert game.player.rect.center == expected


def test_draw_covers_every_state(tmp_path):
    game = make_game(tmp_path)
    game.draw()
    game.start_run(1)
    game.collect_power(PowerBall("drone", (240, 300)))
    game.collect_power(PowerBall("drone", (240, 300)))
    for drone in game.drones:
        drone.update(game.player, [], game.bullets)
    game.draw()
    game.spawn_boss()
    game.boss.hp = game.boss.max_hp // 2
    game.draw()
    game.state = PlaneWar.PAUSE
    game.draw()
    game.state = PlaneWar.STAGE_CLEAR
    game.stage_clear_bonus = 200
    game.draw()
    game.state = PlaneWar.VICTORY
    game.draw()
    game.state = PlaneWar.OVER
    game.draw()


def test_auto_toggle_starts_selected_stage(tmp_path):
    game = make_game(tmp_path, unlocked=2)
    post_key(pygame.K_t)
    game.handle_events()
    assert game.auto_play is True
    assert game.selected_stage == 2
    assert game.auto_timer == 40
    assert game.banner_timer == 70
    for _ in range(40):
        game.update_idle()
    assert game.state == PlaneWar.PLAY
    assert game.stage == 2


def test_auto_mode_moves_toward_enemy_and_fires(tmp_path):
    game = make_game(tmp_path)
    game.auto_play = True
    game.start_run(1)
    game.enemies.add(Enemy("small", 90, 300, 1, "straight"))
    x0 = game.player.rect.centerx
    game.update_play()
    assert game.player.rect.centerx < x0
    assert len(game.bullets) > 0
    assert game.player.lives == B.PLAYER["start_lives"]


def test_auto_advances_after_stage_clear_and_retries_after_over(tmp_path):
    game = make_game(tmp_path)
    game.auto_play = True
    game.start_run(1)
    game.state = PlaneWar.STAGE_CLEAR
    game.auto_timer = 1
    game.update_idle()
    assert game.state == PlaneWar.PLAY
    assert game.stage == 2

    stage = game.stage
    game.state = PlaneWar.OVER
    game.auto_timer = 1
    game.update_idle()
    assert game.state == PlaneWar.PLAY
    assert game.stage == stage
    assert game.score == 0


def test_auto_bombs_boss_when_energy_full(tmp_path):
    game = make_game(tmp_path)
    game.auto_play = True
    game.start_run(1)
    game.spawn_boss()
    bring_boss_on_screen(game)
    game.energy = B.ENERGY["max"]
    hp_before = game.boss.hp
    game.update_play()
    assert game.boss.hp == hp_before - B.ENERGY["bomb_boss_damage"]
    assert game.energy == 0


def test_auto_victory_loops_to_stage_one(tmp_path):
    game = make_game(tmp_path, unlocked=B.TOTAL_STAGES)
    game.auto_play = True
    game.state = PlaneWar.VICTORY
    game.auto_timer = 1
    game.update_idle()
    assert game.state == PlaneWar.START
    assert game.selected_stage == 1
    assert game.auto_timer == 40
    for _ in range(40):
        game.update_idle()
    assert game.state == PlaneWar.PLAY
    assert game.stage == 1


def test_headless_simulation_runs_without_errors(tmp_path):
    game = make_game(tmp_path)
    game.start_run(1)
    for _ in range(200):
        game.update_play()
    game.draw()

    game.state = PlaneWar.PLAY
    game.player.lives = B.PLAYER["start_lives"]
    game.waves_left = 0
    game.enemies.empty()
    game.update_play()
    assert game.boss is not None
    for _ in range(450):
        if game.state == PlaneWar.PLAY:
            game.update_play()
        else:
            game.update_idle()
    game.draw()
