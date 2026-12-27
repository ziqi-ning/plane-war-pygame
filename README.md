# 飞机大战（Python + Pygame）

小组作业：在 VS Code 中运行的经典飞机大战。使用像素风太空飞船、关卡背景与发光弹幕贴图。

## 特性

- 5 个关卡，每关多波敌机编队，关底 BOSS 战（半血狂暴），通关后解锁后续关卡
- 10 种小怪（小 / 中 / 大 / 俯冲蜂群 / 悬停炮艇 / 分裂母机 / 投弹机 / 环绕炮台 / 运载母舰 / 弹跳炮艇）与 13 种编队
- 9 种敌方弹幕效果（直线、波动、追踪、分裂、加速、地雷、弹跳、弧线、激光预警）
- 3 种 BOSS 造型（第 1-2 关战列巡洋舰、第 3-4 关无畏舰、第 5 关霸主母舰）与 14 种 BOSS 技能
- 5 种道具：回血、升火力、充能、护盾、僚机
- 能量清屏大招、三档火力、受击无敌帧、Shift 低速精准移动、键盘 / 鼠标切换
- 自动游玩模式：按 `T` 或 `F2` 让 AI 自动走位、射击、放大招并连续闯关，适合挂机看它自测
- 暂停、选关、最高分与关卡进度自动存档
- 5 套关卡星云背景与 1 套主菜单背景，玩家机按血量显示受损外观
- 全局数值集中在 `balance.py`，113 个自动化测试，并提供 GitHub Actions 配置模板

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
| 移动飞机 | 方向键 或 `W A S D`（键盘模式），或跟随鼠标（鼠标模式） |
| 低速精准移动（缩小判定框并显示判定点） | 键盘模式下按住 `Shift` |
| 发射子弹 | 空格（可长按连发） |
| 清屏大招 | `Q`（能量满 100 时） |
| 暂停 / 继续 | `P` 或 `Esc` |
| 开始 / 继续 / 进入下一关 | 回车 |
| 主菜单选择已解锁关卡 | `←` `→` 或 `A` `D` |
| 切换键盘 / 鼠标操作 | `M`（主菜单、游戏内、暂停时都可用，会写入存档并显示提示） |
| 切换自动游玩 | `T` 或 `F2`（任意界面可用，再按一次切回手动） |
| 退出游戏 | 窗口关闭，或主菜单按 `Esc` |

## 玩法规则

- 玩家初始 3 条命、1 级火力。撞到敌机或中弹掉 1 条命并降 1 级火力，随后获得 2 秒无敌闪烁。
- 按住 `Shift` 进入精准模式：移动速度降到 45%，判定框从 34×44 缩小到 26×36，并在中心显示青色判定点。
- 能量满 100 时按 `Q` 清屏大招；能量不足时按 `Q` 会提示 `能量不足`。
- 火力分 3 级：单发、双发、三路带偏角射击。
- 击落敌机得分并累积能量，不同小怪提供 3 到 14 点能量；能量满 100 按 `Q` 清屏。
- 每关有 `4 + (关卡 - 1)` 波敌机编队，清完场后 BOSS 出现。
- 击败 BOSS：获得 BOSS 分数与 `200 × 关卡` 通关奖励，回 1 条命、升 1 级火力，解锁下一关。
- BOSS 血量降到 50% 以下进入狂暴：弹出 `BOSS 狂暴！` 提示，攻击间隔缩短为 0.8 倍，弹幕序列切换为更密集的狂暴表，血条变金色。
- 通关第 5 关后进入胜利界面。最高分、已解锁关卡与操作方式保存在 `high_score.json`。

### 小怪与弹幕

| 小怪 | 行为 | 特点 |
| --- | --- | --- |
| 小怪（侦察机） | 直线快速下降 | 血量 1，无射击 |
| 中怪（护卫舰） | 波浪前进，单发直射 | 血量 3 |
| 大怪（重型支援舰） | 缓慢直线，三向散射 | 血量 8，掉率高 |
| 俯冲蜂群 | 蛇形或直线加速俯冲 | 不射击，靠走位躲开 |
| 悬停炮艇 | 飞到上半屏后左右横移 | 持续瞄准玩家射击 |
| 分裂母机 | 波浪前进 | 发射大型分裂弹 |
| 投弹机 | 缓慢直线 | 投放延时爆炸地雷 |
| 环绕炮台 | 下降到上半屏后绕圈飞行 | 周期性发射八向环形弹 |
| 运载母舰 | 大型慢速目标 | 被击毁时分裂出两架俯冲蜂群 |
| 弹跳炮艇 | 波浪前进 | 发射左右墙壁反弹弹 |

| 敌方弹幕 | 外观 | 效果 |
| --- | --- | --- |
| 直线弹 | 紫球 | 匀速直线飞行 |
| 波动弹 | 青球 | 一边前进一边左右摆动 |
| 追踪弹 | 红球 | 缓慢转向玩家，180 帧后停止追踪 |
| 分裂弹 | 大紫球 | 飞行 50 帧后分裂成三发直线弹 |
| 加速弹 | 橙红弹 | 越飞越快 |
| 地雷 | 橙黄大球 | 飞行 60 帧后停住，90 帧时爆出八向弹 |
| 弹跳弹 | 绿球 | 碰到左右边界反弹，反弹 4 次后消失 |
| 弧线弹 | 金球 | 持续向一侧弯曲飞行 |
| 激光柱 | 红色警示线 | 45 帧预警后变成 18 帧粗激光，只有预警结束才会伤人 |

### BOSS 造型与技能

- 第 1-2 关是红色战列巡洋舰，第 3-4 关是紫色无畏舰，第 5 关是绿色霸主母舰，体型、悬浮高度与横向摆动幅度各不相同。
- 14 种技能：`fan` 扇形 5 发、`aimed` 三连瞄准弹、`ring` 10 发宽弧、`wave` 波动弹扇、`homing` 追踪弹三连、`split` 双分裂球、`spiral` 左右扫射扇、`rush` 加速弹五连、`bounce` 弹跳弹扇、`mine` 延时地雷、`curve` 弧线弹、`trapezoid` 逐次展开的 1/3/5/7 发叠宽弹幕、`laser` 瞄准玩家的竖直激光柱、`summon` 召唤两架俯冲蜂群。
- 技能按关卡与普通/狂暴阶段轮换：第 1 关普通 4 种，第 5 关狂暴 12 种；半血狂暴后切换更密集的技能表并缩短攻击间隔。

### 道具

| 道具 | 外观 | 效果 |
| --- | --- | --- |
| 回血 | 紫金补给舱 | 生命 +1（上限 5） |
| 升火力 | 红白武器模块 | 火力 +1（上限 3 级） |
| 充能 | 黄色闪电 | 能量 +25 |
| 护盾 | 青色能量盾 | 6 秒无敌护盾 |
| 僚机 | 蓝青自动炮舱 | 召唤或刷新僚机，最多 2 架，持续 20 秒，自动索敌开火 |

掉落概率：小怪 6%、中怪 15%、大怪 35%、俯冲蜂群 5%、悬停炮艇 20%、分裂母机 22%、投弹机 25%、环绕炮台 22%、运载母舰 40%、弹跳炮艇 18%，随关卡略微提高；道具类型权重为回血 20 / 火力 26 / 充能 28 / 护盾 16 / 僚机 10。另有保底机制：每关累计 10 次未掉落击杀必定掉落一次，并且每关第一次保底掉落必为僚机，保证每关开头就能体验到僚机。

### 自动游玩

按 `T` 或 `F2` 开关自动游玩：

- AI 每帧模拟未来 11 帧的移动轨迹，躲开敌弹、敌机和 BOSS，优先站到最近敌人或 BOSS 下方输出，并顺路捡道具。
- 自动连发；能量满时会在 BOSS 出现或弹幕/敌机较多时放清屏大招。
- 主菜单等待约 0.7 秒后自动开始当前最高已解锁关卡；过关自动进入下一关；失败自动重试本关；五关通关后从第 1 关循环。
- 游戏画面顶部显示 `自动游玩中`；再次按 `T` 可随时手动接管，按 `P` / `Esc` 可暂停。
- 决策逻辑在 `autopilot.py`，不依赖 Pygame，可单独测试；无头模拟下多数种子约 4 分半自动通关全部 5 关并循环下一轮。

### 关卡与数值

所有可调数值集中在 `balance.py`：

| 项目 | 第 1 关 | 第 5 关 |
| --- | --- | --- |
| 小怪 / 中怪 / 大怪血量 | 1 / 3 / 8 | 2 / 7 / 18 |
| 小怪 / 中怪 / 大怪分数 | 30 / 60 / 120 | 48 / 96 / 192 |
| 波数 | 4 | 8 |
| 每波间隔（帧，60 FPS） | 290 | 202 |
| BOSS 血量 | 70 | 250 |
| BOSS 分数 | 500 | 1500 |

## 测试

```bash
pip install -r requirements-dev.txt
python -m pytest -q
```

测试覆盖数值缩放、13 种编队布局、10 种小怪路径与开火模式、9 种敌方弹幕效果、14 种 BOSS 技能与关卡技能表、3 种 BOSS 造型、母舰分裂小怪、存档兼容与原子写、贴图文件尺寸与受击白闪、玩家/敌机/BOSS 行为、Shift 减速与判定框缩小、空格射击与冷却、Q 大招能量门槛、BOSS 狂暴提示、僚机与保底掉落、游戏内切换鼠标操作、自动游玩 AI 躲弹/对准/大招决策与自动闯关流程、关卡推进、道具效果与各界面绘制。Pygame 测试使用 dummy 显示驱动，无需真实窗口。`pytest.ini` 已把测试范围限定在 `tests/`，不会收集 `references/` 里的第三方测试。

## 代码结构

| 文件 | 作用 |
| --- | --- |
| `balance.py` | 全局数值表与平衡纯函数：10 种小怪、3 种 BOSS 档案与技能表、关卡缩放、13 种编队布局、掉落权重 |
| `save_manager.py` | 存档读写：容错合并默认值、原子写入，兼容旧版 `high_score.json` |
| `entities.py` | `Player`、`Bullet`、`EnemyBullet`、`Enemy`、`Boss`、`PowerBall`、`Drone`、`Particle`、`Star` |
| `autopilot.py` | 自动游玩 AI：轨迹评估走位、自动开火、大招决策，纯 Python 无 Pygame 依赖 |
| `plane_war.py` | `PlaneWar` 主循环、输入、关卡流程、碰撞、自动游玩状态切换、界面绘制 |
| `tests/` | 单元测试与无头 Pygame 测试 |
| `assets/` | 飞船、敌机、BOSS、道具、子弹贴图与关卡背景 |
| `tools/` | 素材构建脚本：从参考仓库缩放转存 CC0 贴图并裁剪背景 |
| `references/` | 本地克隆的参考开源项目，已加入 `.gitignore`，不会提交 |
| `ci/github-actions.yml` | 可选 CI 模板：复制到 `.github/workflows/ci.yml` 并在带 `workflow` 权限的 token 下推送即可启用 |

## 任务点对应实现

| 任务点 | 对应实现 |
| --- | --- |
| 玩家操作 | `Player`、`PlaneWar.update_play`（键盘 / 鼠标移动、Shift 低速、射击、判定点）、`handle_events`（暂停、选关、大招、操作方式切换） |
| 小怪系统 | `Enemy`（10 种小怪、血量、闪白、直线/波浪/横穿/蛇形/悬停/俯冲/环绕路径、瞄准/分裂/地雷/环形/弹跳开火）；`balance.py` 的 `ENEMY_SPECS`、`formation_layout`、`choose_formation` |
| 弹幕与 BOSS 技能 | `EnemyBullet`（直线/波动/追踪/分裂/加速/地雷/弹跳/弧线/激光）；`Boss`（3 种造型、14 种技能 + 按关卡与狂暴阶段轮换的技能表） |
| 全局数值 | `balance.py`（屏幕、玩家、火力、能量、僚机、敌机、道具、BOSS 狂暴、关卡缩放、编队权重） |
| 整体玩法规则 | `PlaneWar` 状态机、计分、生命、无敌帧、护盾、能量大招、命中与掉落处理 |
| 关卡流程 | `begin_stage`、`spawn_wave`、`spawn_boss`、`Boss` 狂暴阶段、`on_boss_killed`、`on_stage_clear`、`next_stage`、`unlocked_after_clear` |
| 数值平衡 | `STAGE_SCALING`、`BOSS`、`BOSS_PATTERNS`、`BOSS_PROFILES`、`BOSS_STAGES`、`DRONE` 与 `enemy_hp`、`enemy_score`、`boss_hp`、`boss_attack_interval`、`boss_pattern_sequence`、`boss_profile`、`wave_interval` 等纯函数及对应测试 |
| 道具系统 | `PowerBall`、`Drone`、`POWERUPS`、`roll_powerup`、`power_drop_chance`、`PlaneWar.collect_power`、`PlaneWar.add_drone` |
| 自动测试 / 演示 | `autopilot.py`、`PlaneWar.toggle_auto`、`auto_decision`、`update_idle` 自动开始/切关/重试/循环 |
| 全模块 | `balance.py`、`save_manager.py`、`entities.py`、`autopilot.py`、`plane_war.py` 解耦 + `tests/` 回归测试 + 可选 CI 模板 |

## 开源项目借鉴与出处

实现前检索并对比了以下同类开源项目，借鉴设计思路，并按各自许可复用素材。详细许可声明见 `CREDITS.md`。九个仓库已浅克隆到 `references/` 目录方便本地对照（不提交到仓库）。

| 项目 | 许可 | 借鉴点 |
| --- | --- | --- |
| [LukeTsengTW/pygame_space_shooting_game](https://github.com/LukeTsengTW/pygame_space_shooting_game) | MIT（代码）/ CC0（飞船与道具素材） | 关卡解锁规则、难度倍率、存档兼容合并与原子写入、全局配置集中、键盘/鼠标控制模式、哨戒炮思路、测试 + CI 结构；复用 Foozle CC0 飞船、敌机、BOSS 与道具贴图，以及关卡星云背景裁剪 |
| [g-brrzzn/shootemup-Pygame](https://github.com/g-brrzzn/shootemup-Pygame) | AGPL-3.0 | 敌机编队管理器（V 字、横排、斜线、钳形、横穿）、道具摇摆运动、状态机与暂停界面、BOSS 多弹幕模式、追踪无人机思路 |
| [msaad1999/GREY--Python3-2D-Game](https://github.com/msaad1999/GREY--Python3-2D-Game) | MIT | 随进度加强敌机与玩家升级的节奏 |
| [Junieson/PlaneGame](https://github.com/Junieson/PlaneGame) | 未声明 | BOSS、血条、增益道具等玩法结构参考 |
| [mattgriffi/bullet-hell-shooter](https://github.com/mattgriffi/bullet-hell-shooter) | 未声明 | 多阶段 BOSS、螺旋弹、爆炸/分裂弹、追踪弹与随机环形弹思路 |
| [PneuC/Keiki](https://github.com/PneuC/Keiki) | 未声明 | 梯形渐宽弹幕（Trapezoid）、旋转连发与激光预警思路 |
| [horstjens/stargame](https://github.com/horstjens/stargame) | GPL-3.0 | 墙壁反弹子弹、多种 BOSS 与激光/护盾思路 |
| [mynameis7/Pyvious](https://github.com/mynameis7/Pyvious) | 未声明 | 敌机路径与波次模式（Turret/Chaser/EnemyPattern）思路 |
| [vvendigo/Depths-of-Mars](https://github.com/vvendigo/Depths-of-Mars) | 未声明 | 垂直卷轴关卡的节奏与敌人配置思路 |
