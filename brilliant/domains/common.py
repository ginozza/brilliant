"""Storage and validation shared by local domain commands."""

import csv
import io
import re
import sqlite3
from argparse import Namespace
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path


def require_approval(args: Namespace) -> None:
    if not args.approve:
        raise PermissionError("Esta acción requiere --approve explícito.")


def required(value: str) -> str:
    if not value or not value.strip() or "\0" in value:
        raise ValueError("Falta un valor obligatorio.")
    return value.strip()


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def timestamp(value: str) -> str:
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError("Incluye la zona, por ejemplo 2027-01-05T10:00-05:00.")
    return dt.astimezone(UTC).isoformat(timespec="seconds")


def money(value: str, signed: bool = False) -> int:
    """Represent COP amounts internally as integer hundredths."""
    if not re.fullmatch(r"-?\d{1,12}(?:\.\d{1,2})?", required(value)):
        raise ValueError(
            "Usa hasta 12 dígitos sin separadores de miles y punto decimal."
        )
    cents = int(Decimal(value) * 100)
    if not signed and cents < 0:
        raise ValueError("Se esperaba un importe no negativo.")
    return cents


def cop(cents: int) -> str:
    return str((Decimal(cents) / 100).quantize(Decimal("0.01")))


def read_small(path: Path, limit: int = 10_000_000) -> bytes:
    if not path.is_file():
        raise ValueError("Se requiere un archivo regular.")
    with path.open("rb") as f:
        data = f.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"El límite es de {limit} bytes.")
    return data


def rows(data: bytes, columns: set[str]) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")), strict=True)
    names = reader.fieldnames or []
    if not columns.issubset(names) or len(set(names)) != len(names):
        raise ValueError("Cabecera inválida. Se requiere " + ", ".join(sorted(columns)))
    result = []
    for row in reader:
        if None in row or None in row.values():
            raise ValueError(
                f"Número de columnas incorrecto en línea {reader.line_num}."
            )
        result.append(row)
        if len(result) > 50000:
            raise ValueError("Máximo 50000 filas por archivo.")
    if not result:
        raise ValueError("El CSV no contiene filas.")
    return result


def changed(cursor: sqlite3.Cursor) -> None:
    if cursor.rowcount == 0:
        raise ValueError("No existe el registro indicado o ya se cerró.")


@contextmanager
def database(args: Namespace, name: str, schema: str) -> Iterator[sqlite3.Connection]:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", args.space):
        raise ValueError("Usa un espacio de 1 a 64 caracteres a-z, 0-9 o guion.")
    folder = args.home / "domains" / ("space-" + args.space)
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    if folder.resolve() != args.home.resolve() / "domains" / folder.name:
        raise ValueError("Ruta de datos redirigida.")
    path = folder / (name + ".sqlite3")
    if path.is_symlink() or (path.exists() and path.stat().st_nlink != 1):
        raise ValueError("Base redirigida.")
    db = sqlite3.connect(path)
    try:
        path.chmod(0o600)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.executescript(schema)
        with db:
            db.execute("BEGIN IMMEDIATE")
            yield db
    except sqlite3.IntegrityError as e:
        raise ValueError("Referencia inexistente o registro duplicado.") from e
    finally:
        db.close()


def command(group, name, description, handler, *arguments):
    p = group.add_parser(name, help=description, description=description)
    p.set_defaults(handler=handler, operation=name)
    for arg in arguments:
        if isinstance(arg, str):
            p.add_argument(arg)
        else:
            p.add_argument(arg[0], **arg[1])
    return p
