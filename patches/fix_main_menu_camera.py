from pathlib import Path

menu_path = Path("scripts/ui/main_menu.gd")
menu_source = menu_path.read_text(encoding="utf-8")
old_camera = """\tvar camera := Camera3D.new()
\tcamera.position = Vector3(0.0, 3.2, 9.4)
\tcamera.look_at(Vector3(0.0, 1.1, 0.0), Vector3.UP)
\tcamera.fov = 54.0
\tcamera.current = true
\tadd_child(camera)
"""
fixed_camera = """\tvar camera := Camera3D.new()
\tcamera.name = "Camera3D"
\tcamera.position = Vector3(0.0, 3.2, 9.4)
\tcamera.fov = 54.0
\tadd_child(camera)
\tcamera.look_at(Vector3(0.0, 1.1, 0.0), Vector3.UP)
\tcamera.current = true
"""
if fixed_camera in menu_source:
    print("MAIN_MENU_CAMERA_FIX_ALREADY_APPLIED")
elif old_camera in menu_source:
    menu_path.write_text(menu_source.replace(old_camera, fixed_camera, 1), encoding="utf-8")
    print("MAIN_MENU_CAMERA_FIX_APPLIED")
else:
    raise SystemExit("Expected main menu camera block not found; refusing an unsafe patch.")

smoke_path = Path("tests/godot_smoke.gd")
smoke_source = smoke_path.read_text(encoding="utf-8")
needle = '\tvar menu_buttons := menu_instance.find_children("*", "Button", true, false)\n'
diagnostic = """\tvar menu_buttons := menu_instance.find_children("*", "Button", true, false)
\tvar menu_camera := menu_instance.get_node_or_null("Camera3D")
\tvar direct_children: Array[String] = []
\tfor child in menu_instance.get_children():
\t\tdirect_children.append(str(child.name) + ":" + child.get_class())
\tprint("MENU_SMOKE_DIAGNOSTIC buttons=", menu_buttons.size(), " camera=", menu_camera != null, " children=", direct_children)
"""
if "MENU_SMOKE_DIAGNOSTIC" not in smoke_source:
    if needle not in smoke_source:
        raise SystemExit("Smoke-test diagnostic insertion point missing.")
    smoke_path.write_text(smoke_source.replace(needle, diagnostic, 1), encoding="utf-8")
    print("MENU_SMOKE_DIAGNOSTICS_ADDED")
else:
    print("MENU_SMOKE_DIAGNOSTICS_ALREADY_PRESENT")
