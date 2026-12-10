#!/usr/bin/env python3
"""Fetch and verify pinned CC0 Quaternius assets used by the Unity vertical slice."""
from __future__ import annotations

import hashlib
import json
import shutil
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHAR_DIR = ROOT / "Assets" / "Downloaded" / "Character"
NATURE_DIR = ROOT / "Assets" / "Downloaded" / "Nature"
LICENSE_DIR = ROOT / "Assets" / "Downloaded" / "Licenses"
HERO_SOURCE = "https://raw.githubusercontent.com/Seyamalam/blood-league-kickoff/aa02a4e6d8337a0604d2da131bcbbeb1f01badf0/public/assets/vendor/quaternius"
NATURE_SOURCE = "https://raw.githubusercontent.com/Julien-Turcotte/BongBongAdventure/1e8806a1263124a5985ccaed095b129a3435ff2d/textures/stylizednature/Stylized%20Nature%20MegaKit%5BStandard%5D"
NATURE_GLTF = NATURE_SOURCE + "/glTF"

HERO_FILES = {
    "night-striker.glb": "a466828c67a4acc9b2413212ce6d9cde235e3aed9b675680c14fd9673858f118",
    "universal-animation-library.glb": "4c748767741a3e495d89667b9a218b690ba9810b9517a12e960780e3ca72c4e9",
    "LICENSE-BASE-CHARACTERS.txt": None,
    "LICENSE-ANIMATIONS.txt": None,
}
NATURE_MODELS = {
    "Bush_Common.gltf": (2101, "46023123dbdfe3e0b47f4e9408c070ffa79f3f3d"),
    "Bush_Common_Flowers.gltf": (3654, "da4f574cbe737ab818bbb7b9a98422bddff0faf5"),
    "CommonTree_1.gltf": (3869, "29d47d261ba1920b05d2a19724273d311bef6f75"),
    "CommonTree_2.gltf": (3866, "f6124ff3d5743ae69cef6b7c25e476a65dba9857"),
    "CommonTree_3.gltf": (3864, "9e75eb2b8c5992ff21de511e5de2c6314e4141da"),
    "DeadTree_1.gltf": (2206, "cd7f2b7c88103e0be681dffaccde817a9dacd698"),
    "Fern_1.gltf": (2058, "2be91c742acf0c19f6b5a5195ac5070e9dbd56b2"),
    "Flower_3_Group.gltf": (3629, "e1e083986d17ba0362349e83256e1f38bf8b8d30"),
    "Flower_4_Group.gltf": (3645, "e879edff650235039d7386ee7fa6093e38cf1de5"),
    "Grass_Common_Short.gltf": (2023, "ae463641600b0da02b8ced864e79e33a84138e60"),
    "Mushroom_Common.gltf": (1822, "3d660b26bdf9a7f6cce9e7ca70d7365d799b92cd"),
    "Pine_1.gltf": (3832, "28011ce49dbbfef5a9493caa2b4936c9a426fab0"),
    "Pine_2.gltf": (3833, "74bd68b421d2bcc3c79712a0de62c7cb037eff9d"),
    "RockPath_Round_Small_1.gltf": (1871, "b28029fce447d47109fb6fcdee3da966bfd07333"),
    "Rock_Medium_1.gltf": (1831, "9771563167e576958cfd3815aaf30503dea3435a"),
    "Rock_Medium_2.gltf": (1825, "233555e560a82aea4a9e5b35b2fac1a480794501"),
    "TwistedTree_1.gltf": (3819, "77ee3ea7854e57c749094bbffe223ce672ac85c7"),
    "TwistedTree_2.gltf": (3815, "97db482d8ad797029556e486cb5eb5f9bf94d19d"),
}
NATURE_DATA = {
    "Bush_Common.bin": (91800, "c594b0091a4644b0236e287cf43cb1c94a8825c7"),
    "Bush_Common_Flowers.bin": (128928, "9b3949d7b608f0df90082c83d26c21dea72f8e68"),
    "CommonTree_1.bin": (491576, "75aa9558adab7ca8405e90098d305b6db6bdd425"),
    "CommonTree_2.bin": (423024, "d403b0998a02e845d599f326fa92506e0d989055"),
    "CommonTree_3.bin": (296984, "3af9057ac0672d5d4ced0ccff459533236813a23"),
    "DeadTree_1.bin": (422744, "fedbfce5fbf1e1695b254d8ce930daf0534609b7"),
    "Fern_1.bin": (11448, "8712382dcdcf5a335e0bba000060acf285e918a0"),
    "Flower_3_Group.bin": (27772, "faa36e37db8a5fb8b0a29e382b27b2184a832be6"),
    "Flower_4_Group.bin": (62220, "f0b3ca4d07723d6e56cd1491720dff9effab1732"),
    "Grass_Common_Short.bin": (7052, "82f7730d7cad83a4ebdeab3810d18ea2c0b0f8a8"),
    "Mushroom_Common.bin": (23040, "b99724f959a5cb70937d8c6f830484d13e04b100"),
    "Pine_1.bin": (275492, "3a4fda56c8b4c4473a8cf2b8cbb89f031181ec31"),
    "Pine_2.bin": (258336, "d7008b5e8de633f5bb242435a340c17eda09a434"),
    "RockPath_Round_Small_1.bin": (71140, "672cd2b01200efdc25588c7caea9110a2f9c2a23"),
    "Rock_Medium_1.bin": (13284, "3b8d132a71b30b62787e206ee6b517097370267a"),
    "Rock_Medium_2.bin": (9432, "064074dca1028d3eb965b93be24da19710f44b55"),
    "TwistedTree_1.bin": (732456, "4362f44bcefb925900c8d72e3770b25f73215ad2"),
    "TwistedTree_2.bin": (698340, "520f5ade232ba79e195dbc10caf0782bff5739f8"),
    "Bark_DeadTree.png": (4228870, "dde202f82fa92a23ae0c6a7e647575427925bd9b"),
    "Bark_DeadTree_Normal.png": (5728199, "7c2fc355e3e0c505c735bc4b53daef9811988cd1"),
    "Bark_NormalTree.png": (3894788, "5f4779bb5ac4b2ca0e4fde10fbe978618701f50a"),
    "Bark_NormalTree_Normal.png": (4384496, "4340b4ceb503c159f3971661c32837d62594c437"),
    "Bark_TwistedTree.png": (4630805, "71fe231c19d2c6407d07ec5f81947793b1593149"),
    "Bark_TwistedTree_Normal.png": (5728199, "7c2fc355e3e0c505c735bc4b53daef9811988cd1"),
    "Flowers.png": (444609, "82204190bd75bbaac6965f6d6e666191ae6b1c12"),
    "Grass.png": (33605, "b401c27a22716d76e28a5c29a08c67ded76f437c"),
    "Leaf_Pine_C.png": (70055, "9d1e0ac888b48fcf8c9b93ddcbf4a55cbbf2b096"),
    "Leaves.png": (2586432, "e2bd85a2af2d72434f1417bd401b73f86e7b4e7c"),
    "Leaves_NormalTree_C.png": (158796, "2be63afb03ebca66cedd7a10bb1ea1a39c41851d"),
    "Leaves_TwistedTree_C.png": (70353, "3897e2f090e5ebc305caba3f4ea7a3f8497ed090"),
    "Mushrooms.png": (1208660, "c5d11a30eba20a5659dfbffe8203c7b7d0dd60c5"),
    "PathRocks_Diffuse.png": (811732, "02bf5f5fdef2c7c0363b259254bb724284c24924"),
    "Rocks_Diffuse.png": (2517398, "fff5ca5c5df17ac2b1166ff14ffbd26306558d2d"),
}
NATURE_LICENSE = (830, "ff08589da5d8b7bf98085bc140da4a4811949592")
UAL2_ZIP_SHA256 = "4008ea208a604773a2b2177d965f0f5d3195498b5bf838c3f5785d68e95f2a68"


def fetch(url: str, destination: Path, expected_sha256: str | None = None) -> bytes:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        cached = destination.read_bytes()
        if expected_sha256 is None or hashlib.sha256(cached).hexdigest() == expected_sha256:
            return cached
        destination.unlink()
    last_error = None
    for attempt in range(4):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": "EchoesOfTheRift-AssetPipeline/1.0"})
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read()
            if expected_sha256 and hashlib.sha256(data).hexdigest() != expected_sha256:
                raise RuntimeError("SHA-256 mismatch for " + url)
            destination.write_bytes(data)
            return data
        except Exception as exc:
            last_error = exc
            if attempt < 3:
                time.sleep(2 + attempt * 3)
    raise RuntimeError("Download failed: " + url + ": " + str(last_error))



def post_json_with_retry(request: urllib.request.Request, attempts: int = 6) -> dict:
    """Retry rate limits and transient server errors from the UAL2 metadata endpoint."""
    last_error = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_error = exc
            retryable = exc.code == 429 or 500 <= exc.code < 600
            if not retryable or attempt == attempts - 1:
                raise
            retry_after = exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay = float(retry_after) if retry_after else min(32.0, 2.0 ** (attempt + 1))
            except ValueError:
                delay = min(32.0, 2.0 ** (attempt + 1))
            print("UAL2_METADATA_RETRY status=" + str(exc.code)
                  + " attempt=" + str(attempt + 1) + " wait=" + str(delay) + "s")
            time.sleep(delay)
        except urllib.error.URLError as exc:
            last_error = exc
            if attempt == attempts - 1:
                raise
            delay = min(32.0, 2.0 ** (attempt + 1))
            print("UAL2_METADATA_RETRY network attempt=" + str(attempt + 1)
                  + " wait=" + str(delay) + "s")
            time.sleep(delay)
    raise RuntimeError("UAL2 metadata endpoint failed after retries: " + str(last_error))


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(("blob " + str(len(data)) + "\0").encode("ascii") + data).hexdigest()


def verify_git_blob(path: Path, expected: tuple[int, str]) -> None:
    data = path.read_bytes()
    if len(data) != expected[0] or git_blob_sha1(data) != expected[1]:
        raise RuntimeError("Pinned upstream file verification failed: " + path.name)


def main() -> None:
    CHAR_DIR.mkdir(parents=True, exist_ok=True)
    NATURE_DIR.mkdir(parents=True, exist_ok=True)
    LICENSE_DIR.mkdir(parents=True, exist_ok=True)

    for name, digest in HERO_FILES.items():
        fetch(HERO_SOURCE + "/" + name, CHAR_DIR / name, digest)
    print("PINNED_HERO_AND_BASE_ANIMATION_ASSETS_OK")

    api = "https://quaternius.itch.io/universal-animation-library-2/file/17958478?source=game_download&as_props=1"
    request = urllib.request.Request(api, data=b"", method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "User-Agent": "EchoesOfTheRift-AssetPipeline/1.0"
    })
    payload = post_json_with_retry(request)
    if not payload.get("url"):
        raise RuntimeError("Quaternius UAL2 endpoint returned no download URL.")
    archive_path = ROOT / "Temp" / "ual2-standard.zip"
    archive_path.parent.mkdir(parents=True, exist_ok=True)
    fetch(payload["url"], archive_path, UAL2_ZIP_SHA256)
    with zipfile.ZipFile(archive_path) as archive:
        names = [name.replace("\\", "/") for name in archive.namelist()]
        glb_name = next((name for name in names if name.endswith("Unreal-Godot/UAL2_Standard.glb")), None)
        license_name = next((name for name in names if name.lower().endswith(("license.txt", "licence.txt"))), None)
        if not glb_name or not license_name:
            raise RuntimeError("Verified UAL2 archive is missing its GLB or license file.")
        with archive.open(glb_name) as source, (CHAR_DIR / "universal-animation-library-2.glb").open("wb") as target:
            shutil.copyfileobj(source, target)
        with archive.open(license_name) as source, (LICENSE_DIR / "LICENSE-ANIMATIONS-V2.txt").open("wb") as target:
            shutil.copyfileobj(source, target)
    print("PINNED_UAL2_ARCHIVE_OK")

    for name, spec in {**NATURE_MODELS, **NATURE_DATA}.items():
        path = NATURE_DIR / name
        fetch(NATURE_GLTF + "/" + urllib.parse.quote(name), path)
        verify_git_blob(path, spec)

    license_path = LICENSE_DIR / "Stylized_Nature_MegaKit_Standard_LICENSE.txt"
    fetch(NATURE_SOURCE + "/License_Standard.txt", license_path)
    verify_git_blob(license_path, NATURE_LICENSE)
    license_text = license_path.read_text(encoding="utf-8")
    for token in ("CC0 1.0 Universal", "creativecommons.org/publicdomain/zero/1.0", "Quaternius"):
        if token not in license_text:
            raise RuntimeError("Nature license failed content verification: " + token)

    print("PINNED_QUATERNIUS_NATURE_OK models=" + str(len(NATURE_MODELS))
          + " dependencies=" + str(len(NATURE_DATA)) + " license=CC0-1.0")
    print("UNITY_ASSET_ACQUISITION_OK")


if __name__ == "__main__":
    main()
