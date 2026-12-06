#!/usr/bin/env python3
"""Write entry.png to the make.fun output directory.

Copies the pre-built entry.png that sits next to this script into
$MAKEFUN_OUTPUT_DIR/entry.png (creating that directory when needed),
or ./output/entry.png when the variable is not set.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    else:
        out_dir = os.path.join(os.getcwd(), "output")
        os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SRC, dst)
    os.chmod(dst, 0o644)
    print(dst)


if __name__ == "__main__":
    main()
