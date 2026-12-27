import json

import save_manager as S


def test_missing_file_returns_defaults(tmp_path):
    assert S.load_state(tmp_path / "missing.json") == {
        "high_score": 0,
        "highest_unlocked_stage": 1,
        "control_mode": 0,
    }


def test_reads_legacy_high_score_file(tmp_path):
    path = tmp_path / "high_score.json"
    path.write_text('{"high_score": 390}', encoding="utf-8")
    assert S.load_state(path)["high_score"] == 390
    assert S.load_state(path)["highest_unlocked_stage"] == 1


def test_reads_plain_number_legacy_format(tmp_path):
    path = tmp_path / "high_score.json"
    path.write_text("123", encoding="utf-8")
    assert S.load_state(path)["high_score"] == 123


def test_invalid_fields_fall_back_and_clamp(tmp_path):
    path = tmp_path / "save.json"
    path.write_text(json.dumps({"high_score": "abc", "highest_unlocked_stage": 99}), encoding="utf-8")
    assert S.load_state(path) == {"high_score": 0, "highest_unlocked_stage": 5, "control_mode": 0}

    path.write_text(json.dumps({"high_score": -5, "highest_unlocked_stage": 0}), encoding="utf-8")
    assert S.load_state(path) == {"high_score": 0, "highest_unlocked_stage": 1, "control_mode": 0}


def test_control_mode_only_accepts_zero_or_one(tmp_path):
    path = tmp_path / "save.json"
    path.write_text(json.dumps({"control_mode": 1}), encoding="utf-8")
    assert S.load_state(path)["control_mode"] == 1
    path.write_text(json.dumps({"control_mode": 7}), encoding="utf-8")
    assert S.load_state(path)["control_mode"] == 0
    path.write_text(json.dumps({"control_mode": "mouse"}), encoding="utf-8")
    assert S.load_state(path)["control_mode"] == 0


def test_corrupt_json_returns_defaults(tmp_path):
    path = tmp_path / "save.json"
    path.write_text("{not json", encoding="utf-8")
    assert S.load_state(path) == {"high_score": 0, "highest_unlocked_stage": 1, "control_mode": 0}


def test_save_state_roundtrip_leaves_no_temp_files(tmp_path):
    path = tmp_path / "save.json"
    state = {"high_score": 777, "highest_unlocked_stage": 4, "control_mode": 1}
    assert S.save_state(state, path) is True
    assert S.load_state(path) == state
    assert [p.name for p in tmp_path.iterdir()] == ["save.json"]
    assert json.loads(path.read_text(encoding="utf-8")) == state
