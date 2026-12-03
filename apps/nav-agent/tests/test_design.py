import ast
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_blender_starter_syntax():
    path=ROOT/"design"/"blender"/"build_scene.py"
    ast.parse(path.read_text(encoding="utf-8"))
    assert (path.parent/"README.md").is_file()

def test_codex_handoff_present():
    text=(ROOT/"AGENTS.md").read_text(encoding="utf-8")
    assert "/api/demo" in text and "synthetic" in text
