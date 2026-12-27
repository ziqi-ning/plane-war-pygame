# 致谢与许可

本项目为小组作业，玩法与结构参考了以下开源项目。代码逻辑按本项目风格重新实现，未直接复制第三方源码文件；部分视觉素材按其许可复用，来源如下。

## 视觉素材

- **飞船、敌机、BOSS、道具贴图**：来自 Foozle 的 CC0 素材包，经 `LukeTsengTW/pygame_space_shooting_game` 仓库整理：
  - Void Main Ship: https://foozlecc.itch.io/void-main-ship
  - Void Fleet Pack 1 / 2 / 3: https://foozlecc.itch.io/void-fleet-pack-1 、https://foozlecc.itch.io/void-fleet-pack-2 、https://foozlecc.itch.io/void-fleet-pack-3
  - Void Pickups Pack: https://foozlecc.itch.io/void-pickups-pack
  - 许可：CC0 1.0（https://creativecommons.org/publicdomain/zero/1.0/）
- **关卡与主菜单背景**：来自 `LukeTsengTW/pygame_space_shooting_game` 的 `img/background/`，该仓库标注为 ChatGPT Image Generation 生成；本项目通过 `tools/process_backgrounds.py` 裁剪缩放为 480×700。
- **充能图标与敌方子弹**：由 `tools/build_assets.py` 程序化绘制，随项目一并提供。

## LukeTsengTW/pygame_space_shooting_game

- 仓库：https://github.com/LukeTsengTW/pygame_space_shooting_game
- 许可：MIT
- 借鉴点：关卡解锁规则、难度倍率、存档默认值合并与原子写入、全局配置集中、键盘/鼠标控制模式、哨戒炮思路、测试与 CI 结构。

```text
MIT License

Copyright (c) 2026 Luke Tseng

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## msaad1999/GREY--Python3-2D-Game

- 仓库：https://github.com/msaad1999/GREY--Python3-2D-Game
- 许可：MIT
- 借鉴点：随进度加强敌机与玩家升级的节奏（在数值表中体现）。

```text
MIT License

Copyright (c) 2020 Muhammad Saad

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## g-brrzzn/shootemup-Pygame

- 仓库：https://github.com/g-brrzzn/shootemup-Pygame
- 许可：AGPL-3.0
- 借鉴点：仅借鉴思路，未使用其源码。敌机编队形式（V 字、横排、斜线、钳形、横穿）、道具摇摆运动、暂停与状态机设计、BOSS 多弹幕模式、追踪无人机（本项目实现为限时僚机）。

## 其他玩法参考项目（仅借鉴思路）

以下项目仅用于参考弹幕、BOSS 与敌机设计思路，未复制代码或素材：

- [mattgriffi/bullet-hell-shooter](https://github.com/mattgriffi/bullet-hell-shooter)（未声明许可）：多阶段 BOSS、螺旋/爆炸/追踪/环形弹幕。
- [PneuC/Keiki](https://github.com/PneuC/Keiki)（未声明许可）：梯形渐宽弹幕、旋转连发、激光预警。
- [horstjens/stargame](https://github.com/horstjens/stargame)（GPL-3.0）：墙壁反弹子弹、多种 BOSS、激光与护盾。
- [mynameis7/Pyvious](https://github.com/mynameis7/Pyvious)（未声明许可）：敌机路径与编队模式。
- [vvendigo/Depths-of-Mars](https://github.com/vvendigo/Depths-of-Mars)（未声明许可）：垂直卷轴关卡节奏与敌人配置。

## Junieson/PlaneGame

- 仓库：https://github.com/Junieson/PlaneGame
- 许可：未声明
- 借鉴点：仅借鉴玩法结构，未使用其源码。BOSS、血条、增益道具。
