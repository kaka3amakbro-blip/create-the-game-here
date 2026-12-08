from pathlib import Path

target = Path("scripts/ui/main_menu.gd")
source = target.read_text(encoding="utf-8")

old = """\tvar camera := Camera3D.new()
\tcamera.position = Vector3(0.0, 3.2, 9.4)
\tcamera.look_at(Vector3(0.0, 1.1, 0.0), Vector3.UP)
\tcamera.fov = 54.0
\tcamera.current = true
\tadd_child(camera)
"""
new = """\tvar camera := Camera3D.new()
\tcamera.position = Vector3(0.0, 3.2, 9.4)
\tcamera.fov = 54.0
\tadd_child(camera)
\tcamera.look_at(Vector3(0.0, 1.1, 0.0), Vector3.UP)
\tcamera.current = true
"""

if new in source:
    print("MAIN_MENU_CAMERA_FIX_ALREADY_APPLIED")
elif old in source:
    target.write_text(source.replace(old, new, 1), encoding="utf-8")
    print("MAIN_MENU_CAMERA_FIX_APPLIED")
else:
    raise SystemExit("Expected main menu camera block not found; refusing an unsafe patch.")
