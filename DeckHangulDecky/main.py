"""Stable Decky entry point. Only replace the fixed set of runtime files."""
import os
import sys
import tempfile
import zipfile
from pathlib import Path
import decky

BASE = Path(decky.DECKY_PLUGIN_DIR)
MODULES = BASE / "py_modules"
ROLLBACK = MODULES / ".rollback.zip"
FILES = tuple("py_modules/" + f for f in (
    "dh_backend.py", "dh_updates.py", "worker.py", "engine.py", "host_capture.py",
    "setup_model.py", "requirements.txt", "install.sh", "version.txt"
)) + ("dist/index.js",)


def replace(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except Exception:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def recover():
    if ROLLBACK.exists():
        with zipfile.ZipFile(ROLLBACK) as backup:
            for name in FILES:
                replace(BASE / name, backup.read(name))
        ROLLBACK.unlink()


def activate(files):
    if any((BASE / name).parent.is_symlink() or (BASE / name).is_symlink() for name in FILES):
        raise ValueError("Unexpected symlink")
    pending = MODULES / ".backup.tmp"
    with zipfile.ZipFile(pending, "w") as backup:
        for name in FILES:
            backup.writestr(name, (BASE / name).read_bytes())
    pending.replace(ROLLBACK)
    try:
        for name in FILES:
            replace(BASE / name, files[name])
        ROLLBACK.unlink()
    except Exception:
        recover()
        raise


recover()
sys.dont_write_bytecode = True
sys.path.insert(0, str(MODULES))
from dh_backend import Plugin as Backend


class Plugin(Backend):
    apply_files = staticmethod(activate)
    runtime_files = FILES
