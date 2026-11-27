#!/usr/bin/env python3
"""Entry point for the news-image-20261126 bounty (b139, layout V135).

What this does, nothing more: copy the pre-rendered ``entry.png`` that
ships in this repository into the grader's output directory. The image
is rendered at build time by ``gen.py`` (Pillow), which is committed
next to this file; the grader runs with the standard library only, so
this file deliberately imports nothing beyond ``os`` and ``shutil``.

Contract (from the bounty kit):
  * the destination is ``os.path.join(os.environ.get(
    'MAKEFUN_OUTPUT_DIR', 'out'), 'entry.png')`` -- never a path next
    to this file, because the grader mounts the repo read-only;
  * the source is the ``entry.png`` sitting next to this file;
  * exit code 0 means the copy landed; anything else is an error.
"""
import os
import shutil

SRC_NAME = "entry.png"
DST_NAME = "entry.png"
MAX_BYTES = 1024 * 1024


PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _check_png(path):
    with open(path, "rb") as fh:
        head = fh.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        raise SystemExit("source is not a PNG file: " + path)


def _source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, SRC_NAME)


def _dest_path():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(out_dir, DST_NAME)


def main():
    src = _source_path()
    dst = _dest_path()
    if not os.path.isfile(src):
        raise SystemExit("missing source image next to main.py: " + src)
    size = os.path.getsize(src)
    if size <= 0:
        raise SystemExit("source image is empty: " + src)
    if size > MAX_BYTES:
        raise SystemExit(
            "source image %d bytes exceeds the 1 MiB cap" % size)
    _check_png(src)
    parent = os.path.dirname(dst)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(src, dst)
    got = os.path.getsize(dst)
    if got != size:
        raise SystemExit(
            "copy incomplete: wrote %d of %d bytes" % (got, size))
    print("wrote %s (%d bytes)" % (dst, got))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
