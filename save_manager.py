# -*- coding: utf-8 -*-
"""存档读写：容错合并默认值、原子写入，并兼容旧版 high_score.json。"""

import json
import os
import tempfile

from balance import SAVE_NAME, TOTAL_STAGES

DEFAULT_STATE = {
    "high_score": 0,
    "highest_unlocked_stage": 1,
    "control_mode": 0,
}


def save_file_path():
    """存档固定放在脚本同目录，避免依赖当前工作目录。"""
    try:
        base = os.path.dirname(os.path.abspath(__file__))
    except NameError:
        base = os.getcwd()
    return os.path.join(base, SAVE_NAME)


def _int_or(value, default, minimum):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return max(minimum, int(value))


def _control_mode(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0
    return 1 if int(value) == 1 else 0


def load_state(path=None, total_stages=TOTAL_STAGES):
    if path is None:
        path = save_file_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        data = {}

    if isinstance(data, (int, float)) and not isinstance(data, bool):
        data = {"high_score": data}
    if not isinstance(data, dict):
        data = {}

    unlocked = _int_or(data.get("highest_unlocked_stage"), 1, 1)
    return {
        "high_score": _int_or(data.get("high_score"), 0, 0),
        "highest_unlocked_stage": min(total_stages, unlocked),
        "control_mode": _control_mode(data.get("control_mode")),
    }


def save_state(state, path=None, total_stages=TOTAL_STAGES):
    if path is None:
        path = save_file_path()
    payload = {
        "high_score": _int_or(state.get("high_score"), 0, 0),
        "highest_unlocked_stage": min(total_stages, _int_or(state.get("highest_unlocked_stage"), 1, 1)),
        "control_mode": _control_mode(state.get("control_mode")),
    }
    directory = os.path.dirname(os.path.abspath(path))
    tmp_path = None
    try:
        os.makedirs(directory, exist_ok=True)
        fd, tmp_path = tempfile.mkstemp(dir=directory, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False)
        os.replace(tmp_path, path)
        return True
    except OSError:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        return False
