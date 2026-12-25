"""Build a Decky installer after npm run build."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json

root = Path(__file__).resolve().parent
version = json.loads((root / "package.json").read_text(encoding="utf-8"))["version"]
name = json.loads((root / "plugin.json").read_text(encoding="utf-8"))["name"]
archive = root.parent / f"DeckHangul-Decky-{version}.zip"
files = """main.py plugin.json package.json package-lock.json tsconfig.json rollup.config.js
src/index.tsx src/Composition.tsx dist/index.js LICENSE Decky-LICENSE.txt Icons-LICENSE.txt
README.md package_decky.py""".split()
contents = {path: (root / path).read_bytes() for path in files}
for file in "dh_backend.py dh_updates.py worker.py host_capture.py engine.py setup_model.py install.sh requirements.txt".split():
    contents["py_modules/" + file] = (root / file).read_bytes()
contents["py_modules/version.txt"] = version.encode()
with ZipFile(archive, "w", ZIP_DEFLATED) as output:
    for path, data in contents.items():
        if path.endswith((".sh", ".py")):
            data = data.replace(b"\r\n", b"\n")
        if path == "dist/index.js":
            data = data.split(b"//# sourceMappingURL=")[0]
        output.writestr(f"{name}/{path}", data)
print(archive)
