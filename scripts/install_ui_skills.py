"""Install a reviewed checkout into Brilliant and local client skill directories."""

import argparse
import shutil
import tempfile
from pathlib import Path

from brilliant.cli import invoke, parser
from brilliant.core import check, digest, linked, read, verify
from brilliant.ui_skills import PINS, REV


def install(source, home, approve=False):
    targets = [
        home / ".agents/skills",
        home / ".claude/skills",
        home / ".gemini/config/skills",
    ]
    private = home / ".brilliant"
    installed = read(private)["skills"]
    missing = []
    for name, expected in PINS.items():
        check(digest(source / name) == expected, f"Unexpected source for {name}")
        if name in installed:
            check(
                verify(private, name)["sha256"] == expected,
                f"Different Brilliant skill {name}",
            )
        else:
            missing.append(name)
        for root in targets:
            dest = root / name
            check(
                not root.is_symlink() and not (root.exists() and linked(root)),
                f"Redirected root {root}",
            )
            if dest.exists() or dest.is_symlink():
                check(digest(dest) == expected, f"Different client skill at {dest}")
    if not approve:
        print(f"Verified {len(PINS)} sources from {REV}. Use --approve to install.")
        return
    for name in missing:
        args = parser().parse_args(
            [
                "--home",
                str(private),
                "--approve",
                "skills",
                "install",
                str(source / name),
                "--sha256",
                PINS[name],
            ]
        )
        invoke(args)
    for root in targets:
        root.mkdir(parents=True, exist_ok=True)
        for name, expected in PINS.items():
            dest = root / name
            if not dest.exists():
                with tempfile.TemporaryDirectory(dir=root) as staging:
                    copy = Path(staging) / name
                    shutil.copytree(private / "skills" / name, copy, symlinks=True)
                    check(digest(copy) == expected, f"Invalid copy of {name}")
                    copy.rename(dest)
            check(digest(dest) == expected, f"Invalid installation of {name}")
        print(root, len(PINS), "verified")
    for name, expected in PINS.items():
        check(
            verify(private, name)["sha256"] == expected,
            f"Invalid Brilliant skill {name}",
        )
    print("Brilliant", len(PINS), "verified")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "source", type=Path, help=f"skills directory from emilkowalski/skills at {REV}"
    )
    cli.add_argument("--approve", action="store_true")
    args = cli.parse_args()
    install(args.source.resolve(strict=True), Path.home(), args.approve)
