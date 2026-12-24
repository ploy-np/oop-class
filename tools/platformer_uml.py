"""The two platformer class diagrams, shared by build_ch06.py (read as designs, no code) and build_ch07.py (with the code).

PM_SVG is the 2025 platform_moving.py, PV2_SVG the refactor platformer_v2.py, both in code/ch07/.
Every method drawn in a box is checked against the class in the source (read with ast, no pygame needed).
"""
from pathlib import Path
import ast
import re

from uml import uml

CODE = Path(__file__).resolve().parents[1] / "code" / "ch07"


def methods_of(name, cls):
    c = next(n for n in ast.parse((CODE / name).read_text()).body if isinstance(n, ast.ClassDef) and n.name == cls)
    return {n.name for n in c.body if isinstance(n, ast.FunctionDef)}


def check_box(name, box):
    have = methods_of(name, box["name"])
    for line in box.get("methods", []):
        m = re.match(r"[+\-#]?\s*(\w+)\(", line)
        if m:
            assert m.group(1) in have, f"{box['name']} in {name} has no method {m.group(1)}"


PM_BOXES = [
    {"name": "main()", "kind": "note", "x": 4, "y": 4, "w": 250, "attrs": ["the loop, keys, scrolling,", "level switching"]},
    {"name": "Player", "x": 4, "y": 110, "w": 250, "attrs": ["+ change_x, change_y", "+ level: Level"],
     "methods": ["+ update()", "+ calc_grav()", "+ jump()", "+ go_left() / go_right()", "+ stop()"], "hot": True},
    {"name": "Level", "x": 380, "y": 4, "w": 270, "attrs": ["+ platform_list: Group", "+ player: Player", "+ world_shift: int", "+ level_limit: int"],
     "methods": ["+ update()", "+ draw(screen)", "+ shift_world(shift_x)"]},
    {"name": "Level_01", "x": 350, "y": 300, "w": 150, "attrs": ["data in __init__"]},
    {"name": "Level_02", "x": 530, "y": 300, "w": 150, "attrs": ["data in __init__"]},
    {"name": "Platform", "x": 770, "y": 4, "w": 200, "attrs": ["+ image, rect"]},
    {"name": "MovingPlatform", "x": 750, "y": 170, "w": 240, "attrs": ["+ change_x, change_y", "+ boundary_…: 4 ints", "+ player: Player", "+ level: Level"],
     "methods": ["+ update()"], "hot": True},
]
for b in PM_BOXES:
    if b.get("kind") != "note":
        check_box("platform_moving.py", {**b, "methods": [m for m in b.get("methods", []) if "/" not in m]})
assert {"go_left", "go_right"} <= methods_of("platform_moving.py", "Player")
PM_SVG = uml(PM_BOXES, [
    {"kind": "inherit", "a": "Level_01", "b": "Level", "sa": "top", "sb": "bottom", "ob": -0.25},
    {"kind": "inherit", "a": "Level_02", "b": "Level", "sa": "top", "sb": "bottom", "ob": 0.25},
    {"kind": "inherit", "a": "MovingPlatform", "b": "Platform", "sa": "top", "sb": "bottom"},
    {"kind": "aggregate", "a": "Level", "b": "Platform", "sa": "right", "sb": "left", "oa": -0.32, "bm": "*"},
    {"kind": "assoc", "a": "Player", "b": "Level", "sa": "right", "sb": "left", "oa": -0.3, "ob": 0.05, "label": "level", "hot": True},
    {"kind": "assoc", "a": "Level", "b": "Player", "sa": "left", "sb": "right", "oa": 0.3, "ob": 0.1, "label": "player", "hot": True},
    {"kind": "assoc", "a": "MovingPlatform", "b": "Player", "sa": "bottom", "sb": "bottom", "label": "player", "hot": True},
    {"kind": "assoc", "a": "MovingPlatform", "b": "Level", "sa": "left", "sb": "right", "oa": -0.2, "ob": 0.3, "label": "level", "hot": True},
    {"kind": "assoc", "a": "main()", "b": "Player", "sa": "bottom", "sb": "top"},
])

PV2_BOXES = [
    {"name": "Game", "x": 4, "y": 4, "w": 250, "attrs": ["- number: int", "+ level: Level {property}"],
     "methods": ["+ handle_event(event)", "+ update()", "+ draw(screen)"], "hot": True},
    {"name": "Camera", "x": 4, "y": 250, "w": 250, "attrs": ["+ x: int"], "methods": ["+ follow(target)", "+ apply(rect): Rect"], "hot": True},
    {"name": "Player", "x": 330, "y": 250, "w": 250, "attrs": ["+ change_x, change_y"], "methods": ["+ update(platforms)", "+ jump(platforms)", "+ go(direction)"]},
    {"name": "Level", "x": 330, "y": 4, "w": 250, "attrs": ["+ end_x: int", "+ platforms: Group"], "methods": ["+ update(player)", "+ draw(screen, camera)"]},
    {"name": "Platform", "x": 680, "y": 4, "w": 210, "attrs": ["+ image, rect", "+ change_x, change_y"]},
    {"name": "MovingPlatform", "x": 660, "y": 210, "w": 250, "attrs": ["+ left, right, top, bottom"], "methods": ["+ update(player)"]},
]
for b in PV2_BOXES:
    check_box("platformer_v2.py", {**b, "methods": [m for m in b.get("methods", []) if "property" not in m]})
assert "level" in methods_of("platformer_v2.py", "Game")
PV2_SVG = uml(PV2_BOXES, [
    {"kind": "compose", "a": "Game", "b": "Level", "sa": "right", "sb": "left", "bm": "2", "label": "levels"},
    {"kind": "compose", "a": "Game", "b": "Camera", "sa": "bottom", "sb": "top", "bm": "1"},
    {"kind": "compose", "a": "Game", "b": "Player", "sa": "right", "sb": "top", "oa": 0.3, "ob": -0.3, "bm": "1"},
    {"kind": "compose", "a": "Level", "b": "Platform", "sa": "right", "sb": "left", "bm": "*"},
    {"kind": "inherit", "a": "MovingPlatform", "b": "Platform", "sa": "top", "sb": "bottom"},
    {"kind": "depend", "a": "MovingPlatform", "b": "Player", "sa": "left", "sb": "right", "label": "update(player)"},
])
