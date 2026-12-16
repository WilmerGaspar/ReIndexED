"""Command line: frames -> SHELX HKLF 4 file + per-frame report.

    reindexed run data/frames --cell 11.429 6.597 11.395 95.750 -o aspirin.hkl --report report/
"""

import argparse
import sys


def main(argv=None):
    p = argparse.ArgumentParser(prog="reindexed", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="process a folder of frames")
    run.add_argument("frames", help="folder with *.tif frames")
    run.add_argument("--cell", nargs=4, type=float, metavar=("A", "B", "C", "BETA"), required=True)
    run.add_argument("-o", "--output", default="out.hkl", help="SHELX HKLF 4 output file")
    run.add_argument("--report", default="report", help="folder for the per-frame report")
    p.parse_args(argv)
    print("reindexed: pipeline not implemented yet (scaffold).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
