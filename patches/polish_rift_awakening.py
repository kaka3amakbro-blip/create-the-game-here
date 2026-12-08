#!/usr/bin/env python3
"""Add a more expressive, deterministic procedural pose to Rift Awakening."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO_PATH = ROOT / "scripts/player/hero_visual.gd"
SMOKE_PATH = ROOT / "tests/godot_smoke.gd"


def replace_once(source: str, old: str, new: str, description: str) -> str:
    if new in source:
        return source
    if old not in source:
        raise SystemExit(f"Could not find the expected {description} block; refusing a blind edit.")
    return source.replace(old, new, 1)


def patch_hero_visual() -> None:
    source = HERO_PATH.read_text(encoding="utf-8")
    source = replace_once(source, "extends Node3D\n\nvar left_arm: Node3D\n", """extends Node3D

const TRANSFORMATION_CHARGE_DURATION: float = 1.48
const TRANSFORMATION_FINISH_DURATION: float = 0.78

var left_arm: Node3D
""", "hero animation constants")
    source = replace_once(source, "var torso: MeshInstance3D\n", """var torso: MeshInstance3D
var energy_core: MeshInstance3D
var base_torso_material: StandardMaterial3D
var base_core_material: StandardMaterial3D
var form_accent_materials: Array[StandardMaterial3D] = []
""", "hero material state")
    source = replace_once(source, "\ttorso = _add_capsule(self, 0.26, 0.92, Vector3(0, 1.42, 0), armor)\n\t_add_sphere(self, 0.16, Vector3(0, 1.5, -0.255), glow)\n", """\ttorso = _add_capsule(self, 0.26, 0.92, Vector3(0, 1.42, 0), armor)
\tbase_torso_material = armor
\tenergy_core = _add_sphere(self, 0.16, Vector3(0, 1.5, -0.255), glow)
\tbase_core_material = glow
""", "hero chest core construction")
    source = replace_once(source, "\t\tvar accent := _material(colors[form_id - 1], 0.55, 0.22, colors[form_id - 1])\n\t\tvar dark_accent := _material(colors[form_id - 1].darkened(0.58), 0.72, 0.34, colors[form_id - 1] * 0.35)\n", """\t\tvar accent := _material(colors[form_id - 1], 0.55, 0.22, colors[form_id - 1])
\t\tform_accent_materials.append(accent)
\t\tvar dark_accent := _material(colors[form_id - 1].darkened(0.58), 0.72, 0.34, colors[form_id - 1] * 0.35)
""", "form accent material registration")
    source = replace_once(source, """func set_transformation_form(form: int) -> void:
\tactive_form = clampi(form, 0, 4)
\tfor index in range(form_nodes.size()):
\t\tform_nodes[index].visible = index + 1 == active_form

func play_transformation(form: int) -> void:
\tset_transformation_form(form)
\ttransformation_time = 1.25
\ttransformation_finish_time = 0.0
\tleft_arm.rotation.x = -1.0
\tright_arm.rotation.x = -1.0

func play_transformation_finish() -> void:
\ttransformation_finish_time = 0.62
\tleft_arm.rotation.x = -1.42
\tright_arm.rotation.x = -1.42
\tleft_arm.rotation.z = -0.28
\tright_arm.rotation.z = 0.28
""", """func set_transformation_form(form: int) -> void:
\tactive_form = clampi(form, 0, 4)
\tfor index in range(form_nodes.size()):
\t\tform_nodes[index].visible = index + 1 == active_form
\tif torso != null:
\t\ttorso.material_override = base_torso_material
\tif energy_core != null:
\t\tenergy_core.material_override = base_core_material
\tif active_form > 0 and active_form <= form_accent_materials.size():
\t\tvar form_material := form_accent_materials[active_form - 1]
\t\ttorso.material_override = form_material
\t\tenergy_core.material_override = form_material

func play_transformation(form: int) -> void:
\tset_transformation_form(form)
\ttransformation_time = TRANSFORMATION_CHARGE_DURATION
\ttransformation_finish_time = 0.0
\tleft_arm.rotation = Vector3(-0.35, 0.0, -0.18)
\tright_arm.rotation = Vector3(-0.35, 0.0, 0.18)
\tleft_leg.rotation.x = 0.08
\tright_leg.rotation.x = 0.08
\ttorso.rotation.x = -0.08

func play_transformation_finish() -> void:
\ttransformation_time = 0.0
\ttransformation_finish_time = TRANSFORMATION_FINISH_DURATION
\tleft_arm.rotation = Vector3(-1.48, 0.0, -0.42)
\tright_arm.rotation = Vector3(-1.48, 0.0, 0.42)
""", "transformation start and finish poses")
    source = replace_once(source, """\tif transformation_time > 0.0:
\t\ttransformation_time = maxf(0.0, transformation_time - delta)
\t\tleft_arm.rotation.x = -1.3
\t\tright_arm.rotation.x = -1.3
\tif transformation_finish_time > 0.0:
\t\ttransformation_finish_time = maxf(0.0, transformation_finish_time - delta)
\t\tleft_arm.rotation.x = lerpf(left_arm.rotation.x, -1.18, delta * 5.0)
\t\tright_arm.rotation.x = lerpf(right_arm.rotation.x, -1.18, delta * 5.0)
\t\tleft_arm.rotation.z = lerpf(left_arm.rotation.z, -0.2, delta * 3.0)
\t\tright_arm.rotation.z = lerpf(right_arm.rotation.z, 0.2, delta * 3.0)
""", """\tif transformation_time > 0.0:
\t\ttransformation_time = maxf(0.0, transformation_time - delta)
\t\tvar charge_progress := clampf(1.0 - transformation_time / TRANSFORMATION_CHARGE_DURATION, 0.0, 1.0)
\t\tvar charge_ease := charge_progress * charge_progress * (3.0 - 2.0 * charge_progress)
\t\tvar charge_pulse := sin(charge_progress * PI)
\t\tleft_arm.rotation.x = lerpf(-0.35, -1.48, charge_ease)
\t\tright_arm.rotation.x = lerpf(-0.35, -1.48, charge_ease)
\t\tleft_arm.rotation.z = lerpf(-0.18, -0.42, charge_ease)
\t\tright_arm.rotation.z = lerpf(0.18, 0.42, charge_ease)
\t\tleft_leg.rotation.x = lerpf(0.08, 0.18, charge_ease)
\t\tright_leg.rotation.x = lerpf(0.08, 0.18, charge_ease)
\t\ttorso.rotation.x = lerpf(-0.08, -0.16, charge_pulse)
\t\tif energy_core != null:
\t\t\tenergy_core.scale = Vector3.ONE * (1.0 + charge_pulse * 0.38)
\tif transformation_finish_time > 0.0:
\t\ttransformation_finish_time = maxf(0.0, transformation_finish_time - delta)
\t\tvar finish_progress := clampf(1.0 - transformation_finish_time / TRANSFORMATION_FINISH_DURATION, 0.0, 1.0)
\t\tvar finish_ease := finish_progress * finish_progress * (3.0 - 2.0 * finish_progress)
\t\tleft_arm.rotation.x = lerpf(-1.48, -0.48, finish_ease)
\t\tright_arm.rotation.x = lerpf(-1.48, -0.48, finish_ease)
\t\tleft_arm.rotation.z = lerpf(-0.42, -0.08, finish_ease)
\t\tright_arm.rotation.z = lerpf(0.42, 0.08, finish_ease)
\t\tleft_leg.rotation.x = lerpf(0.18, 0.0, finish_ease)
\t\tright_leg.rotation.x = lerpf(0.18, 0.0, finish_ease)
\t\ttorso.rotation.x = lerpf(-0.16, 0.0, finish_ease)
\t\tif energy_core != null:
\t\t\tenergy_core.scale = Vector3.ONE * lerpf(1.28, 1.0, finish_ease)
""", "procedural charge and recovery animation")
    source = replace_once(source, """\tif active_form > 0 and active_form <= form_nodes.size():
\t\tvar form_group := form_nodes[active_form - 1]
\t\tform_group.rotation.y += delta * (0.42 + float(active_form) * 0.06)
\t\tform_group.position.y = sin(walk_time * 2.2) * 0.025
\telse:
\t\tfor group in form_nodes:
\t\t\tgroup.rotation.y = move_toward(group.rotation.y, 0.0, delta * 2.0)
\t\t\tgroup.position.y = move_toward(group.position.y, 0.0, delta * 0.5)
""", """\tif active_form > 0 and active_form <= form_nodes.size():
\t\tvar form_group := form_nodes[active_form - 1]
\t\tvar aura_phase := walk_time * 2.8
\t\tform_group.rotation.y += delta * (0.52 + float(active_form) * 0.08)
\t\tform_group.rotation.x = sin(aura_phase) * 0.028
\t\tform_group.rotation.z = cos(aura_phase * 0.8) * 0.022
\t\tform_group.position.y = sin(aura_phase) * 0.035
\t\tform_group.scale = Vector3.ONE * (1.0 + sin(aura_phase * 1.4) * 0.024)
\t\tif active_form <= form_accent_materials.size():
\t\t\tform_accent_materials[active_form - 1].emission_energy_multiplier = 1.35 + sin(aura_phase * 1.8) * 0.42
\telse:
\t\tfor group in form_nodes:
\t\t\tgroup.rotation.y = move_toward(group.rotation.y, 0.0, delta * 2.0)
\t\t\tgroup.rotation.x = move_toward(group.rotation.x, 0.0, delta * 2.0)
\t\t\tgroup.rotation.z = move_toward(group.rotation.z, 0.0, delta * 2.0)
\t\t\tgroup.position.y = move_toward(group.position.y, 0.0, delta * 0.5)
\t\t\tgroup.scale = group.scale.lerp(Vector3.ONE, minf(1.0, delta * 2.0))
\t\tif energy_core != null and transformation_time <= 0.0 and transformation_finish_time <= 0.0:
\t\t\tenergy_core.scale = energy_core.scale.lerp(Vector3.ONE, minf(1.0, delta * 3.0))
""", "animated transformation aura")
    HERO_PATH.write_text(source, encoding="utf-8")
    print("RIFT_AWAKENING_VISUAL_POLISH_APPLIED")


def patch_smoke_test() -> None:
    source = SMOKE_PATH.read_text(encoding="utf-8")
    old = """\tif hero_visual == null or not hero_visual.has_method("set_transformation_form"):
\t\tpush_error("The hero visual does not expose the transformation forms.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn

\tprint("SMOKE_TEST_OK: 3D menu, Verdant Reach, player, guardian, Rift Stalkers, Thorn Archer, Rift Bolt, touch HUD, combo combat, cinematic Rift Awakening and Rift Burst instantiated.")
"""
    new = """\tif hero_visual == null or not hero_visual.has_method("set_transformation_form") or not hero_visual.has_method("play_transformation") or not hero_visual.has_method("play_transformation_finish"):
\t\tpush_error("The hero visual does not expose the complete Rift Awakening pose sequence.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\thero_visual.call("play_transformation", 1)
\tif hero_visual.form_nodes.size() != 4 or not hero_visual.form_nodes[0].visible:
\t\tpush_error("Rift Awakening did not reveal its unique 3D form silhouette.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\tawait process_frame
\tif float(hero_visual.transformation_time) <= 0.0 or hero_visual.energy_core == null:
\t\tpush_error("Rift Awakening charge pose or chest energy core did not initialize.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\thero_visual.call("play_transformation_finish")
\tif float(hero_visual.transformation_finish_time) <= 0.0:
\t\tpush_error("Rift Awakening recovery pose did not initialize.")
\t\tinstance.queue_free()
\t\tquit(1)
\t\treturn
\thero_visual.call("set_transformation_form", 0)

\tprint("SMOKE_TEST_OK: 3D menu, Verdant Reach, player, guardian, Rift Stalkers, Thorn Archer, Rift Bolt, touch HUD, combo combat, Rift Awakening charge/finish poses, aura and Rift Burst instantiated.")
"""
    source = replace_once(source, old, new, "Rift Awakening smoke-test assertions")
    SMOKE_PATH.write_text(source, encoding="utf-8")
    print("RIFT_AWAKENING_SMOKE_ASSERTIONS_APPLIED")


def main() -> None:
    if not HERO_PATH.is_file() or not SMOKE_PATH.is_file():
        raise SystemExit("Expected HeroVisual and Godot smoke-test files are missing.")
    patch_hero_visual()
    patch_smoke_test()


if __name__ == "__main__":
    main()
