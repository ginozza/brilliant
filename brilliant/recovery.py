"""Encrypted portable snapshots. Only replace a validated Brilliant home."""

import base64
import getpass
import json
import os
import shutil
import uuid
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

from .core import approval, check, linked, read, validate


def cipher(salt):
    password = os.getenv("BRILLIANT_PASSPHRASE") or getpass.getpass(
        "Frase de respaldo: "
    )
    check(len(password) >= 12, "Usa al menos 12 caracteres")
    return AESGCM(
        Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(password.encode())
    )


def create(home: Path, file: Path):
    check(
        not file.resolve().is_relative_to(home),
        "Guarda la copia fuera de BRILLIANT_HOME",
    )
    validate(home, read(home))
    entries = {}
    total = 0
    for f in home.rglob("*"):
        check(not linked(f), "No se respaldan enlaces")
        if f.is_dir():
            continue
        check(f.is_file(), "Solo archivos ordinarios")
        total += f.stat().st_size
        check(
            total <= 128 * 1024**2,
            "Límite de copia de 128 MiB. Guarda los medios fuera del directorio privado.",
        )
        entries[f.relative_to(home).as_posix()] = base64.b64encode(
            f.read_bytes()
        ).decode()
    salt = os.urandom(16)
    nonce = os.urandom(12)
    blob = (
        b"BRL1"
        + salt
        + nonce
        + cipher(salt).encrypt(nonce, json.dumps(entries).encode(), b"BRL1")
    )
    with file.open("xb") as stream:
        stream.write(blob)
    return {"file": str(file), "files": len(entries), "bytes": len(blob)}


def retire(home: Path):
    check((home / "state.json").is_file(), "Directorio sin inicializar")
    read(home)
    old = home.with_name(home.name + ".previous-" + uuid.uuid4().hex)
    home.rename(old)
    return old


def restore(a):
    approval(a)
    file = Path(a.file)
    check(file.stat().st_size <= 200 * 1024**2, "Archivo demasiado grande")
    b = file.read_bytes()
    check(b[:4] == b"BRL1", "Formato desconocido")
    try:
        data = json.loads(cipher(b[4:20]).decrypt(b[20:32], b[32:], b"BRL1"))
    except InvalidTag:
        raise ValueError("Copia alterada o frase incorrecta") from None
    home = a.home
    stage = home.with_name(home.name + ".restore-" + uuid.uuid4().hex)
    stage.mkdir(mode=0o700)
    old = None
    try:
        for key, val in data.items():
            check(
                all(
                    x
                    and x not in (".", "..")
                    and not x.endswith((" ", "."))
                    and not set(x) & set("\\:\0")
                    for x in key.split("/")
                ),
                "Ruta inválida",
            )
            p = stage / key
            check(p.resolve().is_relative_to(stage), "Ruta externa")
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("xb") as out:
                out.write(base64.b64decode(val, validate=True))
        validate(stage, read(stage))
        if home.exists():
            if any(home.iterdir()):
                old = retire(home)
            else:
                home.rmdir()
        stage.rename(home)
    except Exception:
        if old and not home.exists():
            old.rename(home)
        if stage.exists():
            shutil.rmtree(stage)
        raise
    return {"restored": len(data), "previous": str(old) if old else None}
