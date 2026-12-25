"""Run after packaging. Uses a disposable plugin tree and simulated GitHub responses."""
import asyncio
import hashlib
import io
import json
import runpy
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

root = Path(__file__).resolve().parent
current = json.loads((root / "package.json").read_text())["version"]
major, minor, micro = map(int, current.split("."))
new = f"{major}.{minor}.{micro+1}"
out = io.BytesIO()
with tempfile.TemporaryDirectory() as tmp:
    base = Path(tmp) / "Deck Hangul"
    with ZipFile(root.parent / f"DeckHangul-Decky-{current}.zip") as source, ZipFile(out, "w") as dest:
        source.extractall(tmp)
        for name in source.namelist():
            data = source.read(name)
            if name.endswith("/package.json") or name.endswith("/version.txt"):
                data = data.replace(current.encode(), new.encode())
            if name.endswith("index.js"):
                data += b"\n// new version"
            dest.writestr(name, data)
    sys.modules["decky"] = SimpleNamespace(DECKY_PLUGIN_DIR=str(base), DECKY_PLUGIN_RUNTIME_DIR=tmp)
    module = runpy.run_path(str(base / "main.py"))
    Plugin = module["Plugin"]
    import dh_updates
    payload = out.getvalue()
    asset = dict(name=f"DeckHangul-Decky-{new}.zip", state="uploaded", digest="sha256:bad")
    releases = [dict(tag_name="v"+new, draft=False, assets=[asset])]
    def fetch(url):
        return json.dumps(releases).encode() if url == dh_updates.API else payload

    async def test():
        plugin = Plugin()
        await plugin._main()
        assert not await plugin.check_update() and "SHA-256" in plugin.update_message
        asset["digest"] = "sha256:" + hashlib.sha256(payload).hexdigest()
        await plugin.set_auto(False)
        assert not await plugin.check_update()
        await plugin.set_auto(True)
        assert await plugin.check_update()
        plugin.worker = object()
        assert not await plugin.apply_update()
        plugin.worker = None
        before = {n:(base/n).read_bytes() for n in plugin.runtime_files}
        real = module["replace"]
        def fail(path, data):
            if path.name=="index.js" and data.endswith(b"new version"):
                raise OSError("simulated write failure")
            real(path,data)
        with patch.dict(module["activate"].__globals__,replace=fail):
            assert not await plugin.apply_update()
        assert all((base/n).read_bytes()==data for n,data in before.items())
        assert await plugin.check_update()
        assert await plugin.apply_update()
        assert (base/"dist/index.js").read_bytes().endswith(b"new version")
        assert (base/"py_modules/version.txt").read_text()==new
        assert dh_updates.check(base,new,plugin.runtime_files) is None
        assert dh_updates.version_key("0.10.0") > dh_updates.version_key("0.9.9")
        await plugin._unload()
    with patch.object(dh_updates,"fetch",fetch), patch("os.getuid",return_value=1000,create=True):
        asyncio.run(test())
    print("PASS: digest, opt-out, busy, rollback, upgrade, no downgrade")
