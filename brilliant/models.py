"""Optional, hash-pinned reference weights outside portable storage."""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

from filelock import FileLock

from .core import approval, check

URL = "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf"
SHA256 = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
SIZE = 491400032


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def cached() -> Path:
    path = Path.home() / ".cache" / "brilliant" / URL.split("/")[-1]
    if path.exists():
        check(
            path.is_file() and not path.is_symlink() and digest(path) == SHA256,
            "Pesos locales modificados. Conserva el archivo aparte antes de reinstalar.",
        )
    return path


def manage(a) -> dict:
    path = cached()
    if a.action == "fetch":
        approval(a)
        path.parent.mkdir(parents=True, exist_ok=True)
        with FileLock(str(path) + ".lock", timeout=20):
            if not path.exists():
                with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                    download = Path(tmp) / "download"
                    with (
                        urllib.request.urlopen(URL, timeout=90) as response,
                        download.open("xb") as out,
                    ):
                        while chunk := response.read(1024**2):
                            check(out.tell() + len(chunk) <= SIZE, "Tamaño inesperado")
                            out.write(chunk)
                    check(digest(download) == SHA256, "Descarga incompleta o alterada")
                    os.replace(download, path)
    return {
        "file": str(path),
        "available": path.exists(),
        "source": URL,
        "bytes": SIZE,
        "sha256": SHA256,
    }
