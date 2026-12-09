"""Fix GDScript argument wiring found by the Godot 4.7.2 smoke test."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HERO = ROOT / "scripts/player/hero_visual.gd"


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"Expected one {label} anchor; found {count}.")
    return source.replace(old, new, 1)


def main() -> None:
    source = HERO.read_text(encoding="utf-8")
    source = replace_once(
        source,
        '\tvar gold := _material(Color(0.82, 0.61, 0.25), 0.8, 0.22)\n\tif weapon_id == "spear":',
        '\tvar gold := _material(Color(0.82, 0.61, 0.25), 0.8, 0.22)\n'
        '\tvar glow := _material(energy_color, 0.32, 0.2, energy_color * 0.92)\n'
        '\tif weapon_id == "spear":',
        "weapon hand glow material",
    )
    source = replace_once(
        source,
        '\t\t\t\t_add_form_box(group, Vector3(0.58, 0.22, 0.16), Vector3(0, 1.18, 0.2), dark_accent, Vector3.ZERO)',
        '\t\t\t\t_add_form_box(group, Vector3(0.58, 0.22, 0.16), Vector3(0, 1.18, 0.2), Vector3.ZERO, dark_accent)',
        "transformation chest armour argument order",
    )
    source = replace_once(
        source,
        'func _add_form_box(parent: Node3D, size: Vector3, at: Vector3, material: Material, angles: Vector3 = Vector3.ZERO) -> void:\n\t_add_box(parent, size, at, material, angles)',
        'func _add_form_box(parent: Node3D, size: Vector3, at: Vector3, angles: Vector3, material: Material) -> void:\n\t_add_box(parent, size, at, material, angles, "FormArmourPlate")',
        "transformation box helper signature and part name",
    )
    HERO.write_text(source, encoding="utf-8")
    print("VISUAL_GDSCRIPT_HOTFIX_OK")


if __name__ == "__main__":
    main()
