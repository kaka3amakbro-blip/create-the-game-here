from __future__ import annotations

import base64
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload = ROOT / "ci-payloads" / "verdant-world-quality-expansion.py.gz.b64"
source_text = gzip.decompress(base64.b64decode(payload.read_bytes())).decode("utf-8")

# Keep Godot's typed GDScript inference explicit for nullable scene lookups.
old = r'''\tvar river_bridge := null if expansion == null else expansion.get_node_or_null("WhisperingRiverBridge") as StaticBody3D
\tvar whispering_grove := null if expansion == null else expansion.get_node_or_null("WhisperingGrove")
\tvar cascade := null if expansion == null else expansion.get_node_or_null("RiftfallCascade")
\tvar watchtower := null if expansion == null else expansion.get_node_or_null("CanopyWatchtower") as StaticBody3D
'''
new = r'''\tvar river_bridge: StaticBody3D = null
\tvar whispering_grove: Node3D = null
\tvar cascade: Node3D = null
\tvar watchtower: StaticBody3D = null
\tif expansion != null:
\t\triver_bridge = expansion.get_node_or_null("WhisperingRiverBridge") as StaticBody3D
\t\twhispering_grove = expansion.get_node_or_null("WhisperingGrove") as Node3D
\t\tcascade = expansion.get_node_or_null("RiftfallCascade") as Node3D
\t\twatchtower = expansion.get_node_or_null("CanopyWatchtower") as StaticBody3D
'''
if old not in source_text:
    raise SystemExit("Expected nullable landmark smoke-test block was not found.")
source_text = source_text.replace(old, new, 1)
exec(compile(source_text, str(ROOT / "patches" / "verdant_world_quality_expansion.py"), "exec"), globals())
