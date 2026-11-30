import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class EditError(Exception):
    pass


def run(*args, cwd=None):
    result = subprocess.run(
        [str(arg) for arg in args], cwd=cwd, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode:
        raise EditError(f"{args[0]} falhou:\n{result.stderr[-4500:]}")
    return result


def ff(*args, cwd=None):
    return run("ffmpeg", "-nostdin", "-hide_banner", "-y", *args, cwd=cwd)


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write(path, data):
    path = Path(path)
    pending = path.with_name(path.name + ".new")
    pending.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(pending, path)


def digest(path):
    with open(path, "rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()


def canonical_digest(value):
    payload = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()
    return hashlib.sha256(payload).hexdigest()


def require(condition, message):
    if not condition:
        raise EditError(message)
