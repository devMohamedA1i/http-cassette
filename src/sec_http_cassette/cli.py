"""CLI for sec-http-cassette."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import Cassette


def build_parser():
    p = argparse.ArgumentParser(
        prog="sec-http-cassette", description="Inspect HTTP cassette files."
    )
    sub = p.add_subparsers(dest="command", required=True)
    lst = sub.add_parser("list", help="list cassette entries")
    lst.add_argument("cassette", type=Path)
    lst.add_argument("--json", action="store_true")
    show = sub.add_parser("show", help="show one entry by index")
    show.add_argument("cassette", type=Path)
    show.add_argument("index", type=int)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        cassette = Cassette.load(args.cassette)
        if args.command == "list":
            if args.json:
                print(json.dumps([e.to_dict() for e in cassette.entries], indent=2))
            else:
                for entry in cassette.entries:
                    print(f"{entry.method} {entry.url} -> {entry.status}")
            return 0
        entry = cassette.entries[args.index]
        print(json.dumps(entry.to_dict(), indent=2))
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
