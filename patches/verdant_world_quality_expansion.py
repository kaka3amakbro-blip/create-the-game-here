from __future__ import annotations

import base64
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload = ROOT / "ci-payloads" / "verdant-world-quality-expansion.py.gz.b64"
source = gzip.decompress(base64.b64decode(payload.read_bytes()))
exec(compile(source, str(ROOT / "patches" / "verdant_world_quality_expansion.py"), "exec"), globals())
