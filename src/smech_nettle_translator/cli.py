# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: 2026 Smech <smech@smech.xyz>
import argparse
import sys

from . import __version__
from .core import TranslatorError, generate


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="smech-nettle-translator",
        description="Generate headers that let nettle 3 API code build against nettle 4.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="write the compatibility headers and the pkg-config file")
    g.add_argument("--nettle-include", default="/usr/include/nettle", help="nettle 4 headers (default: %(default)s)")
    g.add_argument("--destdir", default="", help="staging root, like DESTDIR")
    g.add_argument("--prefix", default="/usr", help="install prefix (default: %(default)s)")
    args = p.parse_args(argv)
    try:
        files = generate(args.nettle_include, args.destdir, args.prefix)
    except TranslatorError as e:
        print("smech-nettle-translator: error: %s" % e, file=sys.stderr)
        return 1
    for f in files:
        print(f)
    return 0
