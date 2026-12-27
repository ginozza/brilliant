"""Register ecosystem CLI commands."""

import argparse
from pathlib import Path

from .adapters import adapters, providers
from .registry import ENDPOINTS, health, integrations, tools

__all__ = ["health", "providers", "register"]


def register(subparsers: argparse._SubParsersAction) -> None:
    for module, handler, actions in [
        ("tools", tools, "list inspect doctor register install update remove"),
        ("integrations", integrations, "list test connect disconnect"),
        ("adapters", adapters, "list plan sync rollback validate"),
    ]:
        cmd = subparsers.add_parser(module).add_subparsers(required=True, dest="action")
        for op in actions.split():
            parser = cmd.add_parser(op)
            parser.set_defaults(handler=handler)
            if op in ("list", "doctor"):
                continue
            if module == "adapters":
                parser.add_argument("provider", choices=providers)
                parser.add_argument("directory", type=Path)
                if op != "rollback":
                    parser.add_argument("--skill", action="append", default=[])
                    parser.add_argument("--mcp", action="store_true")
                    parser.add_argument("--hook", action="store_true")
            elif module == "integrations":
                parser.add_argument("name", choices=ENDPOINTS)
            else:
                parser.add_argument("name")
                if op == "register":
                    parser.add_argument("path", type=Path)
