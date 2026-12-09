from __future__ import annotations

import base64
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload_dir = ROOT / "ci-payloads" / "verdant-world-quality-expansion"
payload_parts = sorted(payload_dir.glob("part-*.txt"))
if len(payload_parts) != 6:
    raise SystemExit(f"Expected six verified world-expansion payload parts; found {len(payload_parts)}.")
payload_b64 = "".join(part.read_text(encoding="ascii").strip() for part in payload_parts)
source = gzip.decompress(base64.b64decode(payload_b64))
exec(compile(source, str(ROOT / "patches" / "verdant_world_quality_expansion_impl.py"), "exec"), globals())
