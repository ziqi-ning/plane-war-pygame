# 飞机大战（Python + Pygame）

小组作业：在 VS Code 中运行的经典飞机大战。几何图形绘制，不需要任何图片素材。

## 特性

- 5 个关卡，每关多波敌机编队，关底 BOSS 战，通关后解锁后续关卡
- 3 种小怪（小 / 中 / 大）与 6 种编队（横排、V 字、斜线、集群、横穿、钳形）
- 4 种道具：回血、升火力、充能、护盾
- 能量清屏大招、三档火力、受击无敌帧、Shift 低速精准移动
- 暂停、选关、最高分与关卡进度自动存档
- 全局数值集中在 `balance.py`，50 个自动化测试，并提供 GitHub Actions 配置模板

## 环境与运行

1. 安装 Python 3.10+。
2. 安装依赖：

```bash
pip install -r requirements.txt
```

3. 运行游戏：

```bash
python plane_war.py
```

## 操作说明

| 操作 | 按键 |
| --- | --- |
| 移动飞机 | 方向键 或 `W A S D` |
| 低速精准移动（显示判定点） | 按住 `Shift` |
| 发射子弹 | 空格（可长按连发） |
| 清屏大招 | `Q`（能量满 100 时） |
| 暂停 / 继续 | `P` 或 `Esc` |
| 开始 / 继续 / 进入下一关 | 回车 |
| 主菜单选择已解锁关卡 | `←` `→` 或 `A` `D` |
| 退出游戏 | 窗口关闭，或主菜单按 `Esc` |

## 玩法规则

- 玩家初始 3 条命、1 级火力。撞到敌机或中弹掉 1 条命并降 1 级火力，随后获得 2 秒无敌闪烁。
- 火力分 3 级：单发、双发、三路带偏角射击。
- 击落敌机得分并累积能量：小怪 +3、中怪 +6、大怪 +12；能量满 100 按 `Q` 清屏。
- 每关有 `4 + (关卡 - 1)` 波敌机编队，清完场后 BOSS 出现。
- 击败 BOSS：获得 BOSS 分数与 `200 × 关卡` 通关奖励，回 1 条命、升 1 级火力，解锁下一关。
- 通关第 5 关后进入胜利界面。最高分与已解锁关卡保存在 `high_score.json`。

### 道具

| 道具 | 外观 | 效果 |
| --- | --- | --- |
| 回血 | 绿底白十字 | 生命 +1（上限 5） |
| 升火力 | 橙底白箭头 | 火力 +1（上限 3 级） |
| 充能 | 黄底白闪电 | 能量 +25 |
| 护盾 | 蓝底白圆环 | 6 秒无敌护盾 |

掉落概率：小怪 6%、中怪 15%、大怪 35%，随关卡略微提高；道具类型权重为回血 22 / 火力 30 / 充能 30 / 护盾 18。

### 关卡与数值

所有可调数值集中在 `balance.py`：

| 项目 | 第 1 关 | 第 5 关 |
| --- | --- | --- |
| 小怪 / 中怪 / 大怪血量 | 1 / 3 / 8 | 2 / 7 / 18 |
| 小怪 / 中怪 / 大怪分数 | 30 / 60 / 120 | 48 / 96 / 192 |
| 波数 | 4 | 8 |
| 每波间隔（帧，60 FPS） | 290 | 202 |
| BOSS 血量 | 70 | 290 |
| BOSS 分数 | 500 | 1500 |

## 测试

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

测试覆盖数值缩放、编队布局、存档兼容与原子写、玩家/敌机/BOSS 行为、关卡推进、道具效果与各界面绘制。Pygame 测试使用 dummy 显示驱动，无需真实窗口。

## 代码结构

| 文件 | 作用 |
| --- | --- |
| `balance.py` | 全局数值表与平衡纯函数：敌机、BOSS、关卡缩放、编队布局、掉落权重 |
| `save_manager.py` | 存档读写：容错合并默认值、原子写入，兼容旧版 `high_score.json` |
| `entities.py` | `Player`、`Bullet`、`EnemyBullet`、`Enemy`、`Boss`、`PowerBall`、`Particle`、`Star` |
| `plane_war.py` | `PlaneWar` 主循环、输入、关卡流程、碰撞、界面绘制 |
| `tests/` | 单元测试与无头 Pygame 测试 |
| `ci/github-actions.yml` | 可选 CI 模板：复制到 `.github/workflows/ci.yml` 并在带 `workflow` 权限的 token 下推送即可启用 |

## 任务点对应实现

| 任务点 | 对应实现 |
| --- | --- |
| 玩家操作 | `Player`、`PlaneWar.update_play`（移动、Shift 低速、射击、判定点）、`handle_events`（暂停、选关、大招） |
| 小怪系统 | `Enemy`（血量、闪白、直线/波浪/横穿路径、开火）；`balance.py` 的 `ENEMY_SPECS`、`formation_layout`、`choose_formation` |
| 全局数值 | `balance.py`（屏幕、玩家、火力、能量、敌机、道具、关卡缩放、编队权重） |
| 整体玩法规则 | `PlaneWar` 状态机、计分、生命、无敌帧、护盾、能量大招、命中与掉落处理 |
| 关卡流程 | `begin_stage`、`spawn_wave`、`spawn_boss`、`on_boss_killed`、`on_stage_clear`、`next_stage`、`unlocked_after_clear` |
| 数值平衡 | `STAGE_SCALING` 与 `enemy_hp`、`enemy_score`、`boss_hp`、`wave_interval` 等纯函数及对应测试 |
| 道具系统 | `PowerBall`、`POWERUPS`、`roll_powerup`、`power_drop_chance`、`PlaneWar.collect_power` |
| 全模块 | 四个模块的解耦 + `tests/` 回归测试 + 可选 CI 模板 |

## 开源项目借鉴与出处

实现前检索并对比了以下同类开源项目，仅借鉴设计思路并为本项目重新实现。详细许可声明见 `CREDITS.md`。

| 项目 | 许可 | 借鉴点 |
| --- | --- | --- |
| [LukeTsengTW/pygame_space_shooting_game](https://github.com/LukeTsengTW/pygame_space_shooting_game) | MIT | 关卡解锁规则、难度倍率、存档兼容合并与原子写入、全局配置集中、测试 + CI 结构 |
| [g-brrzzn/shootemup-Pygame](https://github.com/g-brrzzn/shootemup-Pygame) | AGPL-3.0 | 敌机编队管理器（V 字、横排、斜线、钳形、横穿）、道具摇摆运动、状态机与暂停界面思路 |
| [msaad1999/GREY](https://github.com/msaad1999/GREY--Python3-2D-Game) | MIT | 随进度加强敌机与玩家升级的节奏 |
| [Junieson/PlaneGame](https://github.com/Junieson/PlaneGame) | 未声明 | BOSS、血条、增益道具等玩法结构参考 |
