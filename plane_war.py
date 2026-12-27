# -*- coding: utf-8 -*-
"""
飞机大战 —— Pygame 实现，几何图形绘制，无需任何图片素材。

运行:
    pip install -r requirements.txt
    python plane_war.py

操作:
    方向键 / W A S D    移动
    Shift               低速精准移动（显示判定点）
    空格                射击（可长按连发）
    Q                   能量满时清屏大招
    P / Esc             暂停 / 返回
    回车                开始 / 继续
    左右键              主菜单选择已解锁关卡
"""

import math
import os
import random

import pygame

import balance as B
from autopilot import decide as auto_decide
from balance import (
    DRONE,
    DROP_PITY_KILLS,
    ENERGY,
    FIRE,
    PLAYER,
    TOTAL_STAGES,
    choose_formation,
    formation_layout,
    power_drop_chance,
    roll_powerup,
    stage_clear_bonus,
    unlocked_after_clear,
    wave_count,
    wave_interval,
)
from entities import (
    BLUE, CYAN, GREEN, GREY, LIGHT_BLUE, ORANGE, PURPLE, RED, WHITE, YELLOW,
    Boss, Bullet, Drone, Enemy, Particle, Player, PowerBall, Star,
    load_background, load_sprite,
)
from save_manager import load_state, save_state

W, H = B.SCREEN_W, B.SCREEN_H

CN_CANDIDATES = [
    "microsoftyahei", "msyh", "msyhbd", "simhei", "simsun", "dengxian",
    "notosanscjksc", "notosanscjk", "notosansmonocjksc",
    "sourcehansanssc", "wenquanyizenhei", "wenquanyimicrohei",
    "pingfangsc", "hiraginosansgb", "arialunicodems",
]

CN_FALLBACK_FILES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/System/Library/Fonts/PingFang.ttc",
]


def find_cn_font():
    """找一个能显示中文的字体，找不到就返回 None（界面自动切英文）。"""
    for name in CN_CANDIDATES:
        try:
            path = pygame.font.match_font(name)
        except Exception:
            path = None
        if path:
            return path
    for path in CN_FALLBACK_FILES:
        if os.path.exists(path):
            return path
    return None


class PlaneWar:
    START, PLAY, PAUSE, STAGE_CLEAR, OVER, VICTORY = (
        "start", "play", "pause", "clear", "over", "victory"
    )

    def __init__(self, save_path=None):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("飞机大战")
        self.clock = pygame.time.Clock()
        self.save_path = save_path

        self.cn_font_path = find_cn_font()
        self.cn = self.cn_font_path is not None
        self._fonts = {}

        data = load_state(self.save_path)
        self.high = data["high_score"]
        self.unlocked = data["highest_unlocked_stage"]
        self.control_mode = data["control_mode"]
        self.selected_stage = self.unlocked
        self.life_icon = pygame.transform.scale(load_sprite("player_full.png"), (30, 27))
        self.menu_ship = pygame.transform.scale(load_sprite("player_full.png"), (84, 74))
        self.auto_play = False
        self.auto_timer = 0

        self.stars = [Star() for _ in range(70)]
        self.particles = []
        self.state = self.START
        self.reset_run(1)

    # ------------------------------------------------------------ 工具
    def font(self, size):
        if size not in self._fonts:
            source = self.cn_font_path if self.cn else None
            self._fonts[size] = pygame.font.Font(source, size)
        return self._fonts[size]

    def t(self, zh, en):
        return zh if self.cn else en

    def text(self, surf, s, size, color, pos, anchor="topleft", alpha=255, shadow=True):
        img = self.font(size).render(s, True, color)
        if alpha < 255:
            img.set_alpha(alpha)
        rect = img.get_rect(**{anchor: pos})
        if shadow:
            shade = self.font(size).render(s, True, (0, 0, 0))
            shade.set_alpha(int(alpha * 0.65))
            surf.blit(shade, rect.move(1, 2))
        surf.blit(img, rect)
        return rect

    def current_background(self):
        if self.state == self.START:
            return load_background("bg_menu.jpg")
        return load_background(f"bg_stage{self.stage}.jpg")

    # ------------------------------------------------------------ 存档
    def save_progress(self):
        save_state({
            "high_score": self.high,
            "highest_unlocked_stage": self.unlocked,
            "control_mode": self.control_mode,
        }, self.save_path)

    def update_high(self):
        if self.score > self.high:
            self.high = self.score

    # ------------------------------------------------------------ 状态
    def clear_field(self):
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.powers = pygame.sprite.Group()
        self.boss = None
        self.boss_spawned = False

    def reset_run(self, stage):
        self.stage = stage
        self.score = 0
        self.energy = 0
        self.player = Player()
        self.mouse_target = self.player.rect.center
        self.drones = pygame.sprite.Group()
        self.clear_field()
        self.waves_left = 0
        self.wave_timer = 0
        self.fire_cooldown = 0
        self.stage_clear_bonus = 0
        self.banner = ""
        self.banner_timer = 0
        self.focused = False
        self.particles = []
        self.kills_since_drop = 0
        self.drone_dropped_this_stage = False
        self.boss_enrage_announced = False

    def begin_stage(self, stage):
        self.stage = stage
        self.clear_field()
        self.waves_left = wave_count(stage)
        self.wave_timer = 55
        self.banner = self.t(f"第 {stage} 关", f"STAGE {stage}")
        self.banner_timer = 110
        self.focused = False
        self.kills_since_drop = 0
        self.drone_dropped_this_stage = False
        self.boss_enrage_announced = False

    def start_run(self, stage):
        self.reset_run(stage)
        self.begin_stage(stage)
        self.state = self.PLAY
        self.auto_timer = 0

    def next_stage(self):
        self.begin_stage(self.stage + 1)
        self.state = self.PLAY
        self.auto_timer = 0

    def to_start(self):
        self.clear_field()
        self.drones.empty()
        self.waves_left = 0
        self.wave_timer = 0
        self.banner = ""
        self.banner_timer = 0
        self.particles = []
        self.selected_stage = self.unlocked
        self.state = self.START
        self.auto_timer = 40 if self.auto_play else 0

    def pause_to_menu(self):
        self.update_high()
        self.save_progress()
        self.to_start()

    def game_over(self):
        self.update_high()
        self.save_progress()
        self.state = self.OVER
        self.auto_timer = 60 if self.auto_play else 0

    def toggle_auto(self):
        self.auto_play = not self.auto_play
        if self.auto_play:
            if self.state == self.START:
                self.selected_stage = self.unlocked
            if self.state in (self.START, self.STAGE_CLEAR):
                self.auto_timer = 40
            elif self.state in (self.OVER, self.VICTORY):
                self.auto_timer = 60
            else:
                self.auto_timer = 0
            self.banner = self.t("自动游玩：开", "AUTO PLAY: ON")
        else:
            self.auto_timer = 0
            self.banner = self.t("自动游玩：关", "AUTO PLAY: OFF")
        self.banner_timer = 70

    # ------------------------------------------------------------ 循环
    def handle_events(self):
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return False
            if e.type != pygame.KEYDOWN:
                continue

            if e.key == pygame.K_ESCAPE:
                if self.state == self.PLAY:
                    self.state = self.PAUSE
                elif self.state == self.PAUSE:
                    self.pause_to_menu()
                elif self.state == self.START:
                    return False
                else:
                    self.to_start()

            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.state == self.START:
                    self.start_run(self.selected_stage)
                elif self.state == self.PAUSE:
                    self.state = self.PLAY
                elif self.state == self.STAGE_CLEAR:
                    self.next_stage()
                elif self.state in (self.OVER, self.VICTORY):
                    self.to_start()

            elif e.key == pygame.K_p:
                if self.state == self.PLAY:
                    self.state = self.PAUSE
                elif self.state == self.PAUSE:
                    self.state = self.PLAY

            elif e.key == pygame.K_q and self.state == self.PLAY:
                if self.energy >= ENERGY["max"]:
                    self.use_bomb()
                else:
                    self.banner = self.t("能量不足", "NOT ENOUGH ENERGY")
                    self.banner_timer = 40

            elif e.key in (pygame.K_t, pygame.K_F2):
                self.toggle_auto()

            elif e.key == pygame.K_m and self.state in (self.START, self.PLAY, self.PAUSE):
                self.control_mode = 1 - self.control_mode
                self.save_progress()
                if self.state != self.START:
                    self.banner = self.t(
                        "操作：鼠标" if self.control_mode == 1 else "操作：键盘",
                        "CONTROL: MOUSE" if self.control_mode == 1 else "CONTROL: KEYBOARD",
                    )
                    self.banner_timer = 70

            elif self.state == self.START and e.key in (
                    pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d):
                step = -1 if e.key in (pygame.K_LEFT, pygame.K_a) else 1
                self.selected_stage = max(1, min(self.unlocked, self.selected_stage + step))
        return True

    def use_bomb(self):
        if self.energy < ENERGY["max"]:
            return
        for en in list(self.enemies):
            self.on_enemy_killed(en)
        self.enemies.empty()
        self.enemy_bullets.empty()
        if self.boss is not None:
            if self.boss.hit(ENERGY["bomb_boss_damage"]):
                self.on_boss_killed()
        self.energy = 0

    def boom(self, x, y, color, count=14):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def spawn_wave(self):
        name = choose_formation(self.stage)
        for spot in formation_layout(name, self.stage):
            self.enemies.add(Enemy(spot["kind"], spot["x"], spot["y"], self.stage, spot["path"]))

    def spawn_boss(self):
        self.boss_spawned = True
        self.boss = Boss(self.stage)
        self.boss_enrage_announced = False
        self.banner = self.t("BOSS 来袭", "BOSS INCOMING")
        self.banner_timer = 90

    def on_enemy_killed(self, en):
        self.score += en.score
        self.energy = min(ENERGY["max"], self.energy + ENERGY["kill_gain"].get(en.kind, 0))
        self.boom(en.rect.centerx, en.rect.centery, ORANGE, 8 + en.score // 15)
        if en.kind == "carrier":
            for dx in (-28, 28):
                sx = max(30, min(W - 30, en.rect.centerx + dx))
                self.enemies.add(Enemy("darter", sx, en.rect.centery, self.stage, "zigzag"))
        self.kills_since_drop += 1
        if (self.kills_since_drop >= DROP_PITY_KILLS
                or random.random() < power_drop_chance(en.kind, self.stage)):
            kind = "drone" if not self.drone_dropped_this_stage else roll_powerup()
            if kind == "drone":
                self.drone_dropped_this_stage = True
            self.powers.add(PowerBall(kind, en.rect.center))
            self.kills_since_drop = 0

    def on_boss_killed(self):
        boss = self.boss
        if boss is None:
            return
        self.score += boss.score
        self.energy = min(ENERGY["max"], self.energy + 20)
        self.boom(boss.rect.centerx, boss.rect.centery, ORANGE, 60)
        self.boom(boss.rect.centerx, boss.rect.centery, RED, 40)
        self.player.heal()
        self.player.add_power()
        self.boss = None
        self.on_stage_clear()

    def on_stage_clear(self):
        self.stage_clear_bonus = stage_clear_bonus(self.stage)
        self.score += self.stage_clear_bonus
        self.update_high()
        self.unlocked = unlocked_after_clear(self.unlocked, self.stage)
        self.save_progress()
        self.enemy_bullets.empty()
        self.enemies.empty()
        self.state = self.VICTORY if self.stage >= TOTAL_STAGES else self.STAGE_CLEAR
        self.auto_timer = 45 if self.auto_play else 0

    def add_drone(self):
        if len(self.drones) >= DRONE["max_count"]:
            for drone in self.drones:
                drone.life = max(drone.life, DRONE["life_frames"])
            return
        used_sides = {drone.side for drone in self.drones}
        self.drones.add(Drone(-1 if -1 not in used_sides else 1))

    def collect_power(self, ball):
        p = self.player
        if ball.kind == "energy":
            self.energy = min(ENERGY["max"], self.energy + ENERGY["pickup_gain"])
            color = YELLOW
        elif ball.kind == "heal":
            p.heal()
            color = GREEN
        elif ball.kind == "power":
            p.add_power()
            color = ORANGE
        elif ball.kind == "drone":
            self.add_drone()
            color = LIGHT_BLUE
        else:
            p.shield = PLAYER["shield_frames"]
            color = CYAN
        self.boom(ball.rect.centerx, ball.rect.centery, color, 8)

    def hurt(self):
        if self.player.apply_damage():
            self.boom(self.player.rect.centerx, self.player.rect.centery, RED, 12)
            if self.player.lives <= 0:
                self.boom(self.player.rect.centerx, self.player.rect.centery, BLUE, 30)
                self.game_over()

    def update_idle(self):
        for s in self.stars:
            s.update()
        self.particles = [p for p in self.particles if p.update()]
        if self.banner_timer > 0:
            self.banner_timer -= 1
        if not self.auto_play:
            return
        if self.auto_timer > 0:
            self.auto_timer -= 1
        if self.auto_timer > 0:
            return
        if self.state == self.START:
            self.start_run(self.selected_stage)
        elif self.state == self.STAGE_CLEAR:
            self.next_stage()
        elif self.state == self.OVER:
            self.start_run(self.stage)
        elif self.state == self.VICTORY:
            self.to_start()
            self.selected_stage = 1

    def auto_bounds(self):
        p = self.player
        return (
            p.rect.width // 2 + 8,
            76,
            W - p.rect.width // 2 - 8,
            H - 30 - p.rect.height // 2,
        )

    def auto_decision(self):
        p = self.player
        bounds = self.auto_bounds()
        bullets = []
        for b in self.enemy_bullets:
            cx, cy = b.rect.centerx, b.rect.centery
            if b.effect == "laser":
                y = max(b.rect.top, 0)
                bottom = min(b.rect.bottom, H)
                while y <= bottom:
                    bullets.append((cx, y, 0.0, 0.0))
                    y += 44
            else:
                bullets.append((cx, cy, b.vx, b.vy))
                if b.effect == "bounce":
                    bullets.append((cx, cy, -b.vx, b.vy))
                elif b.effect == "homing":
                    dx = p.rect.centerx - cx
                    dy = p.rect.centery - cy
                    dist = math.hypot(dx, dy) or 1.0
                    speed = math.hypot(b.vx, b.vy)
                    bullets.append((cx, cy, dx / dist * speed, dy / dist * speed))
        enemies = []
        for en in self.enemies:
            vx, vy = en.velocity()
            enemies.append((
                en.rect.centerx, en.rect.centery,
                en.rect.width / 2, en.rect.height / 2,
                vx, vy,
            ))
        powerups = [(ball.rect.centerx, ball.rect.centery, ball.kind) for ball in self.powers]
        boss = None
        if self.boss is not None:
            boss = (
                self.boss.rect.centerx,
                self.boss.rect.centery,
                self.boss.rect.width / 2,
                self.boss.rect.height / 2,
            )
        return auto_decide(
            p.rect.centerx, p.rect.centery, bounds,
            bullets, enemies, powerups, boss, self.energy,
        )

    def update_play(self):
        p = self.player
        keys = pygame.key.get_pressed()
        if self.auto_play:
            decision = self.auto_decision()
            focused = False
            dx, dy = decision.dx, decision.dy
            length = math.hypot(dx, dy)
            if length > 1e-6:
                dx /= length
                dy /= length
            p.rect.x += round(dx * p.speed)
            p.rect.y += round(dy * p.speed)
            left, top, right, bottom = self.auto_bounds()
            p.rect.center = (
                max(left, min(right, p.rect.centerx)),
                max(top, min(bottom, p.rect.centery)),
            )
            firing = decision.fire
            if decision.bomb and self.energy >= ENERGY["max"]:
                self.use_bomb()
        else:
            focused = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
            firing = keys[pygame.K_SPACE]
            if self.control_mode == 1:
                if pygame.mouse.get_focused():
                    pos = pygame.mouse.get_pos()
                    if self.screen.get_rect().collidepoint(pos):
                        self.mouse_target = pos
                p.rect.center = self.mouse_target
            else:
                speed = p.speed * (PLAYER["focus_factor"] if focused else 1.0)
                dx = (1 if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) else 0) - (
                    1 if (keys[pygame.K_LEFT] or keys[pygame.K_a]) else 0)
                dy = (1 if (keys[pygame.K_DOWN] or keys[pygame.K_s]) else 0) - (
                    1 if (keys[pygame.K_UP] or keys[pygame.K_w]) else 0)
                if dx and dy:
                    dx *= 0.7071
                    dy *= 0.7071
                p.rect.x += round(dx * speed)
                p.rect.y += round(dy * speed)
        self.focused = focused
        p.rect.clamp_ip(self.screen.get_rect())
        p.update(focused)

        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
        if firing and self.fire_cooldown == 0:
            for vx, vy in FIRE["patterns"][p.firepower]:
                self.bullets.add(Bullet(p.rect.midtop, vx, vy))
            self.fire_cooldown = FIRE["cooldown_frames"]

        if self.banner_timer > 0:
            self.banner_timer -= 1

        if self.waves_left > 0:
            self.wave_timer -= 1
            if self.wave_timer <= 0:
                self.spawn_wave()
                self.waves_left -= 1
                self.wave_timer = wave_interval(self.stage)
        elif not self.boss_spawned and self.boss is None and not self.enemies:
            self.spawn_boss()

        for en in list(self.enemies):
            en.update(self.enemy_bullets, p.rect.center)

        targets = [en.rect.center for en in self.enemies]
        if self.boss is not None:
            targets.append(self.boss.rect.center)
        for drone in list(self.drones):
            drone.update(p, targets, self.bullets)

        self.bullets.update()
        for bullet in list(self.enemy_bullets):
            bullet.update(p.rect.center, self.enemy_bullets)
        self.powers.update()
        if self.boss is not None:
            self.boss.update(self.enemy_bullets, p.rect.center, self.enemies)
            if self.boss.enraged and not self.boss_enrage_announced:
                self.boss_enrage_announced = True
                self.banner = self.t("BOSS 狂暴！", "BOSS ENRAGED!")
                self.banner_timer = 100
                self.boom(self.boss.rect.centerx, self.boss.rect.centery, YELLOW, 20)

        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for en, hit_bullets in hits.items():
            if en.hp <= 0:
                continue
            if en.hit(len(hit_bullets)):
                self.on_enemy_killed(en)
                en.kill()

        if self.boss is not None:
            boss_hits = pygame.sprite.spritecollide(self.boss, self.bullets, True)
            for _ in boss_hits:
                if self.boss is None or self.boss.hit(1):
                    self.on_boss_killed()
                    break
            if self.state != self.PLAY:
                return

        for ball in pygame.sprite.spritecollide(p, self.powers, True):
            self.collect_power(ball)

        for en in list(self.enemies):
            if p.hitbox.colliderect(en.rect):
                en.kill()
                self.boom(en.rect.centerx, en.rect.centery, RED, 18)
                self.hurt()
                if self.state != self.PLAY:
                    return

        for b in list(self.enemy_bullets):
            if not b.is_dangerous():
                continue
            if p.hitbox.colliderect(b.rect):
                b.kill()
                self.boom(b.rect.centerx, b.rect.centery, PURPLE, 8)
                self.hurt()
                if self.state != self.PLAY:
                    return

        if self.boss is not None and p.hitbox.colliderect(self.boss.rect):
            self.hurt()
            if self.state != self.PLAY:
                return

        self.particles = [pt for pt in self.particles if pt.update()]

    # ------------------------------------------------------------ 绘制
    def draw_play(self):
        p = self.player
        self.enemies.draw(self.screen)
        self.bullets.draw(self.screen)
        self.enemy_bullets.draw(self.screen)
        self.powers.draw(self.screen)
        if self.boss is not None:
            self.screen.blit(self.boss.image, self.boss.rect)
            if self.boss.enraged:
                pygame.draw.ellipse(self.screen, (255, 190, 40),
                                    self.boss.rect.inflate(16, 16), 2)
        for drone in self.drones:
            drone.draw(self.screen)
        p.draw(self.screen, self.focused)

        self.text(self.screen, self.t(f"得分：{self.score}", f"Score: {self.score}"),
                  22, WHITE, (10, 8))
        self.text(self.screen, self.t(f"最高：{max(self.high, self.score)}",
                                      f"Best: {max(self.high, self.score)}"), 17, GREY, (10, 37))
        self.text(self.screen, self.t(f"第 {self.stage} 关", f"STAGE {self.stage}"),
                  17, LIGHT_BLUE, (W // 2, 12), anchor="midtop")
        if self.auto_play:
            self.text(self.screen, self.t("自动游玩中", "AUTO PLAY"), 13, CYAN,
                      (W // 2, 34), anchor="midtop")

        for i in range(p.lives):
            x = W - 22 - i * 30
            self.screen.blit(self.life_icon, self.life_icon.get_rect(center=(x, 28)))

        if self.boss is not None and self.boss.max_hp > 0:
            ratio = max(0.0, self.boss.hp / self.boss.max_hp)
            bar = pygame.Rect(50, 62, W - 100, 12)
            pygame.draw.rect(self.screen, (40, 46, 66), bar, border_radius=6)
            if ratio > 0:
                fill_w = max(4, int((bar.width - 4) * ratio))
                bar_color = (255, 190, 40) if self.boss.enraged else (230, 70, 90)
                pygame.draw.rect(self.screen, bar_color,
                                 (bar.x + 2, bar.y + 2, fill_w, bar.height - 4), border_radius=4)
            pygame.draw.rect(self.screen, GREY, bar, 1, border_radius=6)

        pygame.draw.rect(self.screen, (40, 46, 66), (10, H - 30, 180, 16), border_radius=8)
        fill = int(176 * self.energy / ENERGY["max"])
        if fill > 0:
            color = GREEN if self.energy >= ENERGY["max"] else YELLOW
            pygame.draw.rect(self.screen, color, (12, H - 28, fill, 12), border_radius=6)
        pygame.draw.rect(self.screen, GREY, (10, H - 30, 180, 16), 1, border_radius=8)
        hint = self.t("Q 清屏", "Q bomb") if self.energy >= ENERGY["max"] else self.t("能量", "Energy")
        self.text(self.screen, hint, 15, WHITE if self.energy >= ENERGY["max"] else GREY,
                  (198, H - 32))
        self.text(self.screen, self.t(f"火力 Lv.{p.firepower}", f"PWR Lv.{p.firepower}"),
                  15, ORANGE, (W - 10, H - 32), anchor="topright")

        if self.banner_timer > 0 and self.banner:
            alpha = min(255, self.banner_timer * 5)
            self.text(self.screen, self.banner, 40, WHITE, (W // 2, 190),
                      anchor="center", alpha=alpha)

    def draw_overlay(self, title, lines, title_color=WHITE, top=None):
        mask = pygame.Surface((W, H), pygame.SRCALPHA)
        mask.fill((0, 0, 0, 140))
        self.screen.blit(mask, (0, 0))
        base = H // 2 - 120 if top is None else top
        self.text(self.screen, title, 46, title_color, (W // 2, base), anchor="center")
        y = base + 74
        for s, size, color in lines:
            self.text(self.screen, s, size, color, (W // 2, y), anchor="center")
            y += size + 20

    def draw_start(self):
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 70))
        self.screen.blit(shade, (0, 0))
        self.screen.blit(self.menu_ship, self.menu_ship.get_rect(center=(W // 2, 46)))
        self.text(self.screen, self.t("飞机大战", "PLANE WAR"), 48, (120, 200, 255), (W // 2, 112), anchor="center")

        mode_label = self.t("鼠标", "Mouse") if self.control_mode == 1 else self.t("键盘", "Keyboard")
        auto_label = self.t("开", "ON") if self.auto_play else self.t("关", "OFF")
        controls = [
            self.t("方向键 / WASD 移动    Shift 低速精准", "Arrows/WASD move    Shift focus"),
            self.t("空格 开火    Q 清屏大招", "Space fire    Q bomb"),
            self.t(f"P / Esc 暂停  M 操作：{mode_label}  T 自动：{auto_label}",
                   f"P/Esc pause  M control: {mode_label}  T auto: {auto_label}"),
        ]
        y = 168
        for line in controls:
            self.text(self.screen, line, 16, GREY, (W // 2, y), anchor="center")
            y += 24

        pygame.draw.rect(self.screen, (18, 22, 40), (138, 252, 204, 86), border_radius=12)
        pygame.draw.rect(self.screen, (48, 58, 88), (138, 252, 204, 86), 1, border_radius=12)
        self.text(self.screen, self.t("关卡", "STAGE"), 15, GREY, (W // 2, 266), anchor="center")
        self.text(self.screen, f"{self.selected_stage} / {TOTAL_STAGES}", 30, LIGHT_BLUE,
                  (W // 2, 298), anchor="center")
        self.text(self.screen, self.t("← → 选择已解锁关卡", "← → select unlocked stage"),
                  13, GREY, (W // 2, 324), anchor="center")

        pygame.draw.rect(self.screen, (18, 22, 40), (138, 352, 204, 86), border_radius=12)
        pygame.draw.rect(self.screen, (48, 58, 88), (138, 352, 204, 86), 1, border_radius=12)
        self.text(self.screen, self.t("最高分", "BEST"), 15, GREY, (W // 2, 366), anchor="center")
        self.text(self.screen, str(self.high), 30, YELLOW, (W // 2, 396), anchor="center")
        self.text(self.screen, self.t(f"已解锁 1 - {self.unlocked} 关",
                                      f"Unlocked 1 - {self.unlocked}"), 13, GREY, (W // 2, 422), anchor="center")

        if (pygame.time.get_ticks() // 480) % 2 == 0:
            self.text(self.screen, self.t("按 回车 开始游戏", "Press ENTER to start"),
                      26, WHITE, (W // 2, 486), anchor="center")
        self.text(self.screen, self.t("道具：回血舱  充能闪电  武器模块",
                                      "Items: heal / energy / power"), 14, (150, 160, 190),
                  (W // 2, 536), anchor="center")
        self.text(self.screen, self.t("护盾  僚机舱；每关末尾 BOSS，共 5 关",
                                      "shield / drone; 5 stages, boss at the end"), 14, (150, 160, 190),
                  (W // 2, 560), anchor="center")
        self.text(self.screen, self.t("Esc 退出", "ESC to quit"), 16, GREY, (W // 2, 606), anchor="center")

    def draw(self):
        self.screen.blit(self.current_background(), (0, 0))
        for s in self.stars:
            s.draw(self.screen)
        for pt in self.particles:
            pt.draw(self.screen)

        if self.state == self.PLAY:
            self.draw_play()
        elif self.state == self.PAUSE:
            self.draw_play()
            mode_label = self.t("鼠标", "Mouse") if self.control_mode == 1 else self.t("键盘", "Keyboard")
            auto_label = self.t("开", "ON") if self.auto_play else self.t("关", "OFF")
            self.draw_overlay(
                self.t("暂停", "PAUSED"),
                [
                    (self.t(f"得分：{self.score}", f"Score: {self.score}"), 24, WHITE),
                    (self.t(f"M 切换操作：当前 {mode_label}", f"M control: {mode_label}"), 18, LIGHT_BLUE),
                    (self.t(f"T 自动游玩：{auto_label}", f"T auto play: {auto_label}"), 18, CYAN),
                    (self.t("P / 回车 继续", "P / ENTER resume"), 20, GREY),
                    (self.t("Esc 返回主菜单", "ESC back to menu"), 20, GREY),
                ],
                title_color=LIGHT_BLUE,
            )
        elif self.state == self.START:
            self.draw_start()
        elif self.state == self.STAGE_CLEAR:
            self.draw_overlay(
                self.t(f"第 {self.stage} 关完成", f"STAGE {self.stage} CLEAR"),
                [
                    (self.t(f"通关奖励：+{self.stage_clear_bonus}",
                            f"Clear bonus: +{self.stage_clear_bonus}"), 24, YELLOW),
                    (self.t(f"当前得分：{self.score}", f"Score: {self.score}"), 26, WHITE),
                    (self.t("按 回车 进入下一关", "ENTER for next stage"), 22, GREY),
                ],
                title_color=GREEN,
            )
        elif self.state == self.VICTORY:
            self.draw_overlay(
                self.t("全部通关！", "VICTORY"),
                [
                    (self.t(f"最终得分：{self.score}", f"Final score: {self.score}"), 28, WHITE),
                    (self.t(f"最高分：{self.high}", f"Best: {self.high}"), 24, YELLOW),
                    (self.t("按 回车 返回主菜单", "ENTER back to menu"), 20, GREY),
                ],
                title_color=GREEN,
            )
        else:
            self.draw_overlay(
                self.t("游戏结束", "GAME OVER"),
                [
                    (self.t(f"本次得分：{self.score}", f"Score: {self.score}"), 28, WHITE),
                    (self.t(f"最高分：{self.high}", f"Best: {self.high}"), 22, YELLOW),
                    (self.t(f"到达第 {self.stage} 关", f"Reached stage {self.stage}"), 20, LIGHT_BLUE),
                    (self.t("按 回车 返回主菜单", "ENTER back to menu"), 20, GREY),
                ],
                title_color=RED,
            )

    def run(self):
        running = True
        while running:
            self.clock.tick(B.FPS)
            running = self.handle_events()
            if self.state == self.PLAY:
                self.update_play()
            elif self.state != self.PAUSE:
                self.update_idle()
            self.draw()
            pygame.display.flip()
        pygame.quit()


if __name__ == "__main__":
    PlaneWar().run()
