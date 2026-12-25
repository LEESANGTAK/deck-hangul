"""Check only this repository. Never execute code from the short URL."""
import hashlib
import io
import json
import re
import ssl
import urllib.request
import zipfile

REPO = "LEESANGTAK/deck-hangul"
API = f"https://api.github.com/repos/{REPO}/releases?per_page=100"
LIMIT = 4 * 1024 * 1024


def fetch(url):
    try:
        import certifi
        ctx = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": "Deck-Hangul-Updater"})
    with urllib.request.urlopen(req, timeout=15, context=ctx) as response:
        if not response.url.startswith("https://"):
            raise ValueError("HTTPS required")
        raw = response.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("Download too large")
    return raw


def version_key(v):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", v):
        raise ValueError("Invalid version")
    return tuple(map(int, v.split(".")))


def check(root, current, files):
    versions = {r["tag_name"][1:]: r for r in json.loads(fetch(API))
                if not r["draft"] and re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", r["tag_name"])}
    version = max(versions, key=version_key)
    if version_key(version) <= version_key(current):
        return None
    filename = f"DeckHangul-Decky-{version}.zip"
    asset = next(a for a in versions[version]["assets"] if a["name"] == filename and a["state"] == "uploaded")
    raw = fetch(f"https://github.com/{REPO}/releases/download/v{version}/{filename}")
    if "sha256:" + hashlib.sha256(raw).hexdigest() != asset.get("digest"):
        raise ValueError("SHA-256 mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if sum(item.file_size for item in z.infolist()) > LIMIT or len(set(z.namelist())) != len(z.namelist()):
            raise ValueError("Invalid ZIP")
        def read(name):
            data = z.read("Deck Hangul/" + name)
            if not data:
                raise ValueError(name)
            return data
        if json.loads(read("plugin.json")) != json.loads((root / "plugin.json").read_bytes()):
            raise ValueError("Manifest changed")
        if read("main.py").replace(b"\r\n", b"\n") != (root / "main.py").read_bytes().replace(b"\r\n", b"\n"):
            raise ValueError("Bootstrap changed")
        if json.loads(read("package.json"))["version"] != version or read("py_modules/version.txt").decode().strip() != version:
            raise ValueError("Version mismatch")
        contents = {name: read(name) for name in files}
        for name, data in contents.items():
            if name.endswith(".py"):
                compile(data, name, "exec")
        return version, contents
