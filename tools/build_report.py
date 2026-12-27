# -*- coding: utf-8 -*-
"""生成《创新创业课程实践体会报告》DOCX。"""

import os

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGES = os.path.join(ROOT, "docs", "images")
OUT = os.path.join(ROOT, "docs", "创新创业课程实践体会报告.docx")

doc = Document()


def set_run_font(run, name="宋体", size=12, bold=False, color=None, italic=False):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def setup_document():
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.4)
    section.left_margin = Cm(2.6)
    section.right_margin = Cm(2.6)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "宋体"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(0)

    for name, size, before, after in (
        ("Heading 1", 16, 18, 8),
        ("Heading 2", 14, 12, 4),
        ("Heading 3", 12, 8, 2),
    ):
        style = doc.styles[name]
        style.font.name = "微软雅黑"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hrun = header_p.add_run("创新创业课程实践体会报告")
    set_run_font(hrun, "宋体", 9, False, (130, 140, 160))

    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run()
    set_run_font(run, "宋体", 9, False, (100, 110, 130))
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def para(text="", *, size=12, bold=False, font="宋体", color=None, align=None,
         indent=True, before=0, after=0, line_spacing=1.5, italic=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    if text:
        run = p.add_run(text)
        set_run_font(run, font, size, bold, color, italic)
    return p


def bullet(text, size=12, indent_cm=0.85):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = 1.5
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    pf.left_indent = Cm(indent_cm)
    pf.first_line_indent = Cm(-0.45)
    run = p.add_run("• " + text)
    set_run_font(run, "宋体", size)
    return p


def heading1(text):
    p = doc.add_heading(text, level=1)
    return p


def heading2(text):
    p = doc.add_heading(text, level=2)
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    run = p.add_run(text)
    set_run_font(run, "宋体", 10.5, False, (70, 80, 95))


def add_figure(name, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(IMAGES, name), width=Cm(width_cm))
    caption(cap)


def remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tbl_pr.append(borders)


def add_figure_pair(left, right, width_cm, cap):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    remove_table_borders(table)
    for cell, name in zip(table.rows[0].cells, (left, right)):
        cell.width = Cm(width_cm + 0.4)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(0)
        p.add_run().add_picture(os.path.join(IMAGES, name), width=Cm(width_cm))
    caption(cap)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell(cell, text, *, bold=False, size=10.5, color=None, font="宋体",
             align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    set_run_font(run, font, size, bold, color)


def set_row_cant_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def mark_header_row(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def add_table(headers, rows, widths=None, table_cap=None):
    if table_cap:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(table_cap)
        set_run_font(run, "微软雅黑", 10.5, True, (0x1F, 0x38, 0x64))
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    if widths:
        for i, width in enumerate(widths):
            for cell in table.columns[i].cells:
                cell.width = Cm(width)
    for row in table.rows:
        set_row_cant_split(row)
    mark_header_row(table.rows[0])
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell(cell, header, bold=True, size=10.5, color=(255, 255, 255),
                 font="微软雅黑", align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(cell, "1F3864")
    for r_idx, row in enumerate(rows):
        for c_idx, value in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            set_cell(cell, value, size=10.5,
                     align=WD_ALIGN_PARAGRAPH.CENTER if c_idx == 0 and len(headers) > 2
                     else WD_ALIGN_PARAGRAPH.LEFT)
            if r_idx % 2 == 1:
                shade_cell(cell, "F2F5FA")
    for row in table.rows[:-1]:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_after = Pt(4)
    return table


def add_code_block(lines):
    for line in lines:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.8)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.2
        run = p.add_run(line)
        set_run_font(run, "Consolas", 10, False, (40, 50, 70))


def page_break():
    doc.add_page_break()


def build_cover():
    for _ in range(3):
        para("", indent=False, after=0)
    para("创新创业课程", size=18, bold=True, font="微软雅黑", color=(70, 95, 140),
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=18)
    para("实践体会报告", size=34, bold=True, font="微软雅黑", color=(24, 52, 118),
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=12)
    para("——基于 Python + Pygame 的《飞机大战》项目迭代实践",
         size=15, font="宋体", color=(70, 80, 100),
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, after=48)
    info = [
        "课程名称：创新创业课程",
        "项目名称：飞机大战（Python + Pygame）",
        "学院 / 专业：______________________",
        "班    级：______________________",
        "姓    名：______________________",
        "学    号：______________________",
        "指导教师：______________________",
    ]
    for line in info:
        para(line, size=15, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
             line_spacing=1.9, after=0)
    para("", indent=False)
    para("2026 年 12 月", size=14, align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    page_break()


def build_abstract():
    para("摘  要", size=16, bold=True, font="微软雅黑", color=(0x1F, 0x38, 0x64),
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, before=4, after=16)
    para("本报告以小组开发的《飞机大战》项目为对象，总结我们在创新创业课程中的实践过程与体会。"
         "项目使用 Python 与 Pygame 实现竖版休闲射击游戏，经历了基础玩法搭建、开源竞品调研、"
         "模块化重构、视觉素材升级、玩法内容扩充、自动化测试与自动游玩演示等阶段。最终版本包含"
         "5 个关卡、10 种小怪、13 种编队、9 种敌方弹幕效果、3 种 BOSS 造型和 14 种 BOSS 技能，"
         "支持键鼠双操控、Shift 精准模式、道具与僚机系统、本地存档和自动游玩。报告从产品定位、"
         "创新点、竞品与市场分析、开发过程、问题复盘和创业启示等方面展开，重点说明如何把"
         "“能运行的课程作业”逐步迭代为具备完整体验、可测试、可演示的原型产品，并反思项目在音效内容、"
         "真人测试规模和商业化验证等方面的不足。", before=0, after=6)
    p = para("", indent=False, after=0)
    r1 = p.add_run("关键词：")
    set_run_font(r1, "宋体", 12, True)
    r2 = p.add_run("创新创业；游戏开发；Pygame；迭代实践；开源协作")
    set_run_font(r2, "宋体", 12, False)
    page_break()


def build_section1():
    heading1("一、项目背景与选题意义")
    para("本项目来源于创新创业课程的小组实践任务，同时也是一份需要持续迭代的编程作业。"
         "课程强调从真实需求出发，先做出可验证的原型，再根据反馈不断改进，而不是停留在纸面方案。"
         "因此，我们希望在课程周期内完成一个有明确玩法、完整流程和可验证质量的作品，"
         "并通过它训练产品思维、团队协作和工程实践能力。")
    heading2("（一）选题动因")
    para("我们选择竖版飞机大战作为项目载体，主要有三点考虑。第一，玩法规则简单直观，"
         "用户在几十秒内就能理解移动、射击、躲避、得分和闯关的核心循环，适合在课堂演示和同伴试玩中"
         "快速获得反馈。第二，技术栈轻量，Python 与 Pygame 足以支撑完整的游戏循环、碰撞判定、"
         "界面绘制和打包分发，小团队可以在有限时间内做出可运行的原型。第三，扩展空间大，"
         "从最初的三类小怪和简单子弹，可以逐步扩展到多关卡、BOSS 技能、道具、编队、自动演示等"
         "内容，能够完整经历“原型—测试—迭代—复盘”的创新创业实践过程。")
    heading2("（二）实践目标")
    para("项目设定了四个目标：一是做出能够稳定运行、流程完整、可以通关的游戏；"
         "二是通过调研开源竞品，学习成熟的玩法结构与工程组织方式；三是在有限成本下形成自己的"
         "差异化特点，例如自动游玩演示、集中式数值表和自动化测试；四是把开发过程中的问题、"
         "取舍与体会整理成可展示、可复盘的实践报告。")


def build_section2():
    heading1("二、项目简介与产品定位")
    heading2("（一）产品概述")
    para("《飞机大战》是一款基于 Python 与 Pygame 的竖版休闲射击游戏。游戏采用像素风太空飞船、"
         "多套关卡星云背景和发光弹幕贴图，玩家操控战机在星空中移动、射击，击落一波波敌机编队，"
         "在关底挑战不同造型的 BOSS。游戏包含 5 个关卡，每关有 4 至 8 波敌机编队，清场后进入 BOSS 战，"
         "击败 BOSS 后获得通关奖励并解锁下一关，通关第 5 关后进入胜利界面。")
    bullet("操作方式：方向键或 WASD 移动、鼠标跟随移动、Shift 低速精准移动（缩小判定框并显示判定点）、"
           "空格连发、Q 清屏大招、P / Esc 暂停、M 切换键鼠、T / F2 开关自动游玩。")
    bullet("战斗内容：10 种小怪、13 种编队、9 种敌方弹幕效果、3 种 BOSS 造型、14 种 BOSS 技能，"
           "BOSS 半血后进入狂暴阶段并切换更密集的技能表。")
    bullet("成长与道具：三档火力、回血、升火力、充能、护盾、僚机五种道具，以及能量满后的清屏大招；"
           "每关有保底掉落，保证玩家能够体验僚机与道具。")
    bullet("流程与存档：关卡选择与解锁、最高分记录、操作方式保存；存档兼容旧版格式并采用原子写入。")
    bullet("辅助与质量：自动游玩模式可自动走位、开火、放大招并连续闯关；项目包含 113 个自动化测试、"
           "素材构建脚本与 CI 配置模板。")
    add_figure_pair("01_menu.png", "02_gameplay.png", 7.1,
                    "图 1 游戏主菜单与第 3 关战斗画面（左：主菜单；右：战斗画面）")
    heading2("（二）目标用户与使用场景")
    para("产品的目标用户主要包括三类：一是在课间、通勤等碎片时间希望快速玩一局的休闲玩家；"
         "二是喜欢复古像素风和街机射击的玩家；三是正在学习 Python 或游戏开发的学生和爱好者，"
         "他们可以阅读源码、修改数值、运行测试并观察自动游玩演示。使用场景以单局 1 至 5 分钟为主，"
         "完整通关 5 关约需 4 至 5 分钟，支持随时暂停；自动游玩模式适合课堂展示、功能演示和"
         "无人值守的回归观察。")
    heading2("（三）产品定位与差异化")
    para("现阶段项目定位为“轻量、易上手、可展示、可修改的休闲竖版射击原型”。我们没有追求商业级"
         "的体量和美术投入，而是强调在课程项目规模内把系统做完整：玩法闭环完整、数值集中可调、"
         "关键逻辑有测试保护、演示过程自动化。与单纯的课程作业相比，本项目的差异化体现在自动游玩"
         "演示、清晰的开源借鉴与素材致谢、模块化结构和持续迭代记录，这些特点让它更像一个可以继续"
         "打磨和对外展示的产品原型。")


def build_section3():
    heading1("三、创新点分析")
    heading2("（一）玩法层创新")
    para("小怪不再只是换颜色的目标，而是由移动路径、开火方式和死亡效果共同区分。10 种小怪覆盖"
         "直线、波浪、蛇形、俯冲、悬停、环绕等运动方式，以及直射、三向散射、瞄准、分裂弹、延时地雷、"
         "环形弹、反弹弹等攻击方式；运载母舰被击毁时还会分裂出两架俯冲蜂群。13 种编队按关卡权重"
         "随机组合，使同一关卡的每一局都有不同的敌机分布和应对节奏。")
    add_figure("05_enemies.png", 14.5, "图 2 十种小怪造型与行为定位")
    para("敌方弹幕从单一匀速直线扩展到 9 种效果：直线、波动、追踪、分裂、加速、延时地雷、墙壁反弹、"
         "弧线弹和带预警阶段的激光柱。不同弹幕需要不同的躲避策略，例如追踪弹需要提前拉开距离，"
         "分裂弹要避免在远处被包围，弹跳弹要远离侧墙，激光柱则要利用 45 帧预警时间横向离开光柱。")
    add_figure("06_bullets.png", 14.0, "图 3 九种敌方弹幕效果")
    para("BOSS 设计从单一造型扩展为三种造型：第 1-2 关是红色战列巡洋舰，第 3-4 关是紫色无畏舰，"
         "第 5 关是绿色霸主母舰，它们的体型、悬浮高度和横向摆动幅度各不相同。BOSS 技能达到 14 种，"
         "包括扇形弹、瞄准弹、宽弧弹幕、波动弹扇、追踪弹、分裂球、扫射扇、加速弹、反弹弹扇、"
         "延时地雷、弧线弹、逐次展开的梯形弹幕、激光柱和召唤小怪，并按关卡与普通/狂暴阶段轮换技能表。")
    add_figure("04_boss_showcase.png", 14.5, "图 4 三种 BOSS 造型（第 1-2 关、第 3-4 关、第 5 关）")
    para("此外，游戏加入了若干改善体验的细节：每关累计 10 次未掉落击杀触发保底，且每关首个保底"
         "道具必定是僚机；按住 Shift 时移动速度降到 45%，判定框真正从 34×44 缩小到 26×36；"
         "能量不足按 Q 时会显示“能量不足”提示；BOSS 狂暴时会显示横幅并改变血条颜色。"
         "自动游玩模式则让 AI 按未来 11 帧的轨迹评估进行走位、自动开火和放大招。")
    add_figure("03_boss_laser.png", 8.0, "图 5 第 5 关 BOSS 狂暴与激光柱（自动游玩模式）")
    heading2("（二）技术与工程创新")
    bullet("数据驱动与单一数据源：小怪、BOSS 档案、BOSS 技能表、编队权重、道具权重和关卡缩放"
           "集中在 balance.py 中，新增内容大多只需修改数据表和少量分发逻辑，主循环不需要大改。")
    bullet("纯逻辑解耦与自动化测试：balance.py、save_manager.py 和 autopilot.py 不依赖 Pygame，"
           "可以单独测试；tests/ 中包含 113 个 pytest 用例，覆盖数值、编队、弹幕效果、BOSS 技能、"
           "存档容错、按键路径、界面烟测与自动游玩流程。")
    bullet("自动游玩兼作演示与自测工具：AI 每帧评估 24 个方向、未来 11 帧轨迹，避开弹幕、敌机和"
           "BOSS，优先站到目标下方输出并顺路捡道具；同时支持自动开始、切关、失败重试和通关循环，"
           "无头模拟可以快速检查关卡是否可通关。")
    bullet("素材构建可复现：tools/build_assets.py 从参考仓库的 CC0 素材缩放、换色并生成自定义图标，"
           "tools/process_backgrounds.py 负责裁剪背景；素材与代码分离，新增内容时可以重新运行脚本。")
    bullet("规范的版本管理与文档：Git 保留了从基础玩法、视觉升级到内容丰富和自动游玩的 8 次主要提交，"
           "README 记录运行方式、操作、数值表、测试方法和竞品出处，CREDITS 记录开源许可与素材来源。")
    add_figure("07_architecture.png", 15.0, "图 6 系统架构与模块关系")
    add_table(
        ["模块", "主要内容", "创新点或用户价值"],
        [
            ["玩家操作", "键鼠切换、Shift 精准模式（减速、缩小判定、判定点）、Q 大招、自动游玩",
             "降低操作门槛，同时保留高阶走位空间；自动演示便于展示和观察"],
            ["小怪与编队", "10 种小怪、13 种编队、按关卡权重随机组合、保底掉落",
             "战斗节奏和组合变化丰富；保底机制保证新手体验"],
            ["弹幕与 BOSS", "9 种弹幕效果、3 种 BOSS 造型、14 种技能、半血狂暴技能表",
             "关底挑战差异明显，重复游玩不枯燥，弹幕有明确躲避规则"],
            ["工程与质量", "数据表集中、纯逻辑模块、113 个测试、素材脚本、自动游玩模拟",
             "改数值和加内容成本低，回归有保障，适合团队协作与课程展示"],
        ],
        widths=[2.8, 6.2, 6.4],
        table_cap="表 1 核心功能与创新点对应表",
    )


def build_section4():
    heading1("四、市场与竞品分析")
    heading2("（一）需求与市场判断")
    para("从公开的行业观察来看，休闲小游戏通常具有单局时间短、上手门槛低、传播成本低的特点，"
         "竖版射击也有相对稳定的怀旧玩家群体。对于学生和开发者而言，可读源码、可修改数值的"
         "开源或教学型游戏同样具有吸引力。需要说明的是，本项目仍处于课程原型阶段，以上判断属于"
         "小组讨论层面的定性分析，尚未进行真实商业市场调研和大规模用户付费测试。")
    heading2("（二）开源竞品分析")
    para("为了少走弯路，我们在开发前后检索并对比了多类开源竞品，把可复用的设计思路转化为自己的"
         "实现。表 2 列出了主要项目及其借鉴点，完整清单与许可说明见附录 C。")
    add_table(
        ["项目", "许可", "主要特点", "借鉴点与本项目差异"],
        [
            ["LukeTsengTW/pygame_space_shooting_game", "MIT（代码）/ CC0（素材）",
             "15 关、升级商店、硬核模式、测试与 CI",
             "借鉴关卡解锁、存档合并与素材组织；本项目精简为 5 关，增加中文界面与自动游玩"],
            ["g-brrzzn/shootemup-Pygame", "AGPL-3.0", "模块化引擎、编队管理器、多武器、多 BOSS 弹幕",
             "借鉴编队、道具摇摆、状态机与多段弹幕；未复制其代码"],
            ["msaad1999/GREY--Python3-2D-Game", "MIT", "无限卷轴、分数升级、HP 系统",
             "借鉴随进度加强敌机的节奏；本项目采用关卡制与 BOSS 结构"],
            ["Junieson/PlaneGame", "未声明", "经典飞机大战、BOSS、血条、增益道具",
             "参考玩法结构；未复用其未声明许可的图片素材"],
            ["mattgriffi/bullet-hell-shooter", "未声明", "多阶段 BOSS、螺旋/爆炸/追踪/环形弹",
             "借鉴多阶段技能表、分裂与追踪弹设计"],
            ["PneuC/Keiki", "未声明", "数据驱动弹幕、梯形渐宽、激光预警",
             "引入梯形叠宽弹幕、旋转扫射与激光预警柱"],
            ["horstjens/stargame", "GPL-3.0", "反弹子弹、多 BOSS、激光与护盾",
             "借鉴墙壁反弹弹与多 BOSS 造型思路"],
        ],
        widths=[3.6, 2.2, 4.2, 5.4],
        table_cap="表 2 主要开源竞品与借鉴点",
    )
    para("综合对比可以看到，成熟开源项目的优势主要在于内容体量、素材体系和工程化测试，而我们的"
         "优势是规模小、迭代快、中文界面完整，并且把自动游玩、保底机制、集中数值表和测试作为"
         "项目亮点。差异化的重点不是复制更多关卡，而是把已有玩法组合成完整可演示的产品体验，"
         "并在课程周期内保持可维护和可验证。")
    heading2("（三）商业化路径假设")
    para("如果项目要继续走向真实用户，我们设想了几个低成本的商业化方向：免费游玩配合激励视频"
         "广告（例如失败后复活或额外道具）；外观皮肤、关卡包或 Boss Rush 模式的小额内购；"
         "每日挑战与本地/云端排行榜提高留存；发布到网页或小游戏平台降低获客门槛；以及面向"
         "编程教学的“可读源码 + 关卡化任务”版本。这些方向目前只是假设，真正落地前还需要"
         "进行用户访谈、留存测试、合规审查与成本核算。")


def build_section5():
    heading1("五、开发过程与团队协作")
    heading2("（一）分阶段迭代")
    bullet("阶段一：完成基础原型。使用 Python 与 Pygame 搭出单文件可运行版本，包含玩家移动、"
           "射击、敌机下落、碰撞判定和最高分记录，验证核心循环可行。")
    bullet("阶段二：模块化与关卡规则。拆分 balance、save_manager、entities 和 plane_war，"
           "加入关卡、BOSS、道具、存档兼容和自动化测试，形成可回归的开发基础。")
    bullet("阶段三：视觉与素材升级。对照竞品后改用像素风飞船、敌机、BOSS 与道具贴图，"
           "增加 5 套关卡背景和主菜单背景，HUD 增加文字阴影和生命图标。")
    bullet("阶段四：玩法内容丰富。扩展小怪、编队、弹幕效果、BOSS 造型与技能表，加入自动游玩 AI，"
           "并用无头模拟验证多个随机种子下的通关情况。")
    bullet("阶段五：体验修复与复盘。根据试玩反馈修复 M 键作用范围、Shift 判定、Q 提示、僚机掉率、"
           "AI 卡角落等问题，补充按键级和真实窗口验证，整理本报告。")
    add_figure("08_flow.png", 15.0, "图 7 游戏状态与关卡流程")
    heading2("（二）团队分工与协作方式")
    para("小组任务按照“玩家操作、小怪系统、全局数值”和“整体玩法规则、关卡流程、数值平衡、"
         "道具系统、全模块”两条线拆分。第一条线主要负责玩家移动与精准模式、小怪路径与开火、"
         "全局数值表；第二条线负责游戏状态与关卡流程、道具与僚机、数值平衡和整体集成。"
         "两条线通过 balance.py 的数据表作为共享约定，通过 Git 小步提交合并代码，通过 pytest "
         "回归测试确认改动没有破坏已有功能。README、CREDITS 和自动游玩演示则承担对外说明与"
         "展示的职责，减少口头沟通成本。")
    heading2("（三）问题复盘与改进")
    para("项目推进过程中出现了不少“测试通过但实际体验有问题”的情况，我们逐项定位并修复，"
         "典型问题如表 3 所示。")
    add_table(
        ["问题", "根因", "改进"],
        [
            ["手动测试时 M 键没有反应", "代码只在主菜单状态处理 M，游戏内未处理",
             "主菜单、游戏内、暂停均可切换并显示横幅，补充按键测试"],
            ["Shift 缩小只显示判定点，碰撞仍按整机矩形", "hitbox 只用于绘制，没有参与碰撞",
             "改为 hitbox 碰撞：普通 34×44，精准 26×36，补充边缘子弹测试"],
            ["僚机几乎见不到", "掉落率 6% × 权重 10%，单关期望约 0.12 个",
             "每关 10 次未掉落击杀触发保底，首个保底必为僚机"],
            ["能量不足按 Q 没有反应", "use_bomb 直接返回，没有用户提示",
             "增加“能量不足”横幅提示和按键级测试"],
            ["自动游玩 AI 卡在角落", "移动只按屏幕边界裁剪，与 AI 的安全边界模型不一致",
             "游戏内按 auto_bounds 裁剪，并为激光、反弹、追踪弹增加虚拟威胁点"],
            ["后期关卡难度陡增", "新技能与技能表叠加，弹幕密度过高",
             "调整 BOSS 血量、攻击间隔和子弹数量，用多随机种子模拟回归"],
        ],
        widths=[4.4, 5.2, 5.8],
        table_cap="表 3 典型问题与改进记录",
    )
    para("这些问题的共同教训是：验证要贴近真实使用场景，不能只验证自己预设的路径；"
         "凡是玩家能操作的功能，都应该有对应的按键或交互测试；数值类设计需要用模拟或数据验证，"
         "而不是凭感觉拍脑袋。")


def build_section6():
    heading1("六、创新与创业实践体会")
    heading2("（一）从“完成作业”转向“交付产品”")
    para("项目开始时，我们的目标只是让程序跑起来、完成老师要求的功能。随着不断迭代，我们开始"
         "站在第一次打开游戏的用户角度思考：主菜单能否看懂、按键提示是否清楚、死亡后是否知道"
         "怎么重来、自动演示是否能流畅展示全部内容。我们逐渐意识到，产品不是功能清单的堆叠，"
         "而是用户完整走完一段体验之后的感受。")
    heading2("（二）真实场景验证比纸面测试更重要")
    para("项目早期测试都使用无头显示驱动和模拟事件，覆盖率看起来不错，但用户实际试玩时仍发现"
         "M 键只在主菜单有效、Shift 并没有真正缩小碰撞、僚机几乎见不到、能量不足按 Q 没有提示。"
         "这让我们反思：测试通过了不代表体验没问题。后来我们补上真实窗口的按键验证、边界子弹"
         "测试和保底机制，并把这些问题固化为回归用例，才真正把“验证”落到用户路径上。")
    heading2("（三）数据驱动与成本意识")
    para("将数值和技能表集中到 balance.py 后，每次调整难度、增加小怪或修改 BOSS 技能，主要工作"
         "变成改表和补少量分发逻辑，试错成本明显降低。我们还用无头自动游玩模拟多个随机种子，"
         "在几分钟内观察关卡是否可通关、AI 是否会卡角落，这比反复手动试玩高效得多。素材方面"
         "优先使用 CC0 贴图和脚本生成的图标，避免高昂的美术成本和授权风险。")
    heading2("（四）开源借鉴、合规与差异化")
    para("我们调研了九个同类开源项目，学习了多阶段 BOSS、梯形弹幕、激光预警、反弹弹道、编队管理"
         "等设计，也参考了它们的测试与模块划分方式。但在复用上我们保持克制：只直接复用明确标注"
         "CC0 的素材，未声明许可的项目只借鉴思路并写入致谢，没有复制代码或图片。我们体会到，"
         "创新往往不是凭空发明，而是把成熟元素重新组合，形成适合自己场景的差异化体验。")
    heading2("（五）团队协作与沟通")
    para("课程项目时间有限，团队成员的技术背景和投入时间也不完全一致。我们用任务清单拆分职责，"
         "用数据表作为接口约定，用 Git 提交记录和测试结果同步进度。遇到分歧时，先写一个最小原型"
         "或跑一组数据再讨论，比纯口头争论更有效率。文档和自动化测试不仅是交付物，也是团队之间"
         "的沟通工具。")
    heading2("（六）风险意识与不足反思")
    para("当前项目仍然只是课程原型：缺少音效与背景音乐，关卡数量和剧情包装有限，只支持本地单机"
         "存档，没有经过大规模真实玩家测试，商业化路径也停留在假设层面。背景图片来自参考项目标注"
         "的 AI 生成素材，如果未来公开商用，需要再次核查授权或替换为原创素材。我们认识到，"
         "创业除了好点子，还需要考虑合规、成本、运营和持续投入，不能只看演示效果。")
    heading2("（七）对创新创业课程的理解")
    para("通过这门课程和这个项目，我们对创新创业有了更具体的理解：创新是对现有元素的重新组合和"
         "体验改进，创业是把价值持续交付给用户并承担风险的过程。课程让我们完整经历了需求、原型、"
         "验证、复盘和展示的闭环，也让我们更愿意在今后用低成本实验去验证想法，而不是停留在计划书"
         "和想象里。")


def build_section7():
    heading1("七、后续规划")
    heading2("（一）短期计划")
    bullet("补充音效与背景音乐，优先选择 CC0 或可商用音频，并为射击、爆炸、拾取和 BOSS 技能配置反馈音。")
    bullet("增加难度选择、成就与本地排行榜，完善新手引导，并继续提升自动游玩的稳定性与通关率。")
    heading2("（二）中期计划")
    bullet("适配网页或小游戏平台，降低体验门槛；设计每日挑战、皮肤和关卡包，探索轻量付费与广告模式。")
    bullet("开展小范围用户测试，记录留存、失败原因和功能使用情况，用真实反馈驱动下一轮迭代。")
    heading2("（三）长期计划")
    bullet("逐步替换为原创美术与音乐，建设关卡编辑器或社区关卡，探索面向编程教学的任务模式，"
           "并在合规、成本可控的前提下尝试上线运营。")


def build_section8():
    heading1("八、结语")
    para("通过本次《飞机大战》项目，我们把一个简单的课程作业逐步做成了流程完整、内容较丰富、"
         "可测试、可自动演示的游戏原型。过程中我们学会了调研竞品、拆分模块、写测试、复盘问题，"
         "也更理解用户视角和持续迭代的重要性。感谢创新创业课程提供的实践机会，也感谢开源社区"
         "分享的项目与 CC0 素材。未来我们会继续用这种“先做出来、再验证、再改进”的方式去面对"
         "新的想法和挑战。")


def build_appendix():
    page_break()
    heading1("附录")
    heading2("附录 A 运行与测试方式")
    add_code_block([
        "python -m pip install -r requirements.txt",
        "python plane_war.py",
        "",
        "python -m pip install -r requirements-dev.txt",
        "python -m pytest -q",
    ])
    para("运行环境为 Python 3.10+ 与 Pygame 2.6.1；测试使用 dummy 显示驱动，无需真实窗口。"
         "主菜单按 T 或 F2 可开启自动游玩演示。", after=4)
    heading2("附录 B 项目结构")
    add_table(
        ["路径", "作用"],
        [
            ["balance.py", "全局数值与纯函数：小怪、BOSS 档案与技能表、关卡缩放、编队布局、掉落权重"],
            ["save_manager.py", "存档容错合并与原子写入，兼容旧版 high_score.json"],
            ["entities.py", "玩家、子弹、敌机、BOSS、道具、僚机、粒子与贴图加载"],
            ["autopilot.py", "自动游玩 AI：轨迹评估走位、开火与大招决策，不依赖 Pygame"],
            ["plane_war.py", "主循环、输入、关卡流程、碰撞、自动游玩状态切换与界面绘制"],
            ["assets/ 与 tools/", "贴图、背景与素材构建脚本（缩放、换色、生成图标、裁剪背景）"],
            ["tests/ 与 ci/", "113 个 pytest 测试与可选的 GitHub Actions 配置模板"],
        ],
        widths=[3.4, 12.0],
        table_cap="表 4 项目主要文件与作用",
    )
    heading2("附录 C 开源竞品与素材许可汇总")
    bullet("LukeTsengTW/pygame_space_shooting_game：代码 MIT，飞船与道具素材为 CC0（Foozle 素材包），"
           "背景标注为 ChatGPT Image Generation；本项目复用 CC0 贴图并裁剪背景，已在 CREDITS 中致谢。")
    bullet("g-brrzzn/shootemup-Pygame：AGPL-3.0；仅借鉴编队、道具摇摆、状态机和多弹幕思路，未复制代码。")
    bullet("msaad1999/GREY--Python3-2D-Game：MIT；仅借鉴随进度加强敌机的升级节奏。")
    bullet("Junieson/PlaneGame：未声明许可；仅参考经典飞机大战的玩法结构，未复用素材。")
    bullet("mattgriffi/bullet-hell-shooter：未声明许可；仅借鉴多阶段 BOSS 与螺旋、爆炸、追踪、环形弹幕思路。")
    bullet("PneuC/Keiki：未声明许可；仅借鉴梯形渐宽弹幕、旋转连发与激光预警思路。")
    bullet("horstjens/stargame：GPL-3.0；仅借鉴墙壁反弹子弹与多 BOSS 变体思路。")
    bullet("mynameis7/Pyvious：未声明许可；仅借鉴敌机路径与编队模式思路。")
    bullet("vvendigo/Depths-of-Mars：未声明许可；仅借鉴垂直卷轴关卡节奏参考。")
    para("除上述明确可复用的 CC0 素材外，本项目的代码逻辑、贴图裁剪与图标生成均由小组按课程要求"
         "重新整理和实现。", before=4)
    heading2("附录 D Git 提交记录摘要")
    add_table(
        ["提交", "日期", "说明"],
        [
            ["4ebc3c9", "2026-12-27", "关卡流程、BOSS、编队小怪与道具系统"],
            ["aa8ed22", "2026-12-27", "僚机道具、BOSS 狂暴与鼠标操控"],
            ["f8e4395", "2026-12-27", "修复新功能无反馈的问题"],
            ["e6d87a4", "2026-12-27", "修复精准模式判定与大招反馈"],
            ["063b44b", "2026-12-27", "升级像素风贴图与关卡星云背景"],
            ["c657dc5", "2026-12-27", "增加自动游玩模式"],
            ["8ca02b6", "2026-12-27", "扩充小怪种类、BOSS 技能与弹幕效果"],
            ["147a94b", "2026-12-27", "继续扩充小怪、BOSS 与弹幕种类"],
        ],
        widths=[2.4, 2.8, 10.2],
        table_cap="表 5 主要提交记录",
    )
    para("项目仓库：https://github.com/ziqi-ning/plane-war-pygame", indent=False, size=11, before=4)


def main():
    setup_document()
    build_cover()
    build_abstract()
    build_section1()
    build_section2()
    build_section3()
    build_section4()
    build_section5()
    build_section6()
    build_section7()
    build_section8()
    build_appendix()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
