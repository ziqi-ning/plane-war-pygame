# -*- coding: utf-8 -*-
"""游戏实体：背景、粒子、玩家、子弹、敌机、BOSS、道具。"""

import math
import os
import random

import pygame

from balance import (
    BOSS,
    DRONE,
    ENEMY_SPECS,
    FIRE,
    PALETTE,
    PLAYER,
    POWERUPS,
    SCREEN_H,
    SCREEN_W,
    STAGE_SCALING,
    boss_attack_interval,
    boss_enraged,
    boss_hp,
    boss_pattern_sequence,
    boss_profile,
    boss_score,
    enemy_fire_chance,
    enemy_hp,
    enemy_score,
    enemy_speed,
)

BLACK = PALETTE["black"]
BLUE = PALETTE["blue"]
LIGHT_BLUE = PALETTE["light_blue"]
RED = PALETTE["red"]
YELLOW = PALETTE["yellow"]
WHITE = PALETTE["white"]
GREEN = PALETTE["green"]
GREY = PALETTE["grey"]
ORANGE = PALETTE["orange"]
PURPLE = PALETTE["purple"]
CYAN = PALETTE["cyan"]

ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_SPRITE_CACHE = {}


def load_sprite(name):
    if name not in _SPRITE_CACHE:
        path = os.path.join(ASSET_DIR, name)
        _SPRITE_CACHE[name] = pygame.image.load(path).convert_alpha()
    return _SPRITE_CACHE[name]


def load_background(name):
    key = "bg:" + name
    if key not in _SPRITE_CACHE:
        path = os.path.join(ASSET_DIR, name)
        _SPRITE_CACHE[key] = pygame.image.load(path).convert()
    return _SPRITE_CACHE[key]


def white_silhouette(image):
    key = ("silhouette", id(image))
    if key not in _SPRITE_CACHE:
        mask = pygame.mask.from_surface(image)
        surf = mask.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))
        _SPRITE_CACHE[key] = surf.convert_alpha()
    return _SPRITE_CACHE[key]


class Star:
    """背景滚动星空（两层视差）。"""

    def __init__(self):
        self.reset(anywhere=True)

    def reset(self, anywhere=False):
        self.x = random.uniform(0, SCREEN_W)
        self.y = random.uniform(0, SCREEN_H) if anywhere else -2
        self.size = random.choice([1, 1, 2, 2, 3])
        self.speed = self.size * 1.1 + random.uniform(0.2, 1.2)
        self.color = random.choice([(80, 100, 150), (140, 160, 205), (215, 225, 245)])

    def update(self):
        self.y += self.speed
        if self.y > SCREEN_H + 2:
            self.reset()

    def draw(self, surf):
        pygame.draw.rect(surf, self.color, (int(self.x), int(self.y), self.size, self.size))


class Particle:
    """爆炸碎片粒子。"""

    def __init__(self, x, y, color, amount=1):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3.4, 3.4)
        self.vy = random.uniform(-3.4, 3.4)
        self.life = random.randint(16, 34)
        self.max_life = self.life
        self.size = random.randint(1, 3)
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.96
        self.vy = self.vy * 0.96 + 0.06
        self.life -= 1
        return self.life > 0

    def draw(self, surf):
        k = max(0.0, self.life / self.max_life)
        c = (int(self.color[0] * k + 30 * (1 - k)),
             int(self.color[1] * k + 20 * (1 - k)),
             int(self.color[2] * k + 20 * (1 - k)))
        pygame.draw.circle(surf, c, (int(self.x), int(self.y)), self.size)


class Player(pygame.sprite.Sprite):
    """玩家飞机：3 条命起步，受击掉命降火力，护盾期间无敌。"""

    def __init__(self):
        super().__init__()
        self.images = [
            load_sprite("player_full.png"),
            load_sprite("player_slight.png"),
            load_sprite("player_damaged.png"),
            load_sprite("player_very.png"),
        ]
        self.image = self.images[0]
        self.rect = self.image.get_rect(center=(SCREEN_W // 2, SCREEN_H - 110))
        self.lives = PLAYER["start_lives"]
        self.invincible = 0
        self.shield = 0
        self.firepower = 1
        self.speed = PLAYER["speed"]
        self.visible = True
        self.focused = False

    def _current_image(self):
        if self.lives >= 4:
            return self.images[0]
        if self.lives == 3:
            return self.images[1]
        if self.lives == 2:
            return self.images[2]
        return self.images[3]

    @property
    def hitbox(self):
        """略小于外观的判定框，按住 Shift 时进一步缩小。"""
        shrink = PLAYER["focus_hitbox_shrink"] if self.focused else PLAYER["hitbox_shrink"]
        return self.rect.inflate(*shrink)

    def update(self, focused=False):
        self.focused = focused
        if self.invincible > 0:
            self.invincible -= 1
            self.visible = (self.invincible // 6) % 2 == 0 or self.shield > 0
        else:
            self.visible = True
        if self.shield > 0:
            self.shield -= 1

    def apply_damage(self):
        """返回 True 表示这次真的掉命了。"""
        if self.invincible > 0 or self.shield > 0:
            return False
        self.lives -= 1
        self.invincible = PLAYER["invincible_frames"]
        self.firepower = max(1, self.firepower - 1)
        return True

    def heal(self):
        if self.lives < PLAYER["max_lives"]:
            self.lives += 1
            return True
        return False

    def add_power(self):
        if self.firepower < FIRE["max_power"]:
            self.firepower += 1
            return True
        return False

    def draw(self, surf, focused=False):
        if self.visible:
            surf.blit(self._current_image(), self.rect)
        if self.shield > 0:
            pygame.draw.circle(surf, CYAN, self.rect.center, 36, 2)
        if focused:
            pygame.draw.circle(surf, CYAN, self.hitbox.center, 3)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos, vx=0.0, vy=-10.0, color=None):
        super().__init__()
        self.image = load_sprite("bullet_drone.png" if color == CYAN else "bullet_player.png")
        self.rect = self.image.get_rect(midbottom=pos)
        self.vx = vx
        self.vy = vy
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        if (self.rect.bottom < 0 or self.rect.top > SCREEN_H
                or self.rect.right < 0 or self.rect.left > SCREEN_W):
            self.kill()


class EnemyBullet(pygame.sprite.Sprite):
    _ASSETS = {
        "straight": "bullet_enemy.png",
        "wave": "bullet_wave.png",
        "homing": "bullet_homing.png",
        "split": "bullet_split.png",
        "accelerate": "bullet_accelerate.png",
        "mine": "bullet_mine.png",
        "bounce": "bullet_bounce.png",
        "curve": "bullet_curve.png",
        "laser": "bullet_laser_warn.png",
    }

    def __init__(self, pos, vx=0.0, vy=4.5, effect="straight", turn=1):
        super().__init__()
        self.effect = effect if effect in self._ASSETS else "straight"
        self.image = load_sprite(self._ASSETS[self.effect])
        self.rect = self.image.get_rect(center=pos)
        self.vx = vx
        self.vy = vy
        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.age = 0
        self.turn = turn
        self.split_at = 50 if self.effect == "split" else 0
        self.split_done = False
        self.bounces = 0
        self.laser_warn_frames = 45
        self.laser_active_frames = 18
        self.laser_active_image = load_sprite("bullet_laser.png") if self.effect == "laser" else None

    def is_dangerous(self):
        if self.effect == "laser":
            return self.laser_warn_frames <= self.age < (
                self.laser_warn_frames + self.laser_active_frames)
        return True

    def update(self, target_pos=None, bullets=None):
        self.age += 1
        if self.effect == "laser":
            if self.age == self.laser_warn_frames:
                center = self.rect.center
                self.image = self.laser_active_image
                self.rect = self.image.get_rect(center=center)
                self.x = float(self.rect.x)
                self.y = float(self.rect.y)
            if self.age >= self.laser_warn_frames + self.laser_active_frames:
                self.kill()
            return
        if self.effect == "wave":
            length = math.hypot(self.vx, self.vy) or 1.0
            perp_x, perp_y = -self.vy / length, self.vx / length
            wobble = math.cos(self.age * 0.22) * 1.9
            self.x += self.vx + perp_x * wobble
            self.y += self.vy + perp_y * wobble
        elif self.effect == "homing":
            if target_pos is not None and self.age <= 180:
                tx, ty = target_pos
                desired = math.atan2(ty - self.y, tx - self.x)
                current = math.atan2(self.vy, self.vx)
                delta = (desired - current + math.pi) % math.tau - math.pi
                turn = max(-0.028, min(0.028, delta))
                angle = current + turn
                speed = math.hypot(self.vx, self.vy)
                self.vx = math.cos(angle) * speed
                self.vy = math.sin(angle) * speed
            self.x += self.vx
            self.y += self.vy
        elif self.effect == "accelerate":
            self.vx *= 1.012
            self.vy *= 1.012
            self.x += self.vx
            self.y += self.vy
        elif self.effect == "split":
            if self.age >= self.split_at and not self.split_done:
                self.split_done = True
                if bullets is not None:
                    speed = math.hypot(self.vx, self.vy) or 3.0
                    base = math.atan2(self.vy, self.vx)
                    for delta in (-0.45, 0.0, 0.45):
                        angle = base + delta
                        bullets.add(EnemyBullet(
                            self.rect.center,
                            vx=math.cos(angle) * speed,
                            vy=math.sin(angle) * speed,
                        ))
                self.kill()
                return
            self.x += self.vx
            self.y += self.vy
        elif self.effect == "mine":
            if self.age == 60:
                self.vx = 0.0
                self.vy = 0.0
            if self.age >= 90 and not self.split_done:
                self.split_done = True
                if bullets is not None:
                    for i in range(8):
                        angle = math.tau * i / 8
                        bullets.add(EnemyBullet(
                            self.rect.center,
                            vx=math.sin(angle) * 2.8,
                            vy=math.cos(angle) * 2.8,
                        ))
                self.kill()
                return
            self.x += self.vx
            self.y += self.vy
        elif self.effect == "bounce":
            self.x += self.vx
            self.y += self.vy
            self.rect.x = int(self.x)
            self.rect.y = int(self.y)
            if (self.rect.left <= 0 and self.vx < 0) or (
                    self.rect.right >= SCREEN_W and self.vx > 0):
                self.vx = -self.vx
                self.bounces += 1
                if self.rect.left <= 0 and self.vx > 0:
                    self.x = 0.0
                elif self.rect.right >= SCREEN_W and self.vx < 0:
                    self.x = float(SCREEN_W - self.rect.width)
                if self.bounces >= 4:
                    self.kill()
                    return
        elif self.effect == "curve":
            angle = math.atan2(self.vy, self.vx) + self.turn * 0.012
            speed = math.hypot(self.vx, self.vy)
            self.vx = math.cos(angle) * speed
            self.vy = math.sin(angle) * speed
            self.x += self.vx
            self.y += self.vy
        else:
            self.x += self.vx
            self.y += self.vy
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        if (self.rect.top > SCREEN_H + 20 or self.rect.bottom < -20
                or self.rect.left > SCREEN_W + 20 or self.rect.right < -20):
            self.kill()


class Enemy(pygame.sprite.Sprite):
    """小怪：3 种体型，有血量、受击闪白和直线/波浪/横穿路径。"""

    _ASSETS = {
        "small": "enemy_small.png",
        "mid": "enemy_mid.png",
        "big": "enemy_big.png",
        "darter": "enemy_darter.png",
        "gunner": "enemy_gunner.png",
        "splitter": "enemy_splitter.png",
        "bomber": "enemy_bomber.png",
        "orbiter": "enemy_orbiter.png",
        "carrier": "enemy_carrier.png",
        "bouncer": "enemy_bouncer.png",
    }

    def __init__(self, kind, x, y, stage=1, path=None):
        super().__init__()
        spec = ENEMY_SPECS[kind]
        self.kind = kind
        self.stage = stage
        self.path = path or spec["pattern"]
        self.fire_pattern = spec.get("fire_pattern")
        self.speed = enemy_speed(kind, stage)
        self.max_hp = enemy_hp(kind, stage)
        self.hp = self.max_hp
        self.score = enemy_score(kind, stage)
        self.fire_chance = enemy_fire_chance(kind, stage)
        self.flash = 0
        self.age = 0
        self.x = float(x)
        self.y = float(y)
        self.base_x = float(x)
        self.hover_y = float(random.randint(120, 230))
        self.hover_center = float(min(max(x, 80), SCREEN_W - 80))
        self.hover_phase = random.uniform(0, math.tau)
        self.orbit_cx = float(min(max(x, 110), SCREEN_W - 110))
        self.orbit_cy = float(random.randint(195, 225))
        self.orbit_radius = 75.0
        self.orbit_angle = -math.pi / 2
        self.orbit_active = False
        self.normal_image = self._build_image(kind, white=False)
        self.flash_image = self._build_image(kind, white=True)
        self.image = self.normal_image
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))

    @classmethod
    def _build_image(cls, kind, white):
        image = load_sprite(cls._ASSETS[kind])
        return white_silhouette(image) if white else image

    def hit(self, damage):
        self.hp -= damage
        self.flash = 4
        return self.hp <= 0

    def velocity(self):
        if self.path == "straight":
            return 0.0, self.speed
        if self.path == "sine":
            return math.cos(self.age * 0.06) * 2.76, self.speed * 0.85
        if self.path == "sweep_right":
            return self.speed * 1.9, self.speed * 0.25
        if self.path == "sweep_left":
            return -self.speed * 1.9, self.speed * 0.25
        if self.path == "zigzag":
            return math.cos(self.age * 0.16) * 10.24, self.speed * 0.9
        if self.path == "hover":
            if self.y < self.hover_y:
                return 0.0, self.speed
            return (
                -math.sin(self.age * 0.035 + self.hover_phase) * 3.15,
                math.cos(self.age * 0.07) * 0.56,
            )
        if self.path == "orbit":
            if not self.orbit_active:
                return 0.0, self.speed
            omega = self.speed / self.orbit_radius
            return (
                -math.sin(self.orbit_angle) * omega * self.orbit_radius,
                math.cos(self.orbit_angle) * omega * self.orbit_radius,
            )
        return 0.0, self.speed

    def _fire(self, bullets, target_pos=None):
        bx, by = self.rect.midbottom
        if self.fire_pattern == "spread":
            for vx in (-1.4, 0.0, 1.4):
                bullets.add(EnemyBullet((bx, by), vx=vx, vy=4.0))
        elif self.fire_pattern == "aimed" and target_pos is not None:
            dx = target_pos[0] - bx
            dy = target_pos[1] - by
            length = math.hypot(dx, dy) or 1.0
            speed = 4.0
            bullets.add(EnemyBullet((bx, by), vx=dx / length * speed, vy=dy / length * speed))
        elif self.fire_pattern == "split":
            bullets.add(EnemyBullet((bx, by), vx=0.0, vy=2.6, effect="split"))
        elif self.fire_pattern == "mine":
            bullets.add(EnemyBullet((bx, by), vx=0.0, vy=1.8, effect="mine"))
        elif self.fire_pattern == "ring":
            for i in range(8):
                angle = math.tau * i / 8
                bullets.add(EnemyBullet(
                    (bx, by), vx=math.sin(angle) * 2.8, vy=math.cos(angle) * 2.8))
        elif self.fire_pattern == "bounce":
            for vx in (-1.2, 1.2):
                bullets.add(EnemyBullet((bx, by), vx=vx, vy=3.2, effect="bounce"))
        else:
            bullets.add(EnemyBullet((bx, by), vx=0.0, vy=4.5))

    def update(self, bullets=None, target_pos=None):
        self.age += 1
        if self.flash > 0:
            self.flash -= 1
            self.image = self.flash_image if self.flash > 0 else self.normal_image

        if self.path == "straight":
            self.y += self.speed
        elif self.path == "sine":
            self.y += self.speed * 0.85
            self.x = self.base_x + math.sin(self.age * 0.06) * 46
        elif self.path == "sweep_right":
            self.x += self.speed * 1.9
            self.y += self.speed * 0.25
        elif self.path == "sweep_left":
            self.x -= self.speed * 1.9
            self.y += self.speed * 0.25
        elif self.path == "zigzag":
            self.y += self.speed * 0.9
            self.x = self.base_x + math.sin(self.age * 0.16) * 64
            self.x = max(30, min(SCREEN_W - 30, self.x))
        elif self.path == "dive":
            self.y += self.speed
            self.speed = min(self.speed + 0.06, 13.0)
        elif self.path == "hover":
            if self.y < self.hover_y:
                self.y += self.speed
            else:
                self.x = self.hover_center + math.sin(self.age * 0.035 + self.hover_phase) * 90
                self.x = max(50, min(SCREEN_W - 50, self.x))
                self.y = self.hover_y + math.sin(self.age * 0.07) * 8
        elif self.path == "orbit":
            if not self.orbit_active:
                self.y += self.speed
                if self.y >= self.orbit_cy - self.orbit_radius:
                    self.orbit_active = True
                    self.orbit_angle = -math.pi / 2
                    self.x = self.orbit_cx + math.cos(self.orbit_angle) * self.orbit_radius
                    self.y = self.orbit_cy + math.sin(self.orbit_angle) * self.orbit_radius
            else:
                self.orbit_angle += self.speed / self.orbit_radius
                self.x = self.orbit_cx + math.cos(self.orbit_angle) * self.orbit_radius
                self.y = self.orbit_cy + math.sin(self.orbit_angle) * self.orbit_radius

        self.rect.center = (int(self.x), int(self.y))

        on_screen = 0 < self.x < SCREEN_W and 0 < self.y < SCREEN_H - 90
        if self.fire_chance and bullets is not None and on_screen:
            if random.random() < self.fire_chance:
                self._fire(bullets, target_pos)

        if self.y > SCREEN_H + 70 or self.x < -90 or self.x > SCREEN_W + 90:
            self.kill()


class Boss(pygame.sprite.Sprite):
    """每关末尾的 BOSS：按关卡与狂暴阶段轮换多种弹幕技能。"""

    def __init__(self, stage):
        super().__init__()
        self.stage = stage
        self.profile = boss_profile(stage)
        self.size = self.profile["size"]
        self.target_y = self.profile["target_y"]
        self.max_hp = boss_hp(stage)
        self.hp = self.max_hp
        self.score = boss_score(stage)
        self.normal_image = self._build_image(white=False)
        self.flash_image = self._build_image(white=True)
        self.image = self.normal_image
        self.rect = self.image.get_rect(center=(SCREEN_W // 2, -self.size[1] // 2 - 10))
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        self.age = 0
        self.flash = 0
        self.attack_timer = 60
        self.attacks_fired = 0
        self.entered = False
        self.enrage_announced = False
        self.spiral_angle = 0.0
        self.trapezoid_step = 0

    @property
    def enraged(self):
        return boss_enraged(self.hp, self.max_hp)

    def _build_image(self, white):
        image = load_sprite(self.profile["asset"])
        return white_silhouette(image) if white else image

    def hit(self, damage):
        self.hp = max(0, self.hp - damage)
        self.flash = 4
        return self.hp <= 0

    def _fan(self, bullets):
        bx, by = self.rect.midbottom
        for angle in (-28, -14, 0, 14, 28):
            rad = math.radians(angle)
            bullets.add(EnemyBullet((bx, by), vx=math.sin(rad) * 4.0, vy=math.cos(rad) * 4.0))

    def _aimed(self, bullets, target_pos):
        if target_pos is None:
            self._fan(bullets)
            return
        bx, by = self.rect.midbottom
        base = math.atan2(target_pos[0] - bx, target_pos[1] - by)
        for delta in (-0.16, 0.0, 0.16):
            angle = base + delta
            bullets.add(EnemyBullet((bx, by), vx=math.sin(angle) * 4.6, vy=math.cos(angle) * 4.6))

    def _ring(self, bullets):
        bx, by = self.rect.midbottom
        count = BOSS["enrage_ring_count"]
        for i in range(count):
            angle = -math.radians(80) + math.radians(160) * i / (count - 1)
            bullets.add(EnemyBullet((bx, by), vx=math.sin(angle) * 3.6, vy=math.cos(angle) * 3.6))

    def _wave(self, bullets):
        bx, by = self.rect.midbottom
        for angle in (-28, -14, 0, 14, 28):
            rad = math.radians(angle)
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(rad) * 3.8, vy=math.cos(rad) * 3.8, effect="wave"))

    def _homing(self, bullets, target_pos):
        bx, by = self.rect.midbottom
        if target_pos is None:
            base = 0.0
        else:
            base = math.atan2(target_pos[0] - bx, target_pos[1] - by)
        for delta in (-0.35, 0.0, 0.35):
            angle = base + delta
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(angle) * 2.7, vy=math.cos(angle) * 2.7, effect="homing"))

    def _split(self, bullets, target_pos):
        bx, by = self.rect.midbottom
        if target_pos is None:
            base = 0.0
        else:
            base = math.atan2(target_pos[0] - bx, target_pos[1] - by)
        for delta in (-0.25, 0.25):
            angle = base + delta
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(angle) * 2.7, vy=math.cos(angle) * 2.7, effect="split"))

    def _spiral(self, bullets):
        bx, by = self.rect.midbottom
        sweep = math.sin(self.spiral_angle) * 1.15
        for i in range(5):
            angle = sweep + (i - 2) * 0.16
            bullets.add(EnemyBullet((bx, by), vx=math.sin(angle) * 3.5, vy=math.cos(angle) * 3.5))
        self.spiral_angle += 0.5

    def _rush(self, bullets):
        bx, by = self.rect.midbottom
        for angle in (-32, -16, 0, 16, 32):
            rad = math.radians(angle)
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(rad) * 2.0, vy=math.cos(rad) * 2.0, effect="accelerate"))

    def _bounce(self, bullets):
        bx, by = self.rect.midbottom
        for angle in (-28, -14, 0, 14, 28):
            rad = math.radians(angle)
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(rad) * 3.2, vy=math.cos(rad) * 3.2, effect="bounce"))

    def _mine(self, bullets, target_pos):
        bx, by = self.rect.midbottom
        if target_pos is None:
            base = 0.0
        else:
            base = math.atan2(target_pos[0] - bx, target_pos[1] - by)
        for delta in (-0.3, 0.3):
            angle = base + delta
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(angle) * 1.8, vy=math.cos(angle) * 1.8, effect="mine"))

    def _curve(self, bullets):
        bx, by = self.rect.midbottom
        for deg, turn in ((-60, 1), (-40, 1), (40, -1), (60, -1)):
            rad = math.radians(deg)
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(rad) * 2.8, vy=math.cos(rad) * 2.8,
                effect="curve", turn=turn))

    def _trapezoid(self, bullets):
        bx, by = self.rect.midbottom
        count = 1 + 2 * self.trapezoid_step
        for i in range(count):
            offset = (i - (count - 1) / 2) * 0.16
            bullets.add(EnemyBullet(
                (bx, by), vx=math.sin(offset) * 3.4, vy=math.cos(offset) * 3.4))
        self.trapezoid_step = (self.trapezoid_step + 1) % 4

    def _laser(self, bullets, target_pos):
        tx = target_pos[0] if target_pos is not None else SCREEN_W / 2
        tx = max(24, min(SCREEN_W - 24, tx))
        bullets.add(EnemyBullet(
            (tx, self.rect.bottom + 280), vx=0.0, vy=0.0, effect="laser"))

    def _summon(self, enemies):
        if enemies is None or len(enemies) >= 4:
            return
        for offset in (-70, 70):
            sx = max(40, min(SCREEN_W - 40, self.rect.centerx + offset))
            enemies.add(Enemy("darter", sx, self.rect.centery, self.stage, "zigzag"))

    def use_pattern(self, name, bullets, target_pos=None, enemies=None):
        if name == "fan":
            self._fan(bullets)
        elif name == "aimed":
            self._aimed(bullets, target_pos)
        elif name == "ring":
            self._ring(bullets)
        elif name == "wave":
            self._wave(bullets)
        elif name == "homing":
            self._homing(bullets, target_pos)
        elif name == "split":
            self._split(bullets, target_pos)
        elif name == "spiral":
            self._spiral(bullets)
        elif name == "rush":
            self._rush(bullets)
        elif name == "bounce":
            self._bounce(bullets)
        elif name == "mine":
            self._mine(bullets, target_pos)
        elif name == "curve":
            self._curve(bullets)
        elif name == "trapezoid":
            self._trapezoid(bullets)
        elif name == "laser":
            self._laser(bullets, target_pos)
        elif name == "summon":
            self._summon(enemies)

    def update(self, bullets, target_pos=None, enemies=None):
        self.age += 1
        if self.flash > 0:
            self.flash -= 1
            self.image = self.flash_image if self.flash > 0 else self.normal_image

        if not self.entered:
            self.y += 1.6
            if self.y >= self.target_y:
                self.y = self.target_y
                self.entered = True
        else:
            self.x = SCREEN_W / 2 + math.sin(self.age * self.profile["sway_speed"]) * self.profile["sway_amp"]
            self.y = self.target_y + math.sin(self.age * 0.04) * self.profile["bob"]
        self.rect.center = (int(self.x), int(self.y))

        if not self.entered or bullets is None:
            return
        if self.enraged and not self.enrage_announced:
            self.enrage_announced = True
            self.attack_timer = 1
        self.attack_timer -= 1
        if self.attack_timer <= 0:
            sequence = boss_pattern_sequence(self.stage, enraged=self.enraged)
            pattern = sequence[self.attacks_fired % len(sequence)]
            self.use_pattern(pattern, bullets, target_pos, enemies)
            self.attacks_fired += 1
            interval = boss_attack_interval(self.stage, enraged=self.enraged)
            jitter = random.randint(-8, 8) if self.enraged else random.randint(-6, 6)
            minimum = (BOSS["enrage_attack_min"] - 8) if self.enraged else (
                STAGE_SCALING["boss_attack_min"] - 6)
            self.attack_timer = max(minimum, interval + jitter)


class PowerBall(pygame.sprite.Sprite):
    """道具球：回血、升火力、充能、护盾、僚机。"""

    _ASSETS = {
        "heal": "powerup_heal.png",
        "power": "powerup_power.png",
        "energy": "powerup_energy.png",
        "shield": "powerup_shield.png",
        "drone": "powerup_drone.png",
    }

    def __init__(self, kind, center):
        super().__init__()
        if kind not in POWERUPS:
            kind = "energy"
        self.kind = kind
        self.base_image = load_sprite(self._ASSETS[kind])
        self.image = self.base_image
        self.x = float(center[0])
        self.base_x = float(center[0])
        self.y = float(center[1])
        self.rect = self.image.get_rect(center=(int(self.x), int(self.y)))
        self.age = random.randint(0, 60)
        self.sway_seed = random.uniform(0, math.tau)
        self.fall_speed = 1.9

    def update(self):
        self.age += 1
        self.y += self.fall_speed
        self.x = self.base_x + math.sin(self.age * 0.06 + self.sway_seed) * 22
        self.x = max(16, min(SCREEN_W - 16, self.x))
        self.rect.center = (int(self.x), int(self.y))
        if self.rect.top > SCREEN_H + 24:
            self.kill()


class Drone(pygame.sprite.Sprite):
    """僚机：跟随玩家并自动攻击最近的敌人，限时存在。"""

    def __init__(self, side, life=None):
        super().__init__()
        self.side = side
        self.life = DRONE["life_frames"] if life is None else life
        self.age = random.randint(0, 60)
        self.fire_timer = random.randint(0, DRONE["fire_interval"])
        self.image = load_sprite("drone.png")
        self.rect = self.image.get_rect()
        self.x = None
        self.y = None

    def update(self, player, targets, bullets):
        self.age += 1
        self.life -= 1
        if self.life <= 0:
            self.kill()
            return

        target_x = player.rect.centerx + self.side * DRONE["follow_offset_x"]
        target_y = player.rect.centery + DRONE["follow_offset_y"] + math.sin(self.age * 0.09) * 4
        if self.x is None:
            self.x, self.y = float(target_x), float(target_y)
        else:
            self.x += (target_x - self.x) * 0.18
            self.y += (target_y - self.y) * 0.18
        self.rect.center = (int(self.x), int(self.y))

        if self.fire_timer > 0:
            self.fire_timer -= 1
        if self.fire_timer == 0:
            self._fire(targets, bullets)
            self.fire_timer = DRONE["fire_interval"]

    def _fire(self, targets, bullets):
        if not targets:
            bullets.add(Bullet(self.rect.midtop, 0.0, -DRONE["bullet_speed"], color=CYAN))
            return
        sx, sy = self.rect.center
        tx, ty = min(targets, key=lambda p: (p[0] - sx) ** 2 + (p[1] - sy) ** 2)
        dx, dy = tx - sx, ty - sy
        length = math.hypot(dx, dy) or 1.0
        speed = DRONE["bullet_speed"]
        bullets.add(Bullet(self.rect.midtop, dx / length * speed, dy / length * speed, color=CYAN))

    def draw(self, surf):
        if self.life < 120 and (self.life // 6) % 2 == 0:
            return
        surf.blit(self.image, self.rect)
