from __future__ import annotations
import base64
import gzip
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
payload_path = ROOT / "ci-payloads" / "add-ember-scar-region.py.gz.b64"
encoded = payload_path.read_text(encoding="ascii").strip()
source = gzip.decompress(base64.b64decode(encoded)).decode("utf-8")
exec(compile(source, str(ROOT / "patches" / "add_ember_scar_region_impl.py"), "exec"), globals())
