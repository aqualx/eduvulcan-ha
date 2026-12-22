"""Structural and Marketplace-compliance tests for eduvulcan-ha."""

from __future__ import annotations

import json
import py_compile
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMP = ROOT / "custom_components" / "eduvulcan"


def test_hacs_json_valid():
    data = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
    assert data["name"] == "eduVULCAN"


def test_manifest_json_marketplace_requirements():
    manifest = json.loads((COMP / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["domain"] == "eduvulcan"
    assert manifest["config_flow"] is True
    assert manifest["version"]
    assert manifest["documentation"].startswith("https://")
    assert manifest["issue_tracker"].startswith("https://")
    assert manifest["iot_class"] == "cloud_polling"
    reqs = manifest["requirements"]
    assert any(r.startswith("eduvulcan-api") for r in reqs)
    assert not (COMP / "eduvulcan").exists()


def test_brand_icons_present_and_valid_png():
    expected_sizes = {
        "icon.png": (256, 256),
        "icon@2x.png": (512, 512),
    }
    for name, expected_size in expected_sizes.items():
        path = COMP / "brand" / name
        assert path.exists()
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        assert data[12:16] == b"IHDR"
        assert struct.unpack(">II", data[16:24]) == expected_size


def _assert_translation_parity(ref: dict, target: dict, path: str = "") -> None:
    assert set(ref.keys()) == set(target.keys()), (
        f"Key mismatch at {path or 'root'}: {set(ref.keys()) ^ set(target.keys())}"
    )
    for key, ref_val in ref.items():
        sub_path = f"{path}.{key}" if path else key
        tgt_val = target[key]
        if isinstance(ref_val, dict):
            assert isinstance(tgt_val, dict), f"Expected dict at {sub_path}"
            _assert_translation_parity(ref_val, tgt_val, sub_path)
        else:
            assert isinstance(ref_val, str) and ref_val.strip(), f"Empty string at {sub_path}"
            assert isinstance(tgt_val, str) and tgt_val.strip(), f"Empty translation at {sub_path}"
            ref_placeholders = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", ref_val))
            tgt_placeholders = set(re.findall(r"\{([a-zA-Z0-9_]+)\}", tgt_val))
            assert ref_placeholders == tgt_placeholders, (
                f"Placeholder mismatch at {sub_path}: {ref_placeholders} != {tgt_placeholders}"
            )


def test_strings_and_translations_valid_json():
    strings = json.loads((COMP / "strings.json").read_text(encoding="utf-8"))
    en = json.loads((COMP / "translations" / "en.json").read_text(encoding="utf-8"))
    assert strings == en

    for lang in ("pl", "uk", "ru"):
        tr_data = json.loads((COMP / "translations" / f"{lang}.json").read_text(encoding="utf-8"))
        _assert_translation_parity(strings, tr_data)
        assert "subject_grades" in tr_data["entity"]["sensor"]
        assert "subject_average" in tr_data["entity"]["sensor"]

    assert "subject_grades" in strings["entity"]["sensor"]
    assert "subject_average" in strings["entity"]["sensor"]


def test_all_python_files_compile():
    for py_file in COMP.rglob("*.py"):
        py_compile.compile(str(py_file), doraise=True)


def test_lovelace_card_asset_present():
    card_js = COMP / "frontend" / "eduvulcan-card.js"
    assert card_js.exists()
    content = card_js.read_text(encoding="utf-8")
    assert "eduvulcan-card" in content
    assert "window.customCards" in content
    assert "hass-more-info" in content
    assert "location-changed" in content
    assert "unjustified_absences" in content
    assert "msg-body" in content
    assert "STRINGS" in content
    assert "pl:" in content
    assert "uk:" in content
    assert "ru:" in content
    assert "Liczba ocen" in content
